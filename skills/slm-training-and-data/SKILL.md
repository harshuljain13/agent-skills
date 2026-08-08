---
name: slm-training-and-data
description: >-
  Advanced, hands-on engineering guide for the two hardest parts of building a small language
  model from scratch: DATA COLLECTION / CURATION and the TRAINING pipeline. Deep coverage of
  corpus sourcing + blending (general vs domain mix as a runtime knob), custom BPE tokenizer
  training + fertility, shard-parallel tokenization to uint16 .bin files, the hand-written DDP
  training loop (cosine LR, gradient accumulation, per-source val loss, self-abandonment, resume),
  cheap-to-expensive ablation sweeps judged at a matched step, SFT / instruction tuning with
  response-only loss masking, and zero-shot capability eval with a chance baseline. Use when the
  user is collecting/mixing pretraining data, training a custom tokenizer, writing or debugging a
  pretraining/DDP loop, designing an ablation sweep, doing SFT, or running cloud-GPU (Modal) SLM
  training and asks about data mix ratios, tokenizer fertility, memmap data loaders, LR/mix/arch
  sweeps, self-abandoning bad runs, checkpoint resume, or reproducible GPU cost. For the overall
  project playbook / new-domain adaptation, see the companion `slm-from-scratch` skill; THIS skill
  is the deep dive on data + training engineering. Worked reference: pharma-slm (350M params, ~20B tokens, Modal H100).
---

# SLM data collection & training — the deep dive

The end-to-end SLM playbook (project shape, gates, honest-result framing, per-domain adaptation)
lives in the companion **`slm-from-scratch`** skill. **This** skill goes deep on the two stages
where projects actually fail or burn money: **getting the data right** and **making training
loops that survive contact with real GPUs**. Read `slm-from-scratch` for the map; read this for
the engineering.

**Governing idea:** data mix and the training loop's *instrumentation* — not model architecture —
decide whether the project succeeds. The architecture is a solved, copy-unchanged modern nanoGPT
(RoPE · RMSNorm · SwiGLU · Flash/GQA · tied embeddings). Where your judgment and your bugs live is
**which text, in what proportion, tokenized how, trained with what guardrails.**

---

## Part A — Data collection & curation

### A1. Blend general + domain — the framing decision, not a hyperparameter
Training *from scratch* means the model **does not already speak the language.** Unlike continued
pretraining (which starts from a fluent base and can go ~99% domain), you must keep a large slice of
**general** text or the model never learns fluent language at all.
- Empirical sweet spot is often **~45–60% domain / 40–55% general.** More domain (e.g. 75%+) tends
  to **overfit** the narrow corpus and *lose* general fluency without gaining reasoning.
- This is the single highest-leverage data decision. Treat it as a thing you **sweep and measure**
  (see B4), not a constant you guess.

### A2. Registry-driven sources — reproducibility is the deliverable
Keep a **source registry** where each entry is `{repo, glob, text_key, bucket: general|domain,
target_tokens, license}`. Stream open datasets (HF parquet); don't download 100 GB you'll read once.
- Keep **one strong general source** (e.g. FineWeb-Edu) + **1–5 domain sources.**
- **Record HF id, token count, and license for every source.** A cost/token/license table is part
  of what makes the project reproducible — the record *is* the deliverable, not just the weights.
- **Probe before you trust:** run ~200 docs from each source to confirm it streams and to find its
  real text column. Datasets use `text` / `content` / `abstract` / `clean_text` inconsistently — a
  `get_text` helper should try a known list of keys, then fall back to the **longest string field**.

### A3. Data mix is a RUNTIME knob — never re-tokenize to change ratios
Tokenize **each source to its own `.bin` file once**, then let the data loader sample sources by
weight **per sequence** at train time (memmap, nothing loads into RAM). This means you can sweep
50/50 vs 65/35 vs 80/20 **without re-tokenizing anything.** This one design choice is what makes an
ablation sweep affordable. See `references/data-collection.md` for the `MixDataLoader` pattern.

### A4. Over-train past Chinchilla-optimal — it's expected for a small model
For a small model the ceiling is **capacity, not data.** Repeating a ~10B corpus to 20B tokens is
fine and normal — small models are cheap to train long. Don't stop at the "compute-optimal" token
count; small models keep improving in *fluency* well past it (even as *reasoning* stays capacity-
bound).

### A5. Decontaminate — the most common silent failure
Build **pretraining and SFT data from *train* splits only.** Hold out val/test for eval. Eval
leakage silently inflates every number and invalidates the whole result. Check it explicitly.

Full detail (source registry schema, streaming shards vs partial parquet, license gotchas, text-
column drift, corpus sizing): **`references/data-collection.md`**.

---

## Part B — Training engineering

### B1. Custom BPE tokenizer on the *blended* corpus
- Byte-level BPE (e.g. **32k** vocab) trained on a **round-robin blend of general + domain** docs —
  not domain-only (wastes vocab on rare tokens, hurts general fluency).
- **Reserve chat/SFT special tokens up front:** `<|endoftext|> <|pad|> <|system|> <|user|>
  <|assistant|>`. Reserving them now means you never resize embeddings later.
- **Fertility (tokens/word) on dense domain jargon is the quality gate.** Lower = better domain fit.
  Pharma hit **1.57** — long technical terms compress to 1–2 tokens instead of 5–6. If fertility is
  high (>~1.8) your vocab fits the domain poorly: add domain docs to the tokenizer blend or raise
  vocab size.
- Truncate each training doc (~5000 chars) — BPE needs only local context; un-truncated docs blow
  up the trainer's memory.

### B2. Shard-parallel tokenization → `uint16` `.bin`
- Fan parquet files across many CPU workers; each writes one **`uint16`** shard (valid because
  `vocab < 65536`). ~100× faster than a single-stream iterator at tens of billions of tokens.
- `<|endoftext|>` between docs; hold out the first ~2M tokens/source as **val**; `finalize`
  concatenates shards into `<source>.{train,val}.bin`.
- On cloud volumes, **`reload()` before reading** — warm containers hold stale mounts (this causes
  `cannot mmap an empty file`).

### B3. The hand-written DDP training loop — non-negotiable features
`torchrun --standalone --nproc-per-node=N train.py --config_file <run>/config.json`. It **must**
have (each of these earns its keep in a real run):
- **Cosine LR + warmup, gradient accumulation, grad clipping.** Weight-decay 2D params only — never
  norms or biases.
- **Per-source validation loss.** The *only* way to compare data mixes at a matched step. Without
  it you cannot judge a sweep. Required for any run you'll compare.
- **Live metrics to a shared dict** (watch/cancel losers in real time) **+ durable `metrics.jsonl`**,
  rank-0 only.
- **Self-abandonment** — auto-kill diverging/plateaued runs: NaN-streak guard, val-loss ceiling
  after `min_steps`, patience-based plateau detection. Broadcast the decision from rank 0. This is
  what makes a *parallel sweep* cheap — bad options kill themselves before they cost money.
- **Resume from `latest.pt`, never restart.** Survives container retries. Save **best-by-val**
  separately from latest. (A Modal auto-retry once *overwrote* a good checkpoint because the loop
  restarted instead of resuming — resume is not optional.)

Full annotated loop, config-as-dataclass pattern, and the DDP gotchas: **`references/training-loop.md`**.

### B4. Ablation sweep — vary a few knobs cheaply, judge at a matched step
Run **5–7 short runs, one GPU each, in parallel**, and compare them at a **matched step** by
per-source val-loss. Vary only the highest-impact knobs:
- **Learning rate** (e.g. 3e-4 / 6e-4 / 1e-3 / 1.5e-3) — usually the biggest lever; **smaller for
  bigger models.**
- **Data mix** (50/50, 65/35, 80/20 domain:general).
- **One architecture variant** (e.g. GQA on/off) — often ~free and informative.
Then promote the winning config to a **production fleet** (a few medium multi-GPU runs), then one
**long winner run** → SFT → eval. Never skip the cheap smoke test — it catches pipeline bugs for
cents. Gate order and budgeting: see `slm-from-scratch`.

### B5. SFT (instruction tuning) — the one detail that matters
- Chat template `<|user|>\n{prompt}<|assistant|>\n{response}<|endoftext|>`, and **mask the loss to
  response tokens only** (prompt tokens = `ignore_index` −1). The model must learn to *answer*, not
  to echo the prompt.
- Mix domain instruction/QA + a **general instruction slice** so it stays a generalist.
- Short (~3 epochs), **low LR (~1.5e-5)**, cosine decay. Build SFT data from **train** splits only.
- **SFT targets: use `.reshape()`, not `.view()`** — sliced targets are non-contiguous and `.view()`
  throws.

### B6. Eval — zero-shot, capability-targeted, always with a chance baseline
- Prefer **zero-shot scoring** (e.g. multiple-choice by length-normalized answer-likelihood) so you
  can track real knowledge **throughout pretraining**, not only after SFT.
- **Always report the chance baseline** next to the score (4-option MCQ = 0.25). Separate **fluency**
  (val-loss ↓, coherent generations) from **reasoning** (task accuracy). A small model routinely
  wins the first and is **capacity-bound** on the second — say which, plainly, and don't dress up a
  ~chance score as success.

---

## Cost & reproducibility discipline
- Rent per-second GPUs; estimate `GPU-hrs × rate × GPU-count` per phase and budget the whole project
  up front. Worked example: pharma-slm ≈ 100 H100-hrs, ≈ $400–700 on a $1,000 budget.
- Run the sweep **in parallel** (one GPU per ablation) — N runs finish in one run's wall-clock.
- **`--detach` / server-side spawn every long job** so a closed laptop can't kill an overnight run.
- Publish a cost table. Honesty about spend is part of reproducibility.

## Gotchas checklist (real bugs — check these first)
1. **Config field silently dropped** — declare every field on the dataclass; warn on unknown keys.
2. **`cannot mmap an empty file`** — `reload()` cloud volumes before read; guard empty/tiny files.
3. **Live metrics missing** — put orchestration deps (e.g. `modal`) in the *GPU* image too, not just the driver.
4. **`UnboundLocalError: torch`** — import `torch` / `torch._dynamo` at **module level**, never inside a function.
5. **`.view()` on non-contiguous SFT targets** — use `.reshape()`.
6. **Laptop sleep killed an overnight run** — `--detach` + server-side drivers.
7. **Auto-retry overwrote a good checkpoint** — resume `latest.pt`, don't restart.
8. **Eval leakage** — built SFT/pretrain from a split that overlaps eval. Decontaminate; verify.

## References
- `references/data-collection.md` — source registry schema, streaming shards, text-column drift, the runtime `MixDataLoader`, corpus sizing, decontamination.
- `references/training-loop.md` — annotated DDP loop, config-as-dataclass, self-abandonment logic, resume semantics, sweep mechanics, Modal orchestration gotchas.

**North star:** finish able to state one honest, falsifiable sentence about what your model can and
cannot do — with per-source val curves and a chance-baselined eval that prove it.

## Reference project
Full worked implementation (Vizuara cohort, pharmaceutical domain):
`work/projects/experiments_and_courses/slm/pharma-slm` — its `CLAUDE.md` maps the repo; `src/`
(`data.py`, `prepare_data.py`, `tokenizer_train.py`, `train.py`, `sft.py`, `evaluate.py`) is the
copy-unchanged plumbing this skill dissects. Companion skill: `slm-from-scratch` (the playbook).
