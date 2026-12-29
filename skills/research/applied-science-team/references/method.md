# The method — decomposition, iteration, loophole hunting, evaluation, interpretation

This is the science the team runs. The Chief drives it; AS-III supplies the depth.

## 1. Charter — before any agent is spawned
Write four lines and get them agreed:
- **Falsifiable claim** — the one sentence you want to prove or refute ("a 300M domain SLM writes
  fluent domain prose but is capacity-bound on multi-step reasoning").
- **Success metric + baseline** — the number and what beats-nothing looks like (chance level, a
  trivial baseline, or the incumbent). A metric without a baseline is not a result.
- **Deliverable** — artifact + report; what "done" physically is.
- **Budget/constraints** — compute, time, data, tokens, licenses. Track spend against it.

If you can't write what would prove you **wrong**, stop — the problem isn't framed yet.

## 2. Decompose into iterative, impactful milestones (the highest-leverage step)
Break the goal into **3–6 milestones**, ordered **cheapest / most-de-risking first**. Each milestone:
- **Answers one question** that gates the next (if it fails, later milestones change or die).
- **Is independently valuable** — produces an artifact or a decision you'd keep even if you stopped.
- **Has an explicit kill/advance criterion** set *before* running it.

Design each gate to **kill bad options cheaply**. A good milestone ladder for "construct an SLM,"
for instance: *smoke-test the pipeline → validate the tokenizer/data → cheap ablation sweep (LR/mix)
→ scaled winner run → SFT → honest capability eval.* Never skip a cheap rung to reach an expensive
one — the cheap rung is where you catch the bug that would have wasted the expensive run. (For SLM
specifics, compose with `slm-from-scratch` / `slm-training-and-data`.)

## 3. The per-milestone loop
```
FRAME → EXPERIMENT ×2 (parallel) → EVALUATE + adversarially verify → INTERPRET → iterate | advance
```
- **Two angles, always.** The two AS-IIs test the milestone's question with *different* approaches.
  Convergence is evidence; **divergence is a finding to explain**, not to average away.
- **Ablations isolate cause.** A result without an ablation is a correlation. Change one variable at
  a time; report the effect.
- **Iterate on a failed/fragile result; advance on a met gate.** Log *why* either way.

## 4. Loophole & gap hunting (AS-III's specialty — and the adversarial pass)
Two directions, both required:
- **Outward (framing):** where do existing approaches quietly fail? Unstated assumptions,
  cherry-picked benchmarks, missing baselines, distribution they don't cover. These gaps are where
  novelty (and patents) live — *and* where your own approach will be attacked, so find them first.
- **Inward (verification):** treat every one of your own claimed wins as guilty until proven
  innocent. Run the refutation checklist:
  - **Leakage** — did eval data touch training/SFT? (the most common silent killer)
  - **Wrong/absent baseline** — is the "win" actually above chance / the incumbent?
  - **Overfit eval** — tuned against the same set you report on?
  - **Cherry-picked slice** — does it hold on the full distribution, not the favorable subset?
  - **Seed/variance** — does it survive another seed, or is it noise?
  - **Metric mismatch** — does the metric measure the capability you're claiming?
  A finding **defaults to unproven** until it survives this pass (`VERDICT.survives == true`), and
  ideally an **independent AS-I replication** from the raw configs.

## 5. Best-of-best evaluation (AS-III designs; AS-Is run)
- **Zero-shot / held-out where possible**, so you measure real capability, not memorized eval.
- **Baseline + chance level next to every number**, always.
- **Slice it** — report the hard slices, not just the average; an average hides the failure mode.
- **Separate fluency from reasoning** — a model can win val-loss / coherent-generation while being
  capacity-bound on multi-step reasoning. Report them as different results.
- **Best-of-best ≠ best-looking.** The strongest eval is the one most likely to *break* your claim.
  Pick the eval an external reviewer would demand, then run that one.

## 6. Interpretation (Chief, on AS-III's synthesis)
Turn numbers into a defended claim:
- State the verdict on the falsifiable claim: **supported / refuted / unresolved.**
- Attribute the result: capability vs artifact, size vs data vs training, signal vs noise.
- If capacity-bound, say what would change it (scale, data, RAG for recall) and on what evidence.
- Write the **honest limitations** — everything the team could *not* establish. This section is a
  feature; its absence is the tell of a weak report.

## 7. The research log (kept throughout)
Every decision, dead end, and *why*. Dead ends are results — they stop the next team (or the next
milestone) from re-walking them. The log + the artifacts + the surviving evaluations *are* the
deliverable; the report is their synthesis.
