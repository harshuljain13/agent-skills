# Orchestration — running the team in Claude Code

Two modes. Use interactive for one or two milestones with a human in the loop; use the Workflow for
a comprehensive, deterministic multi-milestone run (opt-in — it spawns many agents).

## Interactive mode (Agent tool)

Per milestone, the Chief (you) runs four steps. Fan out anything independent in a **single message**.

1. **Frame** — one AS-III call (with an AS-I for lit scan/data), `schema: FRAMING`.
2. **Experiment** — spawn **both AS-II tracks in one message** (parallel). Instruct each to use a
   different approach and to lean on an AS-I for execution. `schema: TRACK_RESULT`.
3. **Evaluate + verify** — one AS-III call per claimed result, `schema: VERDICT`; optionally an AS-I
   `TASK_RESULT` that independently replicates from the configs.
4. **Integrate + decide** — you read `FRAMING` + both `TRACK_RESULT`s + `VERDICT`s, update the
   research log, and choose **iterate** or **advance**.

Prompt skeleton for a sub-agent (prepend the house ethos + the level persona from `personas.md`):
```
<house ethos>
<AS-II persona>
Milestone: <the one question this milestone answers>
Your track: take an approach DIFFERENT from <the other track's approach>.
Charter claim + success metric + baseline: <...>
Budget for this track: <...>
Return a TRACK_RESULT object. Include ablations and your own confidence + what would make you distrust it.
```

Rules: sub-agents return **structured objects**, not prose. A result is "established" only when
`VERDICT.survives == true` (and ideally an AS-I replication reproduced it). Keep the log yourself.

## Comprehensive mode (Workflow tool) — drop-in script

Requires explicit opt-in. Scale the fan-out to the ask. This pipelines milestones and adversarially
verifies every claimed result before it counts.

```js
export const meta = {
  name: 'applied-science-team',
  description: 'Chief + AS-III/II/I team: framing → 2 parallel experiment tracks → adversarial verify → interpret, per milestone',
  phases: [ { title: 'Frame' }, { title: 'Experiment' }, { title: 'Verify' }, { title: 'Interpret' } ],
}

const ETHOS = `You are a senior Amazon applied scientist (~10 projects/5yrs, patents): rigor over
enthusiasm, baselines + chance levels on every metric, ablations before conclusions, skeptical of
your own results, fluency separated from reasoning. Your final message IS your return value.`

// args = { milestones: [{ question, approaches: [a, b] }], claim, metric, baseline, budget }
const M = args?.milestones ?? []

const FRAMING = { type:'object', properties:{ prior_art:{type:'array'}, hypotheses:{type:'array'},
  success_metric:{type:'object'}, novelty_claims:{type:'array'}, risks:{type:'array'} } }
const TRACK = { type:'object', properties:{ approach:{type:'string'}, artifact:{type:'string'},
  setup:{type:'object'}, ablations:{type:'array'}, result:{type:'object'}, self_critique:{type:'object'} },
  required:['approach','result','self_critique'] }
const VERDICT = { type:'object', properties:{ claim:{type:'string'}, refutation_tried:{type:'array'},
  survives:{type:'boolean'}, confidence_0_1:{type:'number'}, caveats:{type:'array'} }, required:['survives'] }

const results = await pipeline(
  M,
  // Frame (AS-III)
  (m) => agent(`${ETHOS}\n[Applied Scientist III] Frame milestone: ${m.question}\nClaim: ${args.claim} · metric ${args.metric} vs baseline ${args.baseline}. Return FRAMING.`,
               { phase:'Frame', schema:FRAMING, label:`frame:${m.question.slice(0,30)}` }).then(f => ({ m, f })),
  // Experiment: two AS-II tracks in parallel, different approaches
  ({ m, f }) => parallel((m.approaches ?? ['A','B']).slice(0,2).map((ap, i) => () =>
        agent(`${ETHOS}\n[Applied Scientist II] Experiment track for: ${m.question}\nYour approach: ${ap} (must differ from the other track). Framing: ${JSON.stringify(f)}. Lean on an AS-I for execution. Return TRACK_RESULT with ablations + self_critique.`,
              { phase:'Experiment', schema:TRACK, label:`exp:${ap}` })
      )).then(tracks => ({ m, f, tracks: tracks.filter(Boolean) })),
  // Verify: AS-III adversarially refutes each claimed result
  ({ m, f, tracks }) => parallel(tracks.map(t => () =>
        agent(`${ETHOS}\n[Applied Scientist III] Adversarially verify this result — try to REFUTE it (leakage, wrong baseline, overfit eval, cherry-picked slice, seed/variance). Default survives=false if uncertain.\nResult: ${JSON.stringify(t.result)} from approach ${t.approach}. Return VERDICT.`,
              { phase:'Verify', schema:VERDICT, label:`verify:${t.approach}` }).then(v => ({ t, v }))
      )).then(vs => ({ m, tracks, verdicts: vs.filter(Boolean) })),
  // Interpret: AS-III synthesizes surviving evidence for the Chief
  ({ m, tracks, verdicts }) => {
     const survived = verdicts.filter(x => x.v?.survives)
     return agent(`${ETHOS}\n[Applied Scientist III] Interpret milestone "${m.question}". Surviving results: ${JSON.stringify(survived.map(x=>({approach:x.t.approach, result:x.t.result})))}. State: claim supported/refuted/unresolved for this milestone, signal vs artifact, and the honest limitations. Recommend iterate or advance.`,
                  { phase:'Interpret', label:`interpret:${m.question.slice(0,24)}` })
       .then(interpretation => ({ milestone:m.question, tracks, verdicts, established: survived.length>0, interpretation }))
  }
)

return { milestones: results.filter(Boolean) }   // Chief writes the final report from this
```

The Chief reads the returned per-milestone objects, writes the **research log** and the **final
report** (`references/report-template.md`), and — if a milestone's evidence is fragile — reruns that
milestone with tighter approaches before advancing.

## Notes
- **Independent replication:** for high-stakes results, add an AS-I stage that reruns a track's
  configs from scratch (`TASK_RESULT.replication`). A mismatch is itself a finding.
- **Budget:** in comprehensive runs, scale the number of milestones/tracks to the user's stated
  depth; log anything you cap so "we covered it" is never a silent overclaim.
- **Compose:** when the artifact is an SLM, hand the experiment tracks the `slm-training-and-data`
  skill; when a milestone needs a written spec, use `spec-dev`; capture the report to Notion with
  `deep-dive`.
