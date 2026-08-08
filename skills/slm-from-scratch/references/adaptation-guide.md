# Adapting the pipeline to a new domain

The whole point of this skill: **~90% of the code is domain-independent.** To target a new
domain you edit a small, well-defined surface and copy the rest unchanged.

## What you edit vs. copy

| File / concern | Domain-specific? | Action |
|---|---|---|
| `sources.py` — SOURCES registry | **YES** | Fill in your corpora (`templates/sources.template.py`). The registry's helper functions are generic — copy them. |
| Eval tasks (`evaluate.py::load_task`) | **YES** | Add loaders for tasks that expose *your* target capability. |
| SFT data builders (`sft_data.py`) | **YES** | Point at your domain's instruction/QA datasets; keep a general slice. |
| Serving prompts / demo (`serve.py`, `site/`) | **YES (light)** | Swap sample questions, task route, RAG passages. |
| Data mix ratios (`configs/*.py`) | **Tune** | Sweep them — start ~50% domain and let the fleet decide. |
| Model size (`dim`/`n_layers`) | **Tune** | Start 100–350M; scale only if eval proves capacity-bound. |
| `model.py`, `data.py`, `train.py`, `sft.py`, `prepare_data.py`, `tokenizer_train.py`, Modal harness | **NO** | Copy unchanged. |

## Step-by-step for a new domain

1. **Define the deliverable claim.** Write the one honest sentence you want to be able to prove
   ("a 200M legal-SLM drafts fluent clause boilerplate but can't do multi-step statutory
   reasoning"). This dictates your eval tasks and success bar.

2. **Fill the source registry.** Copy `templates/sources.template.py` → `sources.py`. Keep one
   strong general source (FineWeb-Edu) + 1–5 domain sources. Record every license. Verify each
   dataset streams and find its real text column (a quick `probe` over ~200 docs).

3. **Retrain the tokenizer** on your blend. Sanity-check **fertility** on a sentence dense with
   your domain's jargon — if it's high (>~1.8), your vocab is a poor fit; add domain docs to the
   tokenizer's blend or raise vocab size.

4. **Pick/build eval tasks.** You need at least one zero-shot, capability-targeted metric with a
   **known chance baseline**. Reuse an existing benchmark if one fits your domain; otherwise build
   a small MCQ/QA set from held-out data. Never train on it.

5. **Build SFT data**, decontaminated from eval. Mix domain instruction/QA + a general instruction
   slice so the model stays a generalist.

6. **Run the gates in order** — smoke → tokenizer → prep → ablation sweep → production fleet →
   winner → SFT → eval. Don't skip smoke; it catches pipeline bugs for cents.

7. **Read the result honestly.** Report fluency and reasoning separately, each with its baseline.
   If capacity-bound: scale params (re-tune LR *down*) or add RAG if the failure is recall.

## Sweep design (what to vary, cheaply)
Vary only the few highest-impact knobs in short parallel runs, judged at a **matched step** by
per-source val-loss:
- **Learning rate** (e.g. 3e-4 / 6e-4 / 1e-3 / 1.5e-3) — usually the biggest lever; smaller for
  bigger models.
- **Data mix** (e.g. 50/50, 65/35, 80/20 domain:general).
- **One architecture variant** (e.g. GQA on/off) — often ~free, informative.

## Per-domain gotchas
- **Licenses**: some datasets are non-commercial or require `trust_remote_code`. Record and respect.
- **Text column drift**: datasets use `text`/`content`/`abstract`/`clean_text` inconsistently —
  `get_text` tries a list then falls back to the longest string field.
- **Partial HF parquet**: big datasets sometimes expose only a partial auto-parquet branch; use the
  streaming-shard path (`iter_source_shard`) to read the full dataset instead.
- **Eval leakage**: the most common silent error. Build SFT/pretrain from train splits only.
