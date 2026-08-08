---
name: voice-agent
description: >-
  Advanced, domain-agnostic playbook for building a production, low-latency, streaming
  VOICE AGENT — the full ASR → (RAG | context) → LLM (streaming + tool-calling) → TTS loop
  with barge-in, VAD endpointing, conversation memory, and a first-class per-stage latency
  budget. Use when the user wants to build/design/debug a voice assistant, speech agent,
  "talk to my site/docs" widget, real-time voice pipeline, phone/browser voice bot, or asks
  about turn-taking, barge-in/interruptions, endpointing/VAD, streaming TTS buffering,
  time-to-first-audio (TTFA), tool-calling over voice, RAG-grounded speech, or picking/swapping
  ASR/LLM/TTS providers. Every pipeline stage is swappable and timed; optimize for perceived
  latency and graceful interruption, not just correctness. Worked reference: Nimbus voice agent
  (FastAPI + WebSocket + FAISS + OpenAI/Gemini/ElevenLabs).
---

# Build a production streaming voice agent

A repeatable architecture for turning any text corpus (docs, catalog, knowledge base) into a
**real-time voice agent** that a user can interrupt, that grounds answers in your data, that runs
tools, and that reports **where every millisecond went**. Optimize for **perceived latency** and
**natural turn-taking** — a voice agent that is factually perfect but takes 4 s to start talking,
or that can't be cut off mid-sentence, feels broken.

**The one insight that shapes everything:** a voice agent is a *latency pipeline*, not a request/
response API. Design it around **time-to-first-audio (TTFA)** and **interruptibility** from day
one — retrofitting streaming and barge-in onto a batch pipeline is a rewrite. Stream every stage
that can stream, overlap stages, and measure each one on every turn.

---

## The turn pipeline (memorize this)

```
mic → VAD endpointing → ASR → route(RAG | RAGless) → LLM(stream + tool loop) → TTS(buffered) → speaker
        └─ barge-in (echo-aware double-talk) watches the whole downstream and can cancel it ─┘
```

Cross-cutting, present from turn one (not a later phase): **conversation memory** (last-N verbatim
+ rolling summary), **barge-in/interrupt handling**, and a **fixed per-stage latency trace**
returned on every turn.

### The canonical latency trace — return this on EVERY turn
```
{ asr_ms, rag_ms, llm_ttft_ms, llm_total_ms, tool_ms, tts_ms, buffer_ms, total_ms }
```
`llm_ttft_ms` (time to first token) vs `llm_total_ms` is the streaming-vs-batch story.
`buffer_ms` is what you deliberately traded for smooth audio. Surface a per-stage % breakdown and
**call out the single biggest contributor** — that is where the next optimization goes. See
`references/latency-and-streaming.md` for the full budget model and the streaming tool loop.

---

## Build it in gates (each independently testable before the next)

Build **stage by stage in a playground** before wiring the live voice loop. Text mode first, voice
last — you cannot debug RAG or tools through a microphone.

| Gate | Delivers | Test in isolation |
|---|---|---|
| 0 · Foundation | one backend process, key management, latency-trace scaffold | health check returns stage timings shape |
| 1 · Corpus | scrape/normalize source → per-topic docs + one combined `context.md` | every topic covered in `docs/*.md` |
| 2 · RAGless chat | grounded text chat injecting `context.md`; context inspector | answers correct; prompt + token count visible |
| 3 · RAG | chunk · embed · FAISS index · top-k retrieve · rerank | right chunks returned; `rag_ms` shown |
| 4 · RAG vs RAGless | runtime toggle + token/latency comparison + citations | both answer; costs compared side-by-side |
| 5 · LLM controls | providers, system prompt, response length, memory, RAG routing | history-N + summary work; routing behaves |
| 6 · Streaming vs batch | `mode` flag; TTFT vs total comparison | first token arrives early in stream mode |
| 7 · Tools | tool registry + allowlist + tool-call loop, each timed | allow/deny changes what the LLM can call |
| 8 · ASR | browser + server providers; transcript in chatbox | each provider transcribes; `asr_ms` shown |
| 9 · TTS | providers + playback buffering; `buffer_ms` surfaced | audio plays smoothly; buffer tradeoff visible |
| 10 · Voice loop | mic → VAD endpointing → ASR → chat → TTS + **barge-in** | can interrupt mid-reply; turn finalizes on silence |
| 11 · Latency dashboard | per-turn stage % + biggest-contributor callout | one glance shows the bottleneck |
| 12 · Widget + deploy | embedded streaming widget, shared config, bridged state | text or voice, streaming, grounded, tool-driven |

Rationale: each gate is a small, obviously-testable surface. A playground that shows **only the
controls that are live today** beats a wall of dead "coming soon" knobs (real user feedback from
the reference build).

---

## Architecture decisions that matter

- **One backend process, transport split by need.** REST for scrape/RAG/single-stage/config;
  **WebSocket (or SSE)** for the streaming voice loop and token streaming. Don't build a
  microservice fleet at agent scale — RAG is a *module in-process*, not a service.
- **Swappable providers behind one adapter.** A unified `complete()` / `stream()` LLM interface;
  ASR and TTS each behind one service interface. Providers become a config value, not a code path.
  Worked set: LLM = OpenAI lite/heavy + Gemini flash/pro; ASR/TTS = browser + OpenAI + Gemini +
  ElevenLabs. Adding a provider must not touch the orchestrator.
- **Embedding/rerank as pluggable profiles** (one env var):
  - `light` (cloud-friendly, default): hosted embeddings (e.g. `text-embedding-3-small`) + **LLM
    rerank**. No `torch`, small image, low RAM.
  - `rich` (local): `sentence-transformers` MiniLM + **cross-encoder** rerank; best for the vector
    clustering visualization.
  Changing profile **rebuilds the index** — guard that.
- **Session-based from the start.** Every call carries a `session_id`; the server holds that
  session's cart/state and conversation history. Voice turns and text turns share one session.
- **Frontend-settable keys.** Let keys be entered in-browser → `localStorage` → sent as per-request
  `X-*-Key` headers, taking precedence over server `.env`. For public deploys set
  `REQUIRE_USER_KEYS=true` so the server never spends its own key. Never log or commit a key.

See `references/architecture-and-providers.md` for the module layout, the provider adapter shape,
and the full API contract (session `/chat` + `/chat/stream` SSE, `/models`, `/inspect`, `/tools`,
`/rag/*`).

---

## The four things people get wrong

### 1. Latency is a feature — budget and overlap, don't just sum
The user hears **TTFA**, not total. Stream LLM tokens into TTS **chunks** so audio starts while the
LLM is still generating. Start retrieval as soon as the transcript is final. A batch pipeline that
awaits each stage end-to-end will feel ~2–3× slower than a streamed one with the *same* total work.
Measure `llm_ttft_ms` separately from `llm_total_ms` and optimize the former. Full model:
`references/latency-and-streaming.md`.

### 2. Barge-in and endpointing are the hard part of "voice"
Text agents don't have turn-taking; voice agents live and die by it.
- **Endpointing (VAD):** decide when the user is *done* talking. Use a client-side voice-activity
  detector with a **tunable silence-duration** (e.g. 500 / 700 ms) to finalize the turn. Too short =
  chops the user off; too long = laggy. Make it a slider, not a constant.
- **Barge-in:** the user must be able to **interrupt the agent mid-sentence**. This is an
  **echo-aware double-talk detector** (Off/Low/Medium/High sensitivity) — naive VAD triggers on the
  agent's *own* TTS coming back through the mic. On interrupt: **halt TTS immediately**, cancel the
  in-flight LLM/tool work, and append `[cancelled by user]` to history so the model's context
  matches **what the user actually heard**, not what it planned to say.
Full treatment (echo cancellation, double-talk, sensitivity tuning, edge cases):
`references/barge-in-and-endpointing.md`.

### 3. RAG routing is a system-prompt decision, not always-on retrieval
Not every turn needs retrieval. Encode routing rules in the system prompt: **factual/catalog/policy
questions → RAG**; **math, cart actions, state changes → tools, no RAG**; **chit-chat → neither**.
Always-on RAG burns latency and tokens and pollutes the prompt on turns that don't need it. Offer a
**RAGless** path too (inject one combined `context.md`) and *compare* token cost + latency against
RAG so the tradeoff is visible, not assumed. Retrieval + tools detail: `references/rag-and-tools.md`.

### 4. Tools over voice need an allowlist, a timed loop, and shared state
Expose tools with JSON schemas in a **registry with an enable/disable map** — only advertise
allowed tools to the LLM (a manual on/off panel is a real requirement, not a nicety). Run the
tool-call loop in the orchestrator, **time each call** (`tool_ms`), and in streaming mode **stream
the final answer token-by-token while tools run**. Bridge tool/agent state to whatever the rest of
the app already uses (e.g. the site's existing cart object) so voice and UI never diverge. Refuse a
disabled tool cleanly and let the LLM re-plan. Detail: `references/rag-and-tools.md`.

---

## Conversation memory (cross-cutting)

Hold **last-N turns verbatim** (N is a user-facing slider) and a **rolling summary** of everything
older. Verbatim preserves exact recent phrasing (pronoun resolution, "the second one"); the summary
keeps long conversations inside the context window without unbounded token growth. On interrupt,
the appended `[cancelled by user]` marker is part of this history — it keeps the model honest about
what was actually spoken.

---

## Edge cases to handle explicitly (they will happen)
- Missing provider key → mark provider unavailable, disable it in the UI, don't crash mid-turn.
- Endpoint fires on background noise → skip the empty turn, **no LLM call**.
- Barge-in mid-tool-call → cancel **TTS only**, let the tool finish or roll back cleanly; append the cancel marker.
- RAG finds nothing relevant → routing prompt falls back to "not in my docs" / RAGless, not a hallucination.
- Non-streaming provider used in streaming mode → **fall back to batch and report it**, don't hang.
- Buffer too small vs long TTS → surface `buffer_ms` vs audio underruns so the tradeoff is a knob, not a mystery.
- Embedding profile switched → rebuild index behind a guard before serving retrieval.

---

## References
- `references/latency-and-streaming.md` — the TTFA budget model, streaming vs batch, the streaming tool loop, TTS buffering.
- `references/barge-in-and-endpointing.md` — VAD endpointing, echo-aware barge-in, double-talk, sensitivity tuning.
- `references/rag-and-tools.md` — chunk/embed/index/rerank, RAG-vs-RAGless routing, tool registry + allowlist + timed tool loop, shared state.
- `references/architecture-and-providers.md` — module layout, provider adapters, session model, full API contract, deploy.

**North star:** a user can *talk over* the agent, get a *grounded* answer that starts speaking
fast, have it *do something* (run a tool), and you can point at the latency trace and say exactly
where the time went.

## Reference project
Full worked implementation (Vizuara Voice Agents bootcamp, Nimbus SaaS catalog):
`work/projects/experiments_and_courses/voice-agents/vizuara/harshul-nimbus-voice-agent` — its
`.spec-dev/` (requirements → spec → phases) is the design of record; `backend/app/` is the
stage-by-stage implementation this skill generalizes.
