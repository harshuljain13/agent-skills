---
name: research-fanout
description: >
  Run the whole idea-to-paper pipeline at scale by fanning out parallel agents: generate
  many candidate research ideas, scoop-search and adversarially refute each one in
  parallel, then scaffold paper repos for the survivors. Use this skill whenever Harshul
  wants MORE THAN ONE idea worked at once, or wants the full pipeline end to end:
  "find me 5 research ideas", "scout a batch of topics", "run the whole pipeline",
  "fan out the scouting", "idea to paper", "generate and vet a bunch of paper ideas",
  "which of these 10 ideas survive", "build a topic desk", "vet these ideas in parallel",
  "scout and scaffold", "give me a ranked shortlist of papers I could write", or any
  request that pairs idea generation WITH prior-art vetting or repo setup. Also use when
  he hands over a list of candidate topics (his own or someone else's) and wants them all
  triaged for novelty, ownership and venue at once. Orchestrates `workshop-idea-scout`
  (steps 1-5) and `research-paper-kit` (repo + manuscript), with `applied-science-team`
  for execution. For a SINGLE idea, use `workshop-idea-scout` directly instead — the
  fan-out only pays for itself at batch scale.
---

# Research Fan-out

Scouting one idea is a two-day serial job. Scouting twelve is the same two days if you run
them in parallel — and twelve is where the method actually pays, because **the yield rate
is low by design.** Most candidates die in the scoop search. That is the method working:
each death costs an agent-hour instead of a GPU month.

This skill is the orchestration layer over two existing skills. It owns none of the method
itself:

- **`workshop-idea-scout`** — the method: triggers → crossings → scoop search → brief → hashed decision rule. Read its `references/` as needed; don't re-derive it here.
- **`research-paper-kit`** — the repo and manuscript skeleton for ideas that survive.
- **`applied-science-team`** — runs the study once a repo exists.

## The funnel, and what the shape should look like

| Stage | Agents | In → out | Who decides |
|---|---|---|---|
| 0 Inventory | 0 (inline, with Harshul) | domain → ~20-40 dated triggers | Harshul |
| 1 Generate | 4-6 in parallel | triggers → ~20 crossings | agents propose |
| 2 Triage | 0 (inline, mechanical) | 20 → ~10 | rules, not taste |
| 3 Vet | 2 per candidate, pipelined | 10 → 3-5 survivors | adversarial agents |
| 4 Brief | 1 per survivor | survivors → 3-page briefs | agents draft |
| 5 **Gate** | 0 | briefs → 1-2 chosen | **Harshul, always** |
| 6 Pre-register | 0 (inline, with Harshul) | chosen → hashed rule | Harshul |
| 7 Scaffold | 1 per chosen | rule → repo + manuscript | `research-paper-kit` |

If stage 3 kills fewer than half the candidates, the vetting agents are being too generous
— push back and re-run with a harsher refuter prompt. A funnel that doesn't narrow isn't
vetting, it's laundering.

## How to fan out

Use the **Agent** tool, several in one message so they run concurrently. Two rules that
matter more than the parallelism:

**Pipeline, don't barrier.** Candidate A should be getting its brief written while
candidate B is still being refuted. Only stage 2 genuinely needs every stage-1 result at
once (you can't dedup across candidates you haven't seen). Everywhere else, let each
candidate run its own chain to completion.

**Give each agent a different lens, not the same prompt.** Four agents with the same
generation prompt return four versions of the same obvious idea. Four agents each assigned
a *different axis family* return genuinely different candidates. Same for vetting: a
"has this been published" agent and a "would a practitioner care" agent catch different
failures, and redundancy catches neither.

If Harshul has explicitly asked for workflow orchestration (or said "ultracode"), the
`Workflow` tool is a better fit for stages 1-4 than hand-rolled Agent calls — it pipelines
and survives interruption. Without that explicit ask, use Agent calls.

Exact prompts for every agent role are in `references/agent-prompts.md`. Use them close to
verbatim; they carry the anti-fabrication constraints that make the output trustworthy.

---

## Stage 0 — Inventory (inline, don't delegate)

Agents cannot tell you what Harshul can access, afford, or cares about, and a candidate he
can't run is worse than no candidate. Settle inline, in a few lines:

- **Domain and stack** — what's he actually working on, which engines/frameworks
- **Access** — which GPUs, which traces, what he can rent; what's off limits
- **Budget** — total, and the Exp01 ceiling (default $15)
- **Altitude** — workshop-sized is the default and fine; main-track only if he says so
- **Known ideas** — anything he already has, so stage 1 doesn't re-invent it
- **Owned territory** — whose topic lists to stay off (see stage 2's ownership rule)

Then build the trigger inventory. If a trigger log already exists
(`workshop-idea-scout/assets/triggers.md` format), read it. If not, fan out 2-3 agents to
sweep sources — vendor blogs, release notes, issue trackers, pricing changes — each with a
different source family. Require verbatim quotes with dates; a paraphrased trigger has lost
exactly the information that made it a trigger.

## Stage 1 — Generate candidates (fan out 4-6)

One agent per **axis family**, so the candidate sets don't collapse into each other:

1. **Cost** — dollars instead of FLOPs, cost-per-correct, equal-cost baselines
2. **Latency and scale** — tail latency, long context, batch behaviour
3. **Hardware and energy** — cheap/PCIe GPUs, joules, two hardware generations
4. **Correctness and integrity** — silent wrongness in fast paths *(highest-value family — see below)*
5. **Methodology** — biased evaluations that reorder real conclusions
6. **Setting sweeps** — model size, language, precision format

Families 4 and 5 are the ones that reach main tracks, and they're the ones a generic
"find research ideas" prompt never produces, because they require reading bug reports
rather than abstracts. Always include them even in a small fan-out.

Ask each agent for 3-5 crossings in the required sentence shape, each with its trigger
quote and date. Expect ~20 candidates and expect most to be bad — that's the point of
having a triage stage.

## Stage 2 — Triage (inline, mechanical, no agents)

Delegating this re-introduces the taste you're trying to remove. Apply rules:

1. **Dedup** by the quantity being measured, not by title. Two candidates measuring the same thing differently are one candidate.
2. **Kill anything with no practitioner axis.** Novelty-only crossings (one more language, one more model) don't survive review.
3. **Kill anything Harshul can't run** — hardware, traces, or budget out of reach.
4. **Kill anything with no reachable kill test.** If every outcome is interesting, it isn't a question.
5. **Flag ownership.** Anything on someone's public topic list is *theirs* — `Owned` if a repo with experiments exists, `Offered` if it's listed but unstarted. Both need an ask before you take them, and that ask is a relationship cost worth respecting. Only `Free` candidates proceed unflagged.

~10 should survive. Show Harshul the kill list with one-line reasons — the kills are often
more informative than the survivors, and he may rescue one you misjudged.

## Stage 3 — Vet adversarially (2 agents per candidate, pipelined)

Each surviving candidate gets two agents with **different lenses**, launched together:

- **The scoop refuter** — job is to *prove the idea is already published*. Runs `workshop-idea-scout/scripts/arxiv_scoop.py` with a real query list, resolves every ID through the API, searches engine issue trackers and recent workshop programs too. Default verdict is "already covered" unless it genuinely can't find anything — set the prior against the idea, because optimism here costs GPU months.
- **The practitioner skeptic** — job is to argue *nobody would change anything on Monday*. Names the simple baseline that probably wins and the confound that probably explains the effect.

A candidate survives only if **both** fail to kill it. Keep each verdict with its evidence;
the scoop refuter's search is reusable as the literature review's §4, so nothing is wasted.

Expect 3-5 survivors from 10. Fewer than 3 is normal and is not a reason to lower the bar
— it's a reason to run another generation round with different axis families.

## Stage 4 — Briefs (1 agent per survivor)

One agent per survivor, writing the 11-section 3-page brief from
`workshop-idea-scout/references/brief-template.md`, handed the refuter's evidence so §2's
prior-work check is grounded rather than invented.

Then assemble a ranked shortlist for Harshul:

| Rank | Idea | Owner | The crossing | Kill test | $ | Venue | Scoop risk (broad/narrow) | Main-track? |
|---|---|---|---|---|---|---|---|---|

Rank by **feasibility × novelty**, not by how exciting the idea sounds. The exciting ones
are usually exciting because they're expensive.

## Stage 5 — The gate (stop here)

**Stop and hand the shortlist to Harshul.** Do not pre-register, do not scaffold, do not
spend. Choosing what to spend months on is his call and nothing downstream is reversible
cheaply.

Say plainly what the funnel did — how many generated, how many killed and why, what the
scoop risks are, and which ideas are owned by someone else. If a candidate died for a
reason he might disagree with, say so; the funnel's judgment calls should be visible, not
buried.

## Stage 6 — Pre-register (inline, with Harshul)

Don't delegate this. The kill clause is a judgment about what would change his mind, and an
agent will cheerfully write an unreachable one that makes the idea look safe.

Work through `workshop-idea-scout/assets/decision_rule.json` together, then:

```bash
python workshop-idea-scout/scripts/lock_decision_rule.py check decision_rule.json
python workshop-idea-scout/scripts/lock_decision_rule.py lock  decision_rule.json
```

Commit both files before anything is spent. Then verify the kill clause by hand against a
plausible outcome — `check` can't tell whether a rule is *reachable*, only whether it exists.

## Stage 7 — Scaffold and run

Hand each chosen idea to **`research-paper-kit`** (repo, manuscript skeleton with visible
placeholders, citation-verification protocol) and then **`applied-science-team`** to run
it. One agent per idea; worktree isolation if two run concurrently in the same repo.

Carry forward, don't regenerate: the brief becomes the paper's intro and related work, the
refuter's search becomes the literature review, the decision rule becomes the evaluation
plan. Regenerating any of these loses the dated evidence and the pre-registration, which
were the whole point.

---

## What makes this trustworthy

Fan-out multiplies throughput and it multiplies fabrication. These are the constraints that
keep the second from eating the first — they appear in every agent prompt in
`references/agent-prompts.md` and should not be relaxed for speed:

- **No arXiv ID in any output unless the script resolved it.** Models produce plausible fake IDs effortlessly, and at 20 candidates nobody checks by hand. The script is the only acceptable source.
- **Verbatim quotes with dates for every trigger.** A claim an agent can't quote, it probably inferred.
- **Agents report kills, not just finds.** An agent that returns five survivors from five candidates did not vet anything.
- **Ownership labels survive to the final table.** Quietly dropping the label is how someone's live topic gets taken.
- **Every stage reports what it dropped.** Silent truncation reads as coverage. If an agent only checked the first ten results, that belongs in the output.
- **The human gate is not optional.** No spending, no repo, no commitment without stage 5.

## Reference files

| File | Read it when |
|---|---|
| `references/agent-prompts.md` | Launching any stage — exact prompts per role |
| `references/scaling.md` | Choosing fan-out width and sequencing for the batch size at hand |
| `workshop-idea-scout/references/gap-finding.md` | Writing or judging crossings |
| `workshop-idea-scout/references/scoop-search.md` | Anything about the prior-art search |
| `workshop-idea-scout/references/venues.md` | Venue fit and the main-track escalation test |
| `workshop-idea-scout/references/brief-template.md` | Stage 4 |
