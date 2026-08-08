"""
Source registry for a NEW domain — the main file you edit per project.

Fill in SOURCES with your corpora. Everything downstream (tokenizer, shard-parallel
tokenization, mixing data loader) reads this registry unchanged. Rules of thumb:
  - Keep ONE strong `general` source (English fluency) even for a niche domain — you train
    from scratch, so the model must learn language, not just jargon. FineWeb-Edu is a solid default.
  - Add 1–5 `domain` sources. `target_tokens` is a soft budget per source (over-training is fine).
  - `text_key` is the column(s) holding the text; the loader tries them in order, then falls back
    to the longest string field.
  - Record the license of every source in your README.

Aim: general ≈ 40–55% of the *final training mix* (mix is a runtime knob, not set here).
"""
from __future__ import annotations

SOURCES = {
    # ---- general English (fluency) — keep at least one ----
    "fineweb_edu": dict(
        repo="HuggingFaceFW/fineweb-edu", glob="sample/10BT/*.parquet",
        text_key=["text"], bucket="general", target_tokens=12_000_000_000,
    ),

    # ---- YOUR DOMAIN sources — replace these examples ----
    # Example patterns by domain (pick/replace with real HF datasets + verify licenses):
    #   legal   -> court opinions, statutes, contracts    (e.g. pile-of-law subsets)
    #   finance -> filings, earnings calls, financial news
    #   code    -> a permissively-licensed code corpus + docs
    #   bio/sci -> paper abstracts/full-text, textbooks, guidelines
    "domain_main": dict(
        repo="ORG/YOUR_DATASET", glob="**/*.parquet",
        text_key=["text", "content", "abstract"], bucket="domain",
        target_tokens=6_000_000_000,
    ),
    # "domain_extra": dict(
    #     repo="ORG/ANOTHER_DATASET", glob="**/*.parquet",
    #     text_key=["clean_text", "text"], bucket="domain", target_tokens=1_000_000_000,
    # ),
}


# ------------------------------------------------------------------------------------------
# The functions below are domain-independent — copy them as-is from the reference project's
# src/sources.py (list_parquet_files, get_text, iter_texts_from_files, iter_texts,
# iter_source_shard). They resolve HF parquet globs (including the hidden
# `@refs/convert/parquet` auto-conversion branch) and stream text for tokenization.
# ------------------------------------------------------------------------------------------
