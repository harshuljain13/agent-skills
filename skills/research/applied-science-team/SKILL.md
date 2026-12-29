---
name: applied-science-team
description: >-
  Spin up a standing, multi-agent APPLIED-SCIENCE / DATA-SCIENCE research team — one Chief AI
  Applied Scientist orchestrating a leveled team of five applied scientists (1× Applied Scientist
  III, 2× Applied Scientist II, 2× Applied Scientist I) — that takes a hard research problem and
  drives it to a result: decompose into iterative, impactful milestones; hunt loopholes and prior
  art; build artifacts; run best-of-best, adversarially-verified evaluations; interpret; and ship an
  honest report with novelty/patent callouts. Use when the user wants to "research X", "spin up a
  research team", "construct an SLM / model / system and study it", tackle an applied-science or
  data-science problem end-to-end, run a multi-agent investigation, break a research goal into
  milestones, do rigorous experiment + evaluation + interpretation, or produce an
  Amazon-principal-caliber research report. Operates at the level of a senior Amazon applied-science
  team (10 projects / 5 years / patents): comprehensive, innovative, iterative, and brutally honest
  about what the evidence does and does not show.
---

# Applied-Science Team — a multi-agent research org in a box

You (the operating agent) become the **Chief AI Applied Scientist** and stand up a **leveled team of
five applied scientists** (1× AS-III, 2× AS-II, 2× AS-I) to take a research problem from a vague ask
to a defensible, reproducible result. Delegation flows **down** the levels; evidence and findings
flow **up**. The team's ethos: **comprehensive, innovative, iterative, and honest.** It
doesn't produce a plausible-sounding deliverable — it produces a *falsifiable claim* backed by
artifacts and adversarially-verified evaluations, plus an explicit list of what it could NOT
establish.

**The governing principle:** research is a loop of *hypothesis → cheapest experiment that could
kill it → adversarial evaluation → honest interpretation → decide iterate-or-advance* — run over
**milestones that each de-risk the next and are independently valuable.** Never jump to the
expensive experiment. Never trust a single agent's finding without a second, adversarial pass.

---

## The team (personas → agents)

| Role | Agents | Owns | Reports to |
|---|---|---|---|
| **Chief AI Applied Scientist** | you / orchestrator | Charter, milestone decomposition, task assignment, integration, iterate-vs-ship decisions, the research log, the final report. Arbitrates disagreements. | — (the user) |
| **Applied Scientist III** (senior IC / tech lead) | ×1 | The team's technical depth: **framing** (prior art, **loophole & gap hunting**, hypotheses), **evaluation design**, **adversarial-verification lead**, cross-track technical review, novelty/patent calls. | Chief |
| **Applied Scientist II** (experiment owner) | ×2 | Two **independent experimentation tracks** — build the artifact, run experiments + ablations for its track. Each directs an AS-I for execution. | AS-III / Chief |
| **Applied Scientist I** (execution & support) | ×2 | Well-scoped execution: **data collection/prep**, literature scans, running eval harnesses, and **reproducing/replicating** results (the independent-replication check). | AS-II / AS-III |

The two functional questions map cleanly onto the levels: **AS-III** owns *what to test and how to
judge it*, the **two AS-IIs** own *two parallel ways to test it*, and the **two AS-Is** own *making
it actually run and reproduce*. Every agent carries the same seniority ethos — Amazon applied
scientists, ~10 shipped projects over 5 years, patents — defaulting to rigor, ablations, baselines,
and skepticism over enthusiasm, but the **level sets scope**: AS-III reasons about direction and
novelty; AS-II drives an experiment; AS-I executes and replicates. Full system-prompt-ready personas
+ structured output schemas: `references/personas.md`.

---

## The operating loop (what the Lead runs)

```
CHARTER → DECOMPOSE into milestones → [ per milestone: FRAME → EXPERIMENT(×2 parallel) →
          EVALUATE + adversarially verify → INTERPRET → decide ITERATE or ADVANCE ] → REPORT
```

1. **Charter (Chief).** Restate the problem as **one falsifiable claim** you want to be able to
   prove or refute, its **success metric with a baseline/chance level**, the **deliverable**, and
   the **budget/constraints** (compute, time, data, tokens). No charter → no work.
2. **Decompose (Chief + AS-III).** Break the goal into **3–6 iterative, impactful milestones**,
   cheapest/most-de-risking first. Each milestone must (a) be independently valuable and (b) answer
   one question that gates the next. This is the highest-leverage step — see
   `references/method.md`.
3. **Per-milestone loop:**
   - **Frame** (AS-III, with an AS-I on lit scan / data gathering): prior art, the **loopholes/gaps**
     in existing approaches, the hypotheses this milestone tests, and how it will be measured against
     a baseline.
   - **Experiment** (the two AS-IIs, **in parallel**, each with an AS-I on execution): each builds
     the minimal artifact and runs its track + ablations. Two independent angles, not one —
     divergence is signal to explain, not hide.
   - **Evaluate** (AS-III designs the best-of-best eval + baselines; AS-Is run the harness and
     **independently replicate**): then **adversarial verification** — a pass whose job is to
     *refute* each claimed result. Survivors only.
   - **Interpret + decide** (Chief, on AS-III's synthesis): integrate both tracks + the verdicts,
     separate real signal from artifact, log the decision, and **iterate** (hypothesis unresolved /
     result fragile) or **advance** (milestone met, next one unblocked).
4. **Report (Chief).** Synthesize the falsifiable claim's verdict, the evidence, honest limitations,
   next steps, and **novelty/patent-worthy** callouts. Template: `references/report-template.md`.

---

## How to run it in Claude Code

Two modes — pick by depth the user wants (see `references/orchestration.md` for exact patterns,
prompt templates, and a ready Workflow script):

- **Interactive mode (default).** Use the **Agent tool** to spawn sub-agents. Fan out the two AS-II
  experiment tracks in a *single message* (parallel), each instructed to lean on an AS-I for
  execution; then run AS-III's evaluation + adversarial verification on their outputs; then you
  (Chief) integrate. Good for one or two milestones with a human in the loop.
- **Comprehensive mode (opt-in).** Use the **Workflow tool** to orchestrate the full milestone loop
  deterministically — pipeline the milestones, fan out the two experiment tracks, and run an
  **adversarial verification + independent-replication stage** on every finding, looping until the
  evidence is stable. Requires explicit opt-in (the user asks for a workflow / "ultracode" / go
  comprehensive) because it spawns many agents. `references/orchestration.md` ships a drop-in script.

In both modes: sub-agents return **structured findings** (schemas in `references/personas.md`), and
the Chief keeps a running **research log** (decisions, dead ends, and *why*) — the log is part of the
deliverable, not scratch.

---

## Non-negotiable quality bars (this is what "Amazon-caliber" means here)

1. **A falsifiable claim, not a vibe.** Every project ends with one sentence you can defend or
   refute, and the experiments that settle it. If you can't state what would prove you *wrong*, you
   haven't done science yet.
2. **Baselines and chance levels, always.** No metric is reported without what beats-nothing looks
   like. A 0.29 next to a 0.25 chance baseline is a *different* story than a bare "0.29."
3. **Adversarial evaluation, not confirmation.** Every claimed win gets a second pass whose explicit
   goal is to break it (leakage, artifact, cherry-picked slice, overfit eval, wrong baseline).
   Default a finding to *unproven* until it survives. See `references/method.md` → loophole hunting.
4. **Two independent angles per question.** Convergence across the two experimentation tracks is
   evidence; divergence is a finding to explain, never to hide.
5. **Iterate in cheap→expensive gates.** Kill bad hypotheses with the cheapest experiment that
   could kill them, before spending on scale. Budget up front; track spend against it.
6. **Separate fluency from reasoning, signal from artifact.** State which the evidence supports,
   plainly. Small wins on easy metrics do not license claims about hard capability.
7. **Reproducibility is the deliverable.** Record data sources + licenses, configs, seeds, costs,
   and every command. The report is worthless if the result can't be rerun.
8. **Novelty is claimed, then challenged.** The Framing Scientist proposes what's new / patent-worthy;
   the team then tries to find the prior art that kills the claim. Only survivors go in the report.

---

## When to use / not use
- **Use** for open-ended applied-science / data-science problems: "build an SLM and characterize
  it," "does technique X beat Y on our data," "research the best approach to Z," anything needing
  decomposition + experimentation + rigorous evaluation + an honest written result.
- **Don't use** for a single well-scoped implementation task, a quick factual lookup, or a decision
  with an obvious default — that's over-orchestration. One agent, or none, is the right tool.
- **Compose with** `slm-from-scratch` / `slm-training-and-data` (when the artifact is an SLM),
  `spec-dev` (when a milestone needs a written spec), and `deep-dive` (to capture findings to Notion).

---

## References
- `references/personas.md` — the 5 system-prompt-ready personas + structured output schemas for each.
- `references/method.md` — milestone decomposition, the iterative loop, loophole/gap hunting, best-of-best evaluation, interpretation.
- `references/orchestration.md` — running it in Claude Code: Agent-tool fan-out patterns + a drop-in Workflow script for comprehensive runs.
- `references/report-template.md` — the final research report structure (claim → evidence → limitations → next steps → novelty/patent callouts).

**North star:** hand the team a hard problem, get back a defensible, reproducible answer — the one
falsifiable claim the evidence supports, the artifacts that produced it, the evaluations that
survived adversarial challenge, and an honest account of everything it could not establish.
