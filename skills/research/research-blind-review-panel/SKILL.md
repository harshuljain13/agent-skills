---
name: research-blind-review-panel
description: >
  Evaluate a paper with a panel of N INDEPENDENT blind reviewers running in parallel
  child sessions, then synthesize with an area-chair meta-review. Use whenever Harshul
  wants a paper reviewed before submission or revision: "review my paper", "run a review
  panel", "what will reviewers say", "blind review", "independent reviewers", "get the
  paper reviewed", "pre-submission review", "audit the paper before I send it". Each
  reviewer gets ONLY the anonymous PDF — no repo, no author names, no project context —
  a distinct venue-relevant persona, instructions to read the full PDF including
  appendices, and a structured output schema (strengths/weaknesses citing exact sections,
  tables and numbers; overall 1-5; soundness/significance/novelty subscores; confidence;
  acceptance-probability estimate). Distinct from running one agent that writes N reviews
  in sequence: parallel child sessions give real independence — no shared context means
  convergent complaints are genuine signal. Cross-reference: the RPL lifecycle package's
  `simulate-reviewers` (github.com/ShaishavMaisuria/research-paper-lifecycle-skills)
  covers venue-calibrated persona simulation in ONE session well — use this skill when
  reviewer independence matters, which is whenever the panel's verdict will gate a
  submission decision.
---

# Blind Review Panel

A paper review is only useful if the reviewers are actually blind and actually
independent. One agent writing five reviews in a row fails both: reviewer 4 has read
reviewers 1-3 and converges for free, and the agent knows who wrote the paper, what the
results "should" be, and which claims it wrote itself. This skill runs N reviewers in N
parallel child sessions, each seeing nothing but the anonymous PDF.

The convergent complaint — two reviewers who never saw each other landing on the same
weakness — is the single most valuable output. It cannot happen in a single-context
simulation, so single-context simulations systematically miss it.

## When to use

- Before submitting or re-submitting any paper.
- Before sending a paper revision to collaborators — the standing rule is audit every
  claim, and this panel IS the audit.
- When Harshul asks "is this ready?" about a manuscript.

## Inputs

- The compiled **anonymized PDF** (no author block, no acknowledgements, no repo links
  with usernames, no "our deployed system X" that names the product). If the PDF is not
  anonymous, anonymize first — a blind panel that can de-anonymize itself is not blind.
- The **target venue** or venue family — it fixes the personas and the score anchors.
- Panel size **N**. Default 3, use 4-5 for a high-stakes submission.

## Process

### 1. Build the reviewer packet

One packet per reviewer, identical except for the persona. Each packet is:

- The anonymous PDF, attached or at a path the child session can read. **Nothing else
  from the repo** — no code, no README, no experiment logs, no prior correspondence.
- A persona, drawn from the venue's actual reviewer pool shape. Examples for an ML
  venue: the empirical skeptic (attacks experimental design), the adjacent-field expert
  (attacks novelty claims and missing related work), the systems practitioner (attacks
  cost/deployment realism), the junior careful reader (attacks clarity and internal
  consistency). Personas must be archetypes, never named real researchers.
- The instructions below.

### 2. Reviewer instructions — audit-assumed

Write the instructions as if they will be audited against what the reviewer actually
did, because they should be. Every instruction must be checkable in the output:

```
You are reviewing an anonymous paper for <venue>. Rules:

1. Read the ENTIRE PDF, including appendices, supplementary sections, and figure
   captions. Do not stop at the main text. State in your output which appendix
   sections exist and one fact you took from them — this is how we know you read them.
2. Do NOT attempt to identify the authors. Do not search for the paper title, the
   project, the dataset, or any distinctive term on the web or arXiv. Do not look
   at any repository. You have the PDF and nothing else.
3. Every strength and every weakness must cite an exact location: section number,
   table number, figure number, or a quoted phrase of at most one sentence. A
   weakness with no location is not a review, it is a vibe.
4. If you suspect missing prior work, say so conditionally ("if X exists, the
   novelty claim narrows") — do NOT invent a citation. A fabricated reference in
   a review is worse than no review.
5. Output in the exact schema below. Nothing outside it.
```

### 3. Structured output schema

Fixed schema, same for every reviewer, so the meta-review can compare across the panel:

```
REVIEWER: <persona name>
READ CONFIRMATION: appendix sections present; one fact taken from an appendix

SUMMARY: 3-4 sentences, the paper in the reviewer's own words
   (a wrong summary here is itself a finding — it means the paper misleads)

STRENGTHS: 2-4 items, each with exact section/table/figure citation
WEAKNESSES: as many as found, each with exact citation, ranked by severity

SCORES (integers):
  overall: 1-5        (1 clear reject ... 5 clear accept)
  soundness: 1-5
  significance: 1-5
  novelty: 1-5
  confidence: 1-5     (1 guessed, 5 certain — low-confidence reviews get
                       less weight in aggregation, like real review systems)

ACCEPTANCE PROBABILITY: 0-100%, the reviewer's estimate for THIS paper at
  THIS venue in THIS cycle, with one sentence of reasoning

SINGLE MOST IMPORTANT FIX: one item only
```

The acceptance-probability estimate is **judgment, not measurement** — it is the
reviewer's calibrated guess, useful for ranking venues and revisions against each
other, meaningless as an absolute number. Say this every time you report it.

### 4. Fan out in parallel child sessions

Launch all N child sessions in one batch so they run concurrently. Each child gets its
persona packet and nothing else — no mention of the other reviewers, no hints about
what the project team thinks the weaknesses are, no access to the repo.

Independence rules that matter:

- **Identical paper, different personas.** Same PDF for everyone; the persona is the
  only difference. If you give reviewers different material you are measuring the
  material, not the paper.
- **No leakage in the prompt.** "We are worried the evaluation is thin" in the brief
  manufactures a convergent complaint. If the team has worries, keep them OUT of the
  packets and check afterwards whether the panel found them independently — that is
  the test.
- **Workflow determinism.** Same schema, same instructions, same paper across the
  panel — variance should come from personas and reading, not from prompt accidents.
  Re-runs of the same panel on the same PDF should land in the same score band; if
  they don't, treat individual reviews as noise and weight only the convergent
  findings.

### 5. Verify before synthesizing

Reviewers hallucinate. Before the meta-review:

- **Check every citation the reviewers made against the actual PDF.** A reviewer
  citing "Table 4" when the paper has three tables, or quoting a sentence that does
  not appear, has hallucinated — flag the whole review as unreliable and discount it.
  Grep the PDF text for every quoted phrase mechanically; don't eyeball it.
- **Check the read confirmations.** A reviewer whose appendix fact is wrong or vague
  did not read the appendix; discount accordingly.

This verification step is not optional. LLM reviewers fabricate plausible-looking
section references reliably, not occasionally, and the whole point of the panel is
trustworthy signal.

### 6. Area-chair meta-review

One synthesis pass (inline, or one more child session given ALL the verified reviews),
playing the area chair:

- **Convergent findings first.** Weaknesses found independently by 2+ reviewers are
  the fix list, in order of convergence count then severity.
- **Disagreements second.** Where reviewers split, report the split and which persona
  held which position — a split often means the paper reads differently to different
  communities, which is itself diagnostic.
- **Champion check.** Does any reviewer argue FOR acceptance with high confidence?
  Borderline papers without a champion resolve downward at real venues.
- **Score aggregation.** Report the spread, not just the mean — a mean of 3 from
  (5,1) is a different paper than a mean of 3 from (3,3).
- **The fix list**, each item tagged: `fix-now` (before submission),
  `rebuttal-defensible` (survivable in rebuttal), `structural` (wrong venue or wrong
  framing — escalate to the venue-selection decision).
- Close with one line: accept-probability range across the panel, restated as judgment
  not measurement.

## Cautions

- **Odds are judgment, not measurement.** The acceptance probabilities are calibrated
  opinion. Use them to compare options, never quote them as facts.
- **Reviewer-hallucinated citations must be verified** — mechanically, every time,
  before synthesis. An unverified panel is worse than no panel because it launders
  fabrication through apparent rigor.
- **The panel cannot check truth against the world.** Reviewers only have the PDF.
  They can catch internal inconsistency, missing baselines-as-described, and unclear
  writing. They cannot verify that the experiments actually ran or the data is real —
  that is a separate audit.
- **Simulated reviewers are kinder than real ones on average.** Treat the panel's
  verdict as an upper bound on the real reception.

## Reference files

| File | Read it when |
|---|---|
| `references/reviewer-prompts.md` | Launching the panel — copy-ready packet template and persona library |
