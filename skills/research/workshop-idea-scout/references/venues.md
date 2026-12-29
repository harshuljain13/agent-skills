# Venues and the altitude question

Pick the venue before you run anything. The venue sets the evaluation bar, and an
evaluation built for the wrong bar is money spent twice.

> **Always verify deadlines, scope and whether a venue is running this cycle with a live
> search.** Workshop lineups change every year, some disappear, and this file ages. Treat
> what follows as a map of venue *families* and idea *shapes*, never as a calendar.

## Contents

1. Why workshops are the right default
2. Matching idea shape to venue family
3. The main-track escalation test
4. What a main-track version adds
5. Non-archival and the two-step play
6. Questions to answer before submitting

---

## 1. Why workshops are the right default

A crossing — "nobody measured X across Y at Z" — is a measurement contribution. Workshops
exist precisely for measurement contributions: they are fast, they reward novelty of
question over scale of system, and reviewers there are the practitioners who care about
your axis.

Trying to force a crossing into a main track usually produces a paper that gets rejected
for "incremental contribution" — not because the measurement was wrong, but because a
measurement alone doesn't force a design change, and main tracks select on design changes.

The source method commits to this explicitly: *"Every topic aims for a workshop paper. Many
workshops are non-archival, so the same work can later grow into a longer paper."* That is
the right default and you should adopt it. Choose a main track deliberately, after the
escalation test, not aspirationally.

Worth knowing: an earlier version of that same program *did* list main tracks as primary
targets, and the later cohort dropped them. Read that as evidence from someone who tried —
the workshop-first path produces finished work, and the main-track-first path produces
unfinished work.

## 2. Matching idea shape to venue family

| Idea shape | Venue family | What they want to see |
|---|---|---|
| Cost / efficiency crossing on a serving stack | ML-systems workshops (efficiency, serving, systems-for-ML tracks at major ML conferences) | A grid, honest baselines, dollar or latency units |
| Energy, carbon, or sustainability of inference | Sustainability / efficient-computing workshops | Measured joules, not estimated |
| Storage, caching, filesystem behaviour under ML workloads | Storage and OS workshops (e.g. CHEOPS-style) | Real device numbers, two tiers |
| Architecture, accelerator, memory-system measurement | Architecture / ML-architecture workshops (e.g. MLArchSys-style) | Hardware counters, a mechanism |
| Distributed training over cheap interconnect | Distributed-systems-for-ML workshops (e.g. EuroMLSys-style) | Communication volume, PCIe vs NVLink |
| Multilingual or low-resource language evaluation | NLP workshops at ACL/NAACL/EMNLP | Per-language breakdown, native-speaker check |
| Agent behaviour, tool use, self-improvement loops | Agents workshops at major ML conferences | A real trace, a false-win analysis |
| HPC / science-application inference | HPC-for-AI workshops (e.g. HPAI4S-style) | A scientific workload, not a benchmark |
| **Correctness / integrity bug in a fast path** | **Main-track systems: OSDI, SOSP, ATC, FAST** | A real bug reproduced, a cheap check, measured overhead |
| **Evaluation-methodology correction** | **Main-track systems/measurement: NSDI, SIGMETRICS, IMC** | Proof the standard method reorders real conclusions |
| **Mechanism + policy + general result** | **MLSys, NSDI, OSDI, ASPLOS, ISCA** | Two platforms, a bound or scaling law, a built system |

Two things to read off that table:

- The bottom three rows are the shapes that reach main tracks, and none of them are crossings. If you want a main track, hunt those shapes deliberately (see `gap-finding.md` §6).
- ML-venue trend tooling (what's rising, falling, saturated) typically covers ML conferences only. Systems venues — OSDI, NSDI, MLSys, ISCA, FAST — are usually *not* in those indexes, so if your target is a systems venue you have to read the last two proceedings yourself. Budget half a day for it; there is no shortcut and it is how you learn what that community considers a contribution.

## 3. The main-track escalation test

Apply this honestly, with the bias set toward "no." A confident workshop paper is worth
more than a rejected main-track submission, and far more than an unfinished one.

**Test 1 — Mechanism.** Does the measurement reveal *why*, in a way that forces a
different design? A number says "this is slow." A mechanism says "this is slow because the
scheduler's wait time depends on its own admission decision, therefore no static policy can
be optimal." The second one implies a system; the first one implies a table.

**Test 2 — Generality across platforms.** Does it hold on two engines, or two hardware
types or generations? If it only reproduces on one implementation, a reviewer will — fairly
— call it that implementation's bug. Note this *doubles your compute budget*, which is
often the real reason an idea stays at workshop altitude. That's a legitimate reason.

**Test 3 — A general result.** Can you state a bound, an invariant, or a law that predicts
a setting you *didn't* measure, and then verify the prediction in that third setting? This
is the test that most ideas fail, and it is the one main tracks weight most heavily, because
it is the difference between a dataset and a finding.

**Scoring:** all three yes → main track is reachable. Any no → workshop, and write the
brief for a workshop. Two of three is not "almost" — it is a workshop paper with an
interesting discussion section.

## 4. What a main-track version adds

If you pass all three, the paper needs three things the workshop version doesn't:

1. **A system or policy**, not just a measurement — the thing the mechanism implies, built and evaluated.
2. **The general result**, stated and then validated out-of-sample on the third setting.
3. **A threat-to-validity section** that a hostile reviewer would have written for you: which platform, which workload, which assumption, and what would break the result.

The measurement becomes the motivation section. That reframing is the whole upgrade — and
it's why doing the workshop version first is not wasted work.

## 5. Non-archival and the two-step play

Many workshops are non-archival, which makes this sequence legitimate and efficient:

1. Workshop paper: the crossing, the measurement, the honest negative results. Fast feedback from exactly the right audience.
2. Use the reviews to find the mechanism you missed, and the questions reviewers asked twice.
3. Main-track paper: measurement as motivation, plus system, plus general result.

Check the specific workshop's archival policy and any dual-submission rules before relying
on this — policies vary and get enforced. When unsure, email the organisers; they answer.

## 6. Questions to answer before submitting

- Is this venue running this cycle, and what is the actual deadline? *(verify live — never from memory)*
- Archival or non-archival? Does that affect a later main-track submission?
- Page limit, and does the grid fit in it? A crossing paper lives or dies on its tables.
- Who reviews here — ML researchers or systems practitioners? It changes which baseline you must include and which units you report.
- What did the last two editions accept? If nothing resembles your shape, you have the wrong venue even if the topic matches.
- Does the call name your axis explicitly? Calls that name "cost", "efficiency", or "energy" are telling you what they'll accept.
