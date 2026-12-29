# Citation verification — the mechanical protocol

**A reference that turns out not to exist is worse than a missing one.** It is the cheapest possible
way to lose a reviewer's trust in everything else you wrote, and it is the failure mode that has hurt
this work most. An LLM drafting a bibliography produces plausible wrong arXiv IDs *reliably* — not
occasionally. Assume every ID you did not personally resolve is wrong.

This file is a procedure, not a principle. Run it.

---

## The rule

> **No citation appears in prose until its ID resolves and its title, authors, venue, and year match
> what you wrote.** Not in a hedge. Not in a footnote. Not with a "[cite]" placeholder that someone
> will fix later. Nobody fixes it later.

Three states, marked on every entry:

| Mark | Meaning | May appear in prose? |
|---|---|---|
| `✓ verified` | ID resolved; title, authors, venue, year all confirmed against the record | **yes** |
| `⚠ verify` | exists but one field unconfirmed (usually venue or year) | no — fix it first |
| `TBD` | recalled from memory, not resolved | **never** |

While any entry is not `✓`, the `.bib` carries a header warning. When the last one clears, delete the
header — that deletion is the signal the bibliography is done.

---

## How to verify, per source type

| Source | How to confirm |
|---|---|
| arXiv | Fetch `https://arxiv.org/abs/<id>`. Confirm title **and** first author. A right-shaped ID pointing at a different paper is the most common LLM error. |
| ACM / IEEE / Springer | Resolve `https://doi.org/<doi>`. If paywalled, the landing page still shows title, authors, venue, year — that is enough. |
| Journal (no DOI to hand) | Find it in the publisher's index or PubMed. Record volume, issue, pages. |
| Model / product | Cite the model card or official release post as a first-class reference. BEDTime and The Verifier Tax both cite released models directly. Don't skip a model because it has no paper. |
| Dataset | Cite the dataset's own paper **and** its distribution page with its licence. |
| Classical / pre-modern text | Name the **edition and translator**, plus chapter and verse. "Charaka Samhita" with no edition is not traceable; editions differ, and that difference is sometimes the finding. |
| Secondary review article | Verify the review *and* flag that a claim inside it is second-hand. Say which claims you took from a review rather than a primary source. |

### The specific traps

1. **Right-shaped ID, wrong paper.** `arXiv:2510.25409` is a real ID. Whether it is *your* paper is a
   separate question. Always confirm the title.
2. **Venue inflation.** A workshop paper cited as the main conference. A preprint cited as the
   journal version. Check which one you actually read.
3. **Author-list drift.** Three authors remembered for a six-author paper. Confirm the first author
   and the count.
4. **Year off by one.** Preprint year vs publication year. Cite the version you read, and say which.
5. **arXiv-ifying everything.** If a peer-reviewed version exists, cite *that*. All five readable
   exemplar papers distinguish `arXiv preprint arXiv:NNNN` from `In Advances in Neural Information
   Processing Systems`. Flattening everything to an arXiv ID reads as not having checked.
6. **Citing a doc that no longer exists.** Internal cross-references rot. A prior-art map resting on
   a deleted file is **void, not stale** — rebuild it from read papers rather than trusting the
   summary.

---

## The grep gate

Make it mechanical. Two commands, run before every submission and before every claim of "done":

```bash
# 1. no unverified entries remain
grep -c 'TBD\|⚠ verify' paper/references.bib          # must be 0

# 2. every \cite key exists in the bib
grep -oh '\\cite[tp]*{[^}]*}' paper/*.tex \
  | tr -d '\\citetp{}' | tr ',' '\n' | sort -u > /tmp/cited
grep -oh '^@[a-z]*{[^,]*' paper/references.bib \
  | sed 's/.*{//' | sort -u > /tmp/defined
comm -23 /tmp/cited /tmp/defined                       # must be empty
```

A third check worth automating once: resolve every arXiv ID in the bib and diff the fetched title
against the stored one. One script, run once a month, catches the whole class.

---

## Counts and venue mix (what a real bibliography looks like)

Observed across the exemplars, so you can tell whether yours is thin:

| Paper shape | References | arXiv-only share |
|---|---|---|
| Workshop / short paper | 12–14 | ~60% (SAFARI 9/14, GRPO 9/14) |
| Focused agents/benchmark paper | 28–33 | ~40% (BinEval ~13/33, Verifier Tax 28 total) |
| Full benchmark spanning domains | 60–70 | ~50% (BEDTime ~35–40 of 68) |

Two things to take from this:

- **A roughly 40–60% arXiv-only share is normal** for current LLM work. Don't manufacture
  peer-reviewed citations to look rigorous.
- **But cite the real venue for older, domain-specific work.** BEDTime cites medical and time-series
  journals directly. A bibliography that is 100% arXiv tells a reviewer you only read the last two
  years.

**Cite dataset sources at the point of use** — in the table that uses them — not only in a
related-work block. BEDTime cites its five dataset sources individually inside Table 1.

---

## When you cannot get the paper

Say so, plainly, in writing. Do not infer content from a title and an abstract snippet and then
describe it as if you read it.

The honest forms:

- "Paywalled; no preprint or author copy found. We describe it from its abstract only."
- "Gated behind a data-access request; we have not inspected the items."
- "We read the published version; the appendix was not available."

One of the exemplar papers (HeapLens) could not be read at all for this very reason, and the correct
move was to assert nothing about its contents. A stated gap costs you a sentence. A fabricated
description costs you the paper.

**Before giving up, check for a mirror.** ACM and IEEE pages 403 routinely, but the same paper often
sits on arXiv under a different ID. The Verifier Tax is paywalled at
`10.1145/3786335.3813160` and readable in full at `arXiv:2603.19328` — cite the ACM version, read the
mirror, and say which you read. Check: arXiv, the authors' pages, Zenodo, the lab's site, and the
proceedings table of contents.

**Two traps when a fetch tool is between you and the text.** Many tools cap literal quoted spans
(around 125 characters), so an "abstract" stitched from short fragments is a close paraphrase, **not
a certified quote** — label it as such and never paste it into a citation as exact text. And a venue
is not implied by an ID: `arXiv:2509.05215` has **no** ACM venue attached, so describing it as an ACM
paper would be an invention on top of a correct ID.
