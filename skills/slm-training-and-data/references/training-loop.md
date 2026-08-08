# The training loop — annotated

The architecture is copy-unchanged modern nanoGPT. The **loop** is where runs live or die. This is
the deep version of Part B3–B4.

## Config as a plain dataclass, merged from a dict
Keep `ModelConfig` / `TrainConfig` as plain dataclasses merged from a dict via a `merge_config`
that **warns on unknown keys**. Two payoffs:
1. **Sweeps generate configs programmatically** — a sweep is a loop that emits config dicts.
2. **Cloud serialization is trivial** — the config is just data you hand to the GPU function.
Declare **every** field on the dataclass. A field only present in the dict but missing from the
dataclass is **silently dropped** — the classic "why did my LR change do nothing?" bug.

## Launch
```
torchrun --standalone --nproc-per-node=N train.py --config_file <run>/config.json
```

## Non-negotiable loop features (why each exists)

### Optimizer / schedule
- **Cosine LR + linear warmup**, **gradient accumulation** (to hit a large effective batch on few
  GPUs), **grad clipping** (stability).
- **Weight-decay 2D params only** — apply WD to matrices, **not** to norms/biases/1-D params.
- **bf16 + `torch.compile`** (with `suppress_errors → eager` fallback) for throughput.
- Residual-projection init scaled by `0.02 / sqrt(2 · n_layers)` for stable deep init.

### Per-source validation loss — the measurement that enables everything
Evaluate val-loss **per source** at intervals. This is the **only** way to compare data mixes at a
matched step: a run trained 50/50 vs 65/35 is only comparable if you can see domain-val and
general-val **separately**. Any run whose mix you want to compare against another **must** log
per-source val. Log to durable `metrics.jsonl` (rank-0 only) and a live shared dict.

### Self-abandonment — what makes parallel sweeps cheap
Auto-kill runs that are clearly losing, so a 7-run sweep doesn't pay for 7 full runs:
- **NaN-streak guard** — N consecutive non-finite losses → abort (usually LR too high).
- **Val-loss ceiling after `min_steps`** — if val is above a threshold once past warmup, this
  config is a loser; kill it.
- **Patience-based plateau** — no val improvement for `patience` evals → stop.
- **Broadcast the decision from rank 0** so all ranks in a DDP run stop together (don't let ranks
  disagree about whether to continue).

### Resume, don't restart — checkpoint semantics
- **Resume from `latest.pt`.** Cloud schedulers retry containers; a loop that *restarts* on retry
  throws away progress — and worse, an auto-retry once **overwrote a good checkpoint**. Resume is a
  correctness requirement, not an optimization.
- Save **best-by-val separately** from `latest.pt`. `latest` is for resume; `best` is the artifact.
- Strip `torch.compile`'s `_orig_mod.` prefixes from state dicts on load/serve.

## Ablation sweep mechanics
- **5–7 short runs, one GPU each, in parallel.** With self-abandonment, losers die early, so total
  spend ≈ one full run's wall-clock.
- **Judge at a matched step** (e.g. step 2250) by per-source val-loss — not at "whenever each run
  happened to stop."
- Vary only high-impact knobs: **LR** (biggest lever; smaller for bigger models), **data mix**, and
  **one arch variant** (GQA on/off is often ~free and worth knowing).
- Promote the winner's config to a **production fleet** (a few medium multi-GPU runs to pick the
  best domain mix at real scale), then **one long winner run**.

## SFT loop specifics
- Chat template `<|user|>\n{prompt}<|assistant|>\n{response}<|endoftext|>`.
- **Mask loss to response tokens only** — set prompt-token targets to `ignore_index` (−1). Learn to
  answer, not echo.
- Sliced/shifted targets are **non-contiguous** → build them with **`.reshape()`, not `.view()`**
  (`.view()` throws on non-contiguous tensors).
- ~3 epochs, LR ~1.5e-5, cosine decay, general-instruction slice mixed in.

## Cloud orchestration gotchas (Modal-flavored, generalizable)
- **Every long job detached** (`--detach` / `.spawn()`) — a closed laptop must not kill a run.
- **`vol.reload()` before reading a volume** — warm containers hold stale mounts (causes
  `cannot mmap an empty file` on finalize/serve).
- **Orchestration deps in the GPU image too** (e.g. `modal` inside the training image) so the
  `torchrun` subprocess can write live metrics — not only in the driver image.
- **Import `torch` / `torch._dynamo` at module level.** A local `import torch` inside a function
  shadows the module-level name → `UnboundLocalError: torch`.

## What "done" looks like
Per-source val curves that let you defend your mix choice, a best-by-val checkpoint, an SFT model,
and a zero-shot eval **with its chance baseline** — enough to state one honest, falsifiable sentence
about what the model can and cannot do (and point at the runs that prove it).
