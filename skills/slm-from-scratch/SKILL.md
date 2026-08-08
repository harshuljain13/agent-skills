---
name: slm-from-scratch
description: >-
  Domain-agnostic playbook + starter kit for training your own Small Language Model
  (~100M–1.3B params) FROM SCRATCH (no borrowed weights) on rented GPUs — reproducibly
  and on a fixed budget. Works for ANY domain (medical, legal, finance, code, bio,
  scientific, support, etc.). Use when the user wants to pretrain a domain LLM, or asks
  about data mixing, custom tokenizer training, DDP training loops, ablation sweeps,
  SFT/instruction tuning, zero-shot eval, cloud-GPU (Modal) orchestration, or "how do I
  build a small language model for <domain>". Adapt by editing one registry + eval tasks;
  the rest of the pipeline is reused unchanged.
---

# Build a domain-specific SLM from scratch (any domain)

A **repeatable, domain-agnostic recipe** for `raw domain text → a working, instruction-tuned
small language model`, trained from random init on rented GPUs, with every experiment, cost,
and command recorded so it reproduces end-to-end. Optimized for **learning + an honest,
falsifiable claim about what your model can and cannot do** — not for topping a leaderboard.

**The key insight that makes it reusable:** ~90% of the pipeline is domain-independent. To
target a new domain you edit **two things** — the *source registry* (which corpora) and the
*eval tasks* (how you measure the capability you care about). Everything else (model, tokenizer
trainer, data loader, training loop, SFT, serving) is copied unchanged. See
`references/adaptation-guide.md` for the exact per-domain checklist and
`references/sources.template.py` for the fill-in source registry.

---

## The mental model: run it like a research team, not one big job

Never start with the expensive run. Escalate through gates, each answering one question cheaply
before you spend on the next. Only the final run is expensive.

| Gate | Question it answers | Scale |
|---|---|---|
| 0. **Smoke** (tiny vocab, tiny data, ~60 steps, 1 GPU) | Does the pipeline run end-to-end without crashing? | cents |
| 1. **Tokenizer** (custom BPE on blended corpus) | Is my vocab efficient on domain text? (measure fertility) | ~$1 |
| 2. **Data prep** (shard-parallel tokenization) | Can I tokenize the whole corpus fast + cheap? | a few $ |
| 3. **Ablation sweep** (5–7 short runs, 1 GPU each, in parallel) | Best LR / data-mix / arch at a matched step? | ~1 GPU-hr total |
| 4. **Production fleet** (a few medium runs, multi-GPU) | Best domain-vs-general mix at real scale? | ~10s of GPU-hrs |
| 5. **Winner** (one long run) → SFT → eval | The final model + an honest capability report | ~50 GPU-hrs |

Budget the whole project up front and track spend against it. Design each gate to **kill bad
options** before they cost money.

> **Worked example (pharma-slm):** 350M params (`dim 1024 × 24L × 16H`), ~20B tokens, ≈$400–700
> total on a $1,000 budget. Result: fluent domain prose, but ~chance on hard MCQ — *proven* a
> capacity limit (5× training + 3× data didn't move the score). Use this as a shape to expect,
> not a target. Your domain's numbers will differ.

---

## The pipeline, stage by stage (domain-agnostic)

### 1. Data — blend general + domain, record licenses, over-train deliberately
- **Blend general + domain text.** Training *from scratch* means the model doesn't already speak
  the language — so keep a lot of general text. Empirically the sweet spot is often **~45–60%
  domain**, NOT the ~99% that *continued-pretraining* papers use (they start from a fluent model;
  you don't). This framing decision matters more than any hyperparameter.
- **Registry-driven sources** (`references/sources.template.py`): each entry is `{repo, glob,
  text_key, bucket: general|domain, target_tokens}`. Stream open datasets (HF parquet). Record
  HF id, token count, and license for every source — reproducibility is the deliverable.
- **Over-training past Chinchilla-optimal is expected** for a small model — repeating a 10B corpus
  to 20B tokens is fine. Small models are cheap to train long; the ceiling is capacity, not data.
- **Data mix is a RUNTIME knob** (see loader) — sweep mix ratios without ever re-tokenizing.

### 2. Tokenizer — custom BPE on the *blended* corpus
- Byte-level BPE (e.g. 32k vocab) on a **round-robin blend** of general + domain docs — not
  domain-only (wastes vocab, hurts general fluency).
- **Reserve chat/SFT special tokens up front**: `<|endoftext|> <|pad|> <|system|> <|user|>
  <|assistant|>` — so you never resize embeddings later.
- **Measure fertility** (tokens/word) on dense domain jargon as the quality gate. Lower = better
  domain fit (pharma hit 1.57 — long technical terms became 1–2 tokens instead of 5–6).
- Truncate each training doc (~5000 chars) — BPE needs only local context; un-truncated docs blow
  up the trainer's memory.

### 3. Tokenize the corpus — shard-parallel, write `uint16` `.bin` shards
- Fan parquet files across many CPU workers; each writes one `uint16` shard (`vocab < 65536`).
  ~100× faster than a single-stream iterator for tens of billions of tokens.
- `<|endoftext|>` between docs; hold out first ~2M tokens/source as `val`; `finalize` concatenates
  shards into `<source>.{train,val}.bin`. On cloud volumes, **`reload()` before reading**.

### 4. Model — modern, compact, *readable* decoder-only Transformer ("modern nanoGPT")
| Component | Choice | Why |
|---|---|---|
| Positional | **RoPE** | length behavior, no learned pos-emb |
| Norm | **RMSNorm**, pre-norm, fp32 | cheaper + stable |
| FFN | **SwiGLU** (~2/3·4·dim, rounded to `multiple_of`) | modern standard |
| Attention | **Flash** via `F.scaled_dot_product_attention(is_causal=True)`; optional **GQA** | fast; GQA ~free at inference |
| Embeddings | **tied** in/out | saves params on a small model |
| Precision | **bf16** + `torch.compile` (suppress_errors→eager) | throughput |
| Init | residual-proj weights × `0.02/sqrt(2·n_layers)` | stable deep init |

Size via `dim × n_layers × n_heads` (350M ≈ `1024×24×16`; 1.3B ≈ `2048×24×16`). Config is a plain
dataclass merged from a dict, so sweeps generate configs programmatically.

### 5. Train — hand-written DDP loop with the non-negotiable features
`torchrun --standalone --nproc-per-node=N train.py --config_file <run>/config.json`. Must have:
- Cosine LR + warmup, gradient accumulation, grad clipping.
- **Per-source validation loss** — the *only* way to compare data mixes at a matched step.
- **Live metrics** to a shared dict (watch/cancel losers in real time) + durable `metrics.jsonl`,
  rank-0 only.
- **Self-abandonment** — auto-kill diverging/plateaued runs: NaN-streak guard, val-loss ceiling
  after `min_steps`, patience-based plateau. Broadcast the decision from rank 0. This is what
  makes a parallel sweep cheap.
- **Resume from `latest.pt`** (survives container retries); save **best-by-val** separately.
  Weight-decay 2D params only (never norms/biases).

### 6. SFT (instruction tuning) — the one detail that matters
- Chat template `<|user|>\n{prompt}<|assistant|>\n{response}<|endoftext|>`, and **mask the loss to
  response tokens only** (prompt = ignore_index −1). Learn to answer, not to echo.
- Mix domain instruction/QA data + a slice of general instructions so it stays a generalist.
  **Decontaminate**: build SFT from *train* splits, hold out *val/test* for eval. Short (~3 epochs),
  low LR (~1.5e-5), cosine decay.

### 7. Eval — zero-shot, capability-targeted, always with a baseline
- Prefer **zero-shot scoring** (e.g. multiple-choice by length-normalized answer-likelihood) so you
  track real knowledge throughout pretraining, not just post-SFT.
- **Always report the chance baseline** next to the score (4-option = 0.25). Separate **fluency**
  (val-loss ↓, coherent generations) from **reasoning** (task accuracy) — a small model often wins
  the first and is capacity-bound on the second. Say which, plainly.
- Choose eval tasks that expose *your domain's* target capability. This is domain-specific — pick
  or build them per project (see adaptation guide).

### 8. Serve + (optionally) RAG
- Scale-to-zero endpoint (cheap GPU + FastAPI): `/generate`, `/mcq`/task route, `/health`.
  `reload()` the volume; strip `_orig_mod.` prefixes from `torch.compile`'d state dicts on load.
- **RAG fixes hallucination without scaling the model**: vector index over domain passages,
  retrieve top-k, answer grounded with citations. Cheaper than a bigger model when the failure is
  factual *recall*, not *reasoning*.

---

## Cost discipline
- Rent per-second GPUs; know your current rates and estimate `GPU-hrs × rate × GPU-count` per phase.
- Run the sweep **in parallel** (one GPU per ablation) — N runs finish in one run's wall-clock.
- `--detach` / server-side spawn **every** long job so a closed laptop can't kill it.
- Publish a cost table. Honesty about spend is part of reproducibility.

## Gotchas checklist (real bugs — check these first when something breaks)
1. **Config field silently dropped** — declare every field on the dataclass; warn on unknown keys.
2. **`cannot mmap an empty file`** — `reload()` cloud volumes before read; guard empty/tiny files.
3. **Live metrics missing** — put orchestration deps in the *GPU* image too, not just the driver.
4. **`UnboundLocalError: torch`** — import `torch`/`torch._dynamo` at module level, never inside a fn.
5. **`.view()` on non-contiguous SFT targets** — use `.reshape()`.
6. **Laptop sleep killed an overnight run** — `--detach` + server-side drivers.
7. **Auto-retry overwrote a good checkpoint** — resume `latest.pt`, don't restart.

## How to use this skill for a NEW domain
1. Read `references/adaptation-guide.md` — it lists exactly which files you edit vs copy unchanged.
2. Copy `references/sources.template.py` → `sources.py`, fill in your domain + general corpora.
3. Pick/build eval tasks that expose your target capability (with a chance baseline).
4. Copy the reference plumbing (model / data / train / sft / prepare_data / tokenizer / Modal
   harness) **unchanged** — it's domain-independent.
5. Run the gates in order (smoke → tokenizer → prep → sweep → fleet → winner). Never skip smoke.
6. If reasoning is capacity-bound at your size: **scale params** (bump `dim`/`n_layers`, re-run;
   re-tune LR *down* for bigger models) or add **RAG** if the failure is recall. State which your
   evidence supports.

**North star:** finish able to state one honest, falsifiable sentence about what your model can and
cannot do — and point to the experiments that prove it.

## Reference project
Full worked implementation (Vizuara cohort, pharmaceutical domain):
`work/projects/experiments_and_courses/slm/pharma-slm` — its `CLAUDE.md` maps the repo; treat its
`src/` as the copy-unchanged plumbing this skill's templates plug into.
