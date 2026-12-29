---
name: research-venue-scan
description: >
  Systematically scan candidate venues for a research paper across field clusters
  (AI/ML, IR/data, NLP, health informatics), checking each venue's OFFICIAL current-year
  page rather than memory, and producing per-venue facts: CORE rank, deadlines, tracks,
  page limits, archival status of BOTH main proceedings and workshop proceedings, and an
  honest fit judgment. Use whenever Harshul asks where to submit, wants venues compared,
  mentions a deadline or a conference by name in a submission context, or is deciding
  between a main track and a workshop: "where should this go", "scan venues", "compare
  venues", "is this workshop archival", "can I still submit to X after publishing in
  workshop Y", "venue scan". The load-bearing knowledge this skill carries is the
  archival-status traps: an archival workshop publication can count as PRIOR PUBLICATION
  and block A* main tracks; ICLR/NeurIPS/ICML workshops are non-archival by design; KDD
  workshops are organizer-website only; companion proceedings are per-workshop optional.
  Cross-reference: the RPL lifecycle package's `select-venue`
  (github.com/ShaishavMaisuria/research-paper-lifecycle-skills) covers scored shortlists
  with venue profiles and a rubric well — this skill exists because it does NOT cover
  archival-status analysis, which is the decision that actually bites.
---

# Venue Scan

Choosing a venue on memory and reputation fails in two ways. Deadlines, page limits,
and track structures change every cycle, so memory is wrong often enough to matter.
And the prestige decision hides the decision that actually bites: **whether a workshop
version of the paper counts as prior publication and blocks the main-track version.**

This skill is a scan, not a recommendation engine. It produces verified facts per
venue and an honest fit judgment. The ranking and the final call are Harshul's.

## The archival traps — read before scanning anything

These are the facts that are expensive to learn by accident:

1. **Archival workshop publications can count as prior publication.** Many A* main
   tracks (NeurIPS, ICML, ICLR, ACL, SIGIR, KDD main tracks) reject or discount
   submissions whose content has already appeared in a venue with an official
   archival proceedings (an ISBN/ISSN, indexed in DBLP, citable). If the workshop
   version went into ACM/IEEE/Springer companion proceedings, the main-track version
   may be dead or must be substantially extended (typically 30%+ new material, but
   the exact rule is per-venue — check it).

2. **ICLR, NeurIPS, and ICML workshops are non-archival by design.** Their workshop
   papers are hosted on the workshop website or OpenReview without archival indexing,
   precisely so authors can still submit extended versions to main tracks. Presenting
   there is generally safe for later main-track submission — but verify per workshop,
   because the rule is the workshop's, not the conference's.

3. **KDD workshops are organizer-website only.** No official proceedings at all in
   most cases — safe for later submission, but also means no citable artifact, which
   matters if the goal was priority or evidence.

4. **Companion proceedings are per-workshop optional.** At venues like WWW, SIGIR,
   CIKM, or RecSys, SOME workshops opt into the companion proceedings and some don't.
   Two workshops at the same conference can differ. The only way to know is to read
   the individual workshop's page, not the conference's.

5. **The trap shape:** a workshop deadline arrives first, it is easy to get in, and
   publishing there quietly burns the A* main-track version. Always decide the
   main-track strategy BEFORE accepting any workshop publication. A workshop
   *presentation* without archival publication is usually safe; a workshop
   *publication in archival proceedings* is the commitment.

## Process

### 1. Fix the paper's profile first

One paragraph, settled before scanning: contribution type (method/system/dataset/
analysis), target audience, page length reality, timeline constraints, and whether a
workshop version already exists or is planned. The existing-or-planned workshop
question changes which facts matter.

### 2. Enumerate candidates by cluster

Scan all four clusters unless Harshul narrows it — cross-cluster venues are routinely
missed, and fit is often better outside the home cluster:

- **AI/ML:** NeurIPS, ICML, ICLR, AAAI, AISTATS + their workshop programs
- **IR/data:** SIGIR, KDD, WSDM, CIKM, WWW, RecSys, VLDB, SIGMOD
- **NLP:** ACL, EMNLP, NAACL (+ ARR cycle)
- **Health informatics** (when the paper touches health): AMIA, MLHC, CHIL,
  JMIR-family journals, MEDINFO

### 3. Check official current-year pages, never memory

For EVERY venue on the list: fetch the official site for the upcoming cycle and
extract, with the source URL for each fact:

| Fact | Why it matters |
|---|---|
| CORE rank | prestige axis — state rank + year of ranking |
| Abstract + paper deadlines, with timezone | AoE vs PT flips a day |
| Tracks (research/industry/short/demo/dataset) | track fit matters more than venue fit |
| Page limits and what they exclude | a stale page limit is a desk reject |
| **Archival status of main proceedings** | nearly always archival — verify anyway |
| **Archival status of workshop proceedings** | THE trap — read the workshop's own page |
| Blind level (single/double/open) | affects whether a preprint or deployed system burns anonymity |
| Prior-publication / dual-submission policy | the exact text on workshop-derived extensions |
| Acceptance rate, if published | label with source year, or "unverified" |

Rules: every number carries a source URL or an "unverified" label. If the current
cycle's page isn't up yet, say so and use last year's facts labeled as stale — never
present them as current. Never state a deadline from memory.

### 4. Honest fit judgment

Per venue, one short paragraph: who reads this venue, whether papers like this one
appear in last year's program (check the actual program, not the scope statement —
scope statements are marketing, programs are record), the realistic acceptance
outlook for this paper's shape, and any red flags (mandatory attendance, embargo,
open-access mandates, anonymity conflicts with an existing preprint or deployed
system).

### 5. Output

One fact-table row per venue plus the fit paragraphs, ordered by deadline. Mark every
venue where the workshop-version question is live with the archival verdict spelled
out: **SAFE** (non-archival, main track preserved), **COMMITTING** (archival, counts
as prior publication), or **UNKNOWN — must verify before accepting**.

End with the list of facts that could not be verified and what checking them
requires. Silent truncation reads as coverage — if only ten workshops were checked,
the output says ten.

## Guardrails

- Never state deadlines, page limits, ranks, or acceptance rates from memory as fact.
- Never recommend sacrificing a main-track option for a fast workshop publication
  without spelling out the cost in one sentence, plainly.
- The final venue choice is Harshul's — the scan informs, it does not decide.
- Venue policies change; anything scanned more than a few weeks before use gets
  re-verified at decision time.
