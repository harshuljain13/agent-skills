# Data collection & curation — the engineering

Getting the corpus right is most of the battle for a from-scratch SLM. This is the deep version of
Part A of the skill.

## Source registry — the single domain-specific surface
Every source is one declarative entry. Keep general and domain sources in one registry, tagged by
bucket:
```python
SOURCES = {
  "fineweb_edu": dict(repo="HuggingFaceFW/fineweb-edu", glob="data/*.parquet",
                      text_key="text",     bucket="general", target_tokens=6_000_000_000,
                      license="ODC-By"),
  "pubmed_abs":  dict(repo="<org>/pubmed-abstracts",     glob="*.parquet",
                      text_key="abstract", bucket="domain",  target_tokens=7_000_000_000,
                      license="<record it>"),
  # 1 strong general + 1–5 domain sources
}
```
Helper functions over the registry are **generic — copy them unchanged.** Only the entries are
domain-specific. Record **HF id, token count, and license for every source**; produce a table.

### Probe before you trust a source
Before committing GPU time, stream ~200 docs from each source and check:
- It actually streams (auth, `trust_remote_code`, partial parquet — see below).
- The **real text column**. Datasets disagree: `text` / `content` / `abstract` / `body` /
  `clean_text`. A robust `get_text(record)` tries a known key list, then **falls back to the longest
  string field** in the record.
- Rough token count vs your `target_tokens`, so the mix comes out where you intend.

### Streaming shards vs partial auto-parquet
Big HF datasets sometimes expose only a **partial auto-generated parquet branch** — you'll silently
read a fraction of the data. Use the **streaming-shard path** (iterate the source's real shards)
rather than the convenience parquet when you need the full dataset. Verify token counts match
expectations; a mix that's off because a source under-delivered is a subtle, expensive bug.

### Licenses
Some datasets are **non-commercial** or require `trust_remote_code=True`. Record the license per
source and respect it — this matters if the model is ever shared or served. The license column is
part of the reproducibility table, not an afterthought.

## The blend ratio — sweep it, don't guess
- From-scratch models need general text to learn language. Start at **~50% domain** and let the
  ablation fleet decide (65/35, 80/20, 50/50).
- **>~75% domain tends to overfit** the narrow corpus: general val-loss rises, the model gets
  brittle, and reasoning does **not** improve to compensate.
- The ratio interacts with tokenizer fertility and eval — judge it by **per-source val-loss at a
  matched step**, never by vibes.

## Data mix as a RUNTIME knob — `MixDataLoader`
Tokenize each source to its own `.bin` **once**; sample sources by weight at train time. Nothing
loads into RAM (memmap); ratios change with a config value, no re-tokenization.
```python
class MixDataLoader:
    def __init__(self, sources, mix, seq_len, batch_size):
        # sources: {name: path to <name>.train.bin}; mix: {name: weight}
        self.data = {n: np.memmap(p, dtype=np.uint16, mode="r") for n, p in sources.items()}
        self.names, self.weights = zip(*mix.items())
        # normalize weights → per-sequence source sampling probabilities
    def next_batch(self):
        # for each sequence in the batch: pick a source ~ weights, take a random
        # seq_len+1 window from that source's memmap → (x, y)
        ...
```
Why this matters: the entire ablation sweep over data mixes costs **zero extra tokenization** — you
change `mix` and rerun. This is the design choice that makes sweeping affordable.

## Corpus sizing
- Aim for a domain corpus in the **~5–15B token** range for a 100–350M model, blended with general
  text, then **over-train** (repeat to ~2× tokens). Small models keep gaining fluency past the
  compute-optimal point.
- Hold out ~2M tokens per source as **val** before concatenating shards — you need per-source val to
  compare mixes.

## Decontamination — do it, then verify it
- Build **pretraining and SFT data from *train* splits only.** Never let eval val/test text into
  training.
- For SFT especially: if your instruction/QA data derives from the same benchmark you evaluate on,
  you'll leak. Filter SFT examples against eval questions and spot-check.
- Eval leakage is the **most common silent failure** — it inflates every number and makes the whole
  result meaningless. Treat "did I decontaminate?" as a required checklist item, not a hope.
