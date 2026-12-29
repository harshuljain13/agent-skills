# The dated scoop search

The step that costs two days and saves two months. Its job is to answer one question
honestly: **has someone already published this, and how close did they get?**

## Contents

1. The standard to hit
2. Building the query list
3. Running the sweep
4. Non-arXiv sources
5. Reading the closest 3-5
6. Labeling scoop risk
7. Corrections section
8. What to write down

---

## 1. The standard to hit

A good review states its own method so a reader can audit it. The bar, taken from a real
13k-word example:

> Every arXiv ID in this review (54 of them, among 78 we looked up) was checked through
> the arXiv API. We downloaded the full HTML of the brief's references and read every
> section from which we quote.

Three commitments in that sentence, and all three matter:

1. **Every ID resolved through the API.** Not from memory, not from another paper's
   bibliography. Models hallucinate plausible arXiv IDs with alarming fluency, and a
   single fabricated reference can sink a submission. This is non-negotiable.
2. **Counted both ways** — IDs cited *and* IDs looked up. The ratio tells the reader how
   wide you cast.
3. **Read the sections you quote.** Quoting an abstract and implying you read the paper is
   the most common quiet dishonesty in related-work sections.

Also state the window: "September to early November 2026", with the search date. A scoop
search is a perishable claim and an undated one is worthless three weeks later.

## 2. Building the query list

Target ~25 queries. Fewer and you will miss a near-duplicate; many more and you stop
reading the results properly, which defeats the purpose.

Build them from four angles so that a paper using different vocabulary than yours still
surfaces:

**By mechanism** — the thing you are measuring, in the terms the systems community uses.
**By artifact** — the component names, including vendor-specific ones.
**By metric** — the cost unit you chose (dollars, joules, p99, cost-per-correct).
**By setting** — the axes (model size, language, PCIe, long context, quantization format).

Write each query as an arXiv API `search_query` expression. Field prefixes: `all:`, `ti:`
(title), `abs:` (abstract), `cat:` (category). Boolean operators `AND`, `OR`, `ANDNOT`, and
parentheses with quoted phrases work:

```
all:"KV cache" AND all:"disk"
abs:"prefix cache" AND abs:(cost OR dollar OR price)
all:("speculative decoding") AND all:(multilingual OR cross-lingual)
cat:cs.DC AND abs:"LLM serving" AND abs:"admission control"
ti:"quantization" AND abs:("FP4" OR "NVFP4" OR "MXFP4")
all:"agent" AND abs:("subagent" OR "recursive") AND abs:scheduling
```

Two habits that find the papers you'd otherwise miss:

- **Query for the baseline, not just your method.** People who beat your baseline are your real competition, and they describe themselves in the baseline's vocabulary.
- **Query for the negative result.** If someone already found that your effect doesn't exist, that paper will never phrase itself the way you do.

Keep the list in `queries.txt`, one query per line, `#` for comments. It is part of the
record — a reader should be able to re-run your search.

## 3. Running the sweep

```bash
python scripts/arxiv_scoop.py --queries queries.txt --since 2026-09-01 \
    --out docs/scoop-candidates.md --json docs/scoop-candidates.json
```

It sorts each query by submission date descending, filters to the window, dedups by arXiv
ID across queries, and emits a dated table plus a per-query hit count. It sleeps 3s between
calls, which is arXiv's requested rate — don't lower it, you'll get throttled and the run
will take longer.

Expect something like "27 date-sorted queries returned 293 distinct papers." That number
is itself a finding: 293 distinct papers in two months means the area is hot, which raises
your scoop risk *and* raises the value of being right.

Read the per-query hit counts. A query returning zero means your vocabulary is wrong, not
that the area is empty. A query returning 200 means it's too broad to be informative.
Rewrite both kinds and re-run — iterating on the query list is the actual work here.

## 4. Non-arXiv sources

For systems and serving work, arXiv alone will mislead you. A large share of this ground
is covered in places that never become papers, and a reviewer who runs the system will
know about them:

- **Issue trackers and RFCs** of the engines involved. Search closed issues too — a closed issue with a benchmark in it has measured your gap.
- **Release notes and changelogs.** "Added X" often means someone measured X internally.
- **Vendor engineering blogs.** Frequently contain the exact table you planned to produce.
- **Conference workshop programs** from the last two cycles — workshop papers are often not on arXiv at all, which is the single biggest blind spot of an arXiv-only search.
- **OpenReview** for submitted-but-unpublished work, which is where your closest competitor lives.

For ML-side work, an accepted-papers index with trend analysis is useful for the
complementary question — not "has this been done" but "is this area rising, saturated, or
falling." Saturated areas are where crossings have already been taken.

## 5. Reading the closest 3-5

Rank candidates by how much they threaten your *narrowed* claim, then read the top 3-5 in
full. For each, write down:

- What they measured, in your axis vocabulary (so it's comparable)
- What they held fixed that you intend to vary — this is usually where your gap actually lives
- Their baseline, and whether it was honestly tuned
- The sentence in their limitations section that describes your paper (it is often there verbatim, and it is a gift: it means a referee already agreed the question is open)

If one of them *is* your paper, say so immediately and move on. Finding your own idea
already published on day two is the method working, not the method failing.

## 6. Labeling scoop risk

Label **two** claims separately. This is the single most useful discipline in the whole
protocol, because it tells you what to cut rather than just whether to be scared.

| Label | Meaning | What to do |
|---|---|---|
| **high** | A paper in the window measures essentially this | Narrow or drop. Don't start. |
| **medium** | Close work exists; your specific cell is untouched | Proceed, and position against it explicitly in §2 of the brief. |
| **low** | No close work; vocabulary itself is sparse | Proceed. Double-check your vocabulary is right before trusting this. |

A typical honest outcome: *"risk is **high** for the brief as written and **medium** for the
narrowed claim."* That is a useful finding — it tells you exactly which part of the idea to
delete. A result where broad and narrow are both low usually means your search was bad.

Also pick a prior-work posture for the brief:

- **"Close work exists; question narrowed to the open part"** — the honest default for most ideas. Most briefs should say this.
- **"Open problem"** — rare, and a strong claim. Only use it if you genuinely found nothing adjacent, and expect to defend it.

Claiming "open problem" when close work exists is the fastest way to lose a reviewer's
trust, because they will know the paper you didn't cite.

## 7. Corrections section

Give the review a section for errors you found in your own source material — a trigger post
that said "20x" where the cited paper says 20%, a brief that misattributed a result, a
blog post citing a withdrawn preprint.

Two reasons this earns its space: it is directly useful to anyone reading after you, and it
is evidence you read the sources rather than their abstracts. If you found no corrections
across 50+ papers, that is mildly suspicious — look again at the numbers you accepted.

## 8. What to write down

`docs/literature-review.md`:

```markdown
# Literature review: <narrowed claim>
Search dates: <when you ran it> · Window: <start> to <end>

## 1. Method
<N> queries, <M> distinct papers, <K> IDs resolved through the API of <L> looked up.
Non-arXiv sources searched: <list>. Papers read in full: <list>.

## 2. What is known
<The real state of the art, in your axis vocabulary.>

## 3. The closest work
### <paper> (<arXiv ID>, <date>)
Measured: … | Held fixed: … | Baseline: … | Their stated limitation: "…"

## 4. Scoop risk, <window>
Broad claim: <high|medium|low> — because …
Narrowed claim: <high|medium|low> — because …

## 5. Corrections to the source material
<Errors found in triggers, briefs, or cited work.>

## 6. The gap that survives
<One sentence, with a number.>
```
