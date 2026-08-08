# Turn-taking: VAD endpointing and echo-aware barge-in

This is what separates a voice *agent* from a text bot with a microphone. Get it wrong and the
agent talks over the user, cuts them off, or can't be interrupted. Both problems are about deciding
**who holds the floor**.

## Endpointing — "is the user done talking?"

The agent must decide when a user's turn has *ended* so it can start responding. Too eager and it
interrupts the user's own sentence; too patient and every reply feels laggy.

- Use a **voice-activity detector (VAD)** on the client to detect speech vs silence in the mic
  stream.
- Finalize the turn after a **tunable silence duration** — expose it as a control (e.g. 500 ms /
  700 ms). This is the single biggest lever on "feels snappy" vs "cuts me off."
  - Short (≈500 ms): snappy, but clips users who pause mid-thought.
  - Long (≈700 ms+): patient, natural for slow speakers, but adds dead air before every reply.
- **Partial vs final transcripts:** stream ASR *partials* to the UI for responsiveness, but only
  act (RAG/LLM) on the **final** transcript emitted at endpoint.
- **Reject empty/noise turns:** if the endpoint fires but the transcript is empty or noise, **skip
  the turn — make no LLM call.** A VAD that trips on a door slam should cost nothing.

## Barge-in — "the user is interrupting; yield the floor NOW"

The user must be able to **cut the agent off mid-sentence** and be heard immediately. This is the
feature that makes a voice agent feel alive.

### Why it's hard: the agent hears itself
The agent's own TTS plays through the speaker and comes back into the microphone. Naive VAD
"detects speech" during playback — which is the agent's *own voice* — and false-triggers a barge-in
on every reply. You need to distinguish **the user speaking** from **the agent's echo**. This is a
**double-talk detection** problem.

### The mechanism: echo-aware double-talk detection
- Run an **echo-aware** detector that knows what the agent is currently playing (the TTS signal is
  a known reference) and only fires barge-in on mic energy that **isn't** explained by that
  reference — i.e., genuine user speech over the top.
- Expose **sensitivity** as Off / Low / Medium / High:
  - **Off** — no barge-in; agent always finishes (good for noisy rooms / kiosks).
  - **Low** — only strong, clear interruptions cut in (default; resists echo/noise).
  - **Medium / High** — progressively easier to interrupt (quiet rooms, power users), at higher
    risk of the agent's own audio or background noise triggering false cuts.
- Browser AEC (acoustic echo cancellation, `echoCancellation: true` on `getUserMedia`) helps but is
  **not sufficient** alone — keep the sensitivity control on top of it.

### On interrupt, do all of this atomically
1. **Halt TTS playback immediately** — stop the current audio and drop any buffered chunks. Latency
   here is felt directly; it must be instant.
2. **Cancel in-flight downstream work** — the streaming LLM generation and any pending TTS
   synthesis for this turn. Don't let a cancelled reply keep generating.
3. **Append `[cancelled by user]` to conversation history** at the point playback stopped. This is
   critical: it keeps the model's context aligned with **what the user actually heard**, not the
   full reply it intended. Without it, the model "believes" it said things the user never heard, and
   follow-ups get incoherent ("as I mentioned…" — no, you were cut off).
4. **Immediately open the mic** for the user's interrupting turn (which is often already in
   progress — buffer it).

### Barge-in during a tool call
If the user interrupts while a tool is running: **cancel the TTS only.** Let the tool finish or roll
back cleanly (don't leave state half-mutated), and still append the cancel marker. A cancelled
*spoken* answer must not mean a half-applied *action*.

## Tuning checklist
- Test in both quiet and noisy environments — sensitivity that's perfect in a quiet room is useless
  in a café.
- Test self-triggering: does the agent barge-in on its own long replies? If yes, echo-awareness is
  broken or sensitivity is too high.
- Test the clip point: does `[cancelled by user]` land where audio actually stopped, or where
  generation stopped? It must be the former.
- Test rapid back-and-forth: user interrupts, agent yields, user speaks, agent responds — no dropped
  turns, no doubled audio.
