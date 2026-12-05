# Scaling the fan-out

How wide to go, and how to sequence it, for the batch size in front of you.

## Match the width to the ask

Over-fanning a small ask wastes tokens and buries the answer in a report nobody reads.
Under-fanning a big one produces four variations of the same obvious idea.

| Ask | Stage 1 generators | Vetting | Briefs | Notes |
|---|---|---|---|---|
| "is this idea novel?" | 0 | 2 (refuter + skeptic) on the one idea | 0 | Use `workshop-idea-scout` directly; this skill is overkill |
| "find me an idea for X" | 2 | 2 per survivor | 1 | ~6-8 agents total |
| "find me 3-5 ideas" | 4 | 2 per survivor | 1 per survivor | ~15-20 agents; the default shape |
| "build me a topic desk" | 6 + 3 sweepers | 2 per survivor | 1 per survivor | 35+ agents; run in rounds, not all at once |
| "triage this list of 10" | 0 (he supplied them) | 2 per candidate | 1 per survivor | Skip stages 0-1 entirely |

When Harshul hands over an existing list, **skip generation and go straight to triage.**
Re-generating ideas he already has is the most common way to waste a fan-out, and it
implicitly tells him his list wasn't good enough.

## Sequencing

**Pipeline by default.** Each candidate runs generate → refute → brief as its own chain.
Candidate A's brief gets written while candidate B is still being refuted. Wall-clock is
the slowest single chain, not the sum of the slowest per stage.

**Two places a barrier is actually correct:**

1. **After stage 1**, before triage. You cannot dedup candidates you haven't seen, and dedup before vetting is what stops you paying twice to refute the same idea in two phrasings.
2. **After stage 4**, before the gate. Harshul needs the whole ranked shortlist to choose, not a trickle.

Everywhere else a barrier just makes fast agents wait on slow ones.

**Rounds, not one giant launch.** Past ~20 concurrent agents, you lose the ability to
notice a systematic problem — like every generator producing novelty-only crossings
because the inventory was thin. Run a first round, read the kill list, fix the prompts,
then run the second. The second round is always better than the first, and that
improvement is worth more than the parallelism you gave up.

## Loop until dry, for discovery asks

When the ask is "find everything" rather than "find me three", a fixed count misses the
tail. Keep generating until two consecutive rounds produce nothing that survives triage:

1. Round: fan out generators with axis families *not yet used*, or the same families against triggers not yet crossed.
2. Dedup new candidates against **everything seen so far** — including the ones you killed. Deduping only against survivors makes rejected candidates reappear every round and the loop never converges.
3. If no fresh candidates survive triage, increment a dry counter; otherwise reset it to zero.
4. Stop at two consecutive dry rounds.

The dedup set is the whole point. Keep it as a running list of the *quantities being
measured*, not titles, because the same quantity gets three different titles across rounds.

## Budget guidance

Stage 1-4 agents are reading and searching: cheap relative to a single GPU experiment, and
far cheaper than a wrong month. The honest framing for Harshul: **the fan-out exists to
make killing ideas cheaper than running them.** A funnel that kills seven of ten
candidates for the cost of a few agent-hours has already paid for itself several times over
against one $450 project that shouldn't have started.

Where the real cost sits, in order:
1. A project started on a scooped idea — weeks, plus the submission
2. A project whose kill clause was unreachable, so it couldn't end — months
3. GPU time — $400-700 for a full grid, $6-15 for a first experiment
4. The fan-out itself — the smallest item on this list

Spend freely at stages 1-4 and guard stages 6-7 hard. That's the whole economic argument
for the method.

## When the funnel misbehaves

| Symptom | Likely cause | Fix |
|---|---|---|
| Nothing gets killed in stage 3 | Refuter prompts too gentle; verdict prior not set against the idea | Re-run with "your default verdict is ALREADY COVERED" emphasised; require the 3-5 closest papers read in full |
| All candidates look alike | Generators shared a prompt, or the inventory is thin | Assign distinct axis families; sweep more sources first |
| Survivors are all expensive | Generators ignored the budget constraint | Restate the Exp01 ceiling and require a costed kill test per candidate |
| No main-track candidates | Correctness and methodology families weren't run | Add those two generators — they're the only families that reach main tracks |
| Briefs cite papers that don't exist | An agent bypassed the script | Non-negotiable defect. Re-run the brief with the resolved-ID list pasted in, and check the others |
| Scoop risk is "low" everywhere | Search vocabulary was wrong, not the area empty | Check per-query hit counts; zeros mean wrong vocabulary |
