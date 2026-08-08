# Architecture, provider adapters, session model, API contract

## Module layout (one FastAPI process)
```
backend/app/
  main.py        config.py  latency.py  audio.py           # app, env/keys, trace helpers, transcode
  scraping/      scrape.py build_context.py render.py      # corpus → docs/*.md + context.md
  rag/           chunk.py embed.py index.py rerank.py service.py viz_math.py
  llm/           providers/{base,openai,gemini}.py orchestrator.py history.py prompts.py tokens.py registry.py
  tools/         registry.py handlers.py cart_store.py catalog_data.py
  asr/ service.py     tts/ service.py
  data/  docs/*.md  context.md  faiss.index  chunks.json  <source data>
frontend/  (static, Vercel)
  playground.(html|js|css)   # dark 3-col control panel: controls | chat | latency
  voice.(html|js|css)        # the live voice loop
  rag.(html|js|css)          # vector / query visualization
  assets/widget.js           # finalized embeddable agent, bridged to app state
  runtime-config.js          # default backend URL
```
One process, not a microservice fleet. RAG is a package in-process, not a service. Deploy: static
frontend → Vercel; backend → Railway/Render (mind cold starts on free tiers — first request wakes
an idle container, ~tens of seconds).

## Provider adapters — providers are config, not code paths
- **LLM:** one interface with `complete(messages, tools, ...)` and `stream(messages, tools, ...)`.
  Each provider (OpenAI, Gemini, …) implements it. The orchestrator never branches on provider.
  Model **keys** name capability tiers: `openai-lite` (cheap/fast), `openai-heavy` (smart),
  `gemini-flash`, `gemini-pro`. Route by turn difficulty.
- **ASR:** one `transcribe(audio) -> {text, asr_ms}` interface; providers = browser Web Speech
  (client-side, zero server latency), OpenAI, Gemini, ElevenLabs (server-side). Transcode audio with
  a bundled ffmpeg (`imageio-ffmpeg`) so formats don't bite you.
- **TTS:** one `synthesize(text) -> audio chunks` interface with buffering; providers = OpenAI,
  Gemini, ElevenLabs. Each provider's chunk cadence differs → tune `buffer_ms` per provider.
- Adding a provider must touch only its adapter file, never the orchestrator or the frontend logic.

## Keys and safety
- Precedence: per-request `X-OpenAI-Key` / `X-Gemini-Key` / `X-ElevenLabs-Key` header **over**
  server `.env`. Keys entered in-browser live in `localStorage`, sent per request.
- **Public deploy:** `REQUIRE_USER_KEYS=true` makes the backend ignore its own `.env` keys, so every
  visitor must bring their own — the owner's key is never spent by the public. Off locally.
- Never log or commit a key. `/config/providers` (or `/models`) marks a provider unavailable when its
  key is absent so the UI can disable it.

## Session model
Every chat/voice call carries a `session_id`; the server holds that session's **conversation
history** and **tool/cart state**. Text and voice turns share the session. Memory = last-N verbatim
(slider) + rolling summary of older turns.

## API contract (converge on this shape)
Request (`/chat`, `/chat/stream`, `/inspect`):
```
{ session_id, message, mode: "batch"|"stream", model_key,
  response_length: "low"|"medium"|"high",
  use_context: bool,   # RAGless: inject context.md
  use_rag: bool,       # RAG: inject top-k chunks
  top_k, rerank,
  verbatim_turns,      # last-N verbatim; older turns summarized
  temperature, system_prompt|null,
  tools_enabled, enabled_tools[] }
```
Endpoints:
- `GET /health` → corpus/status + latency-trace shape
- `GET /models` → `[{key,label,available}]` (drives the model select; `available` reflects keys)
- `POST /chat` → `{ text, latency, meta }` (batch)
- `POST /chat/stream` → **SSE**: `{type:"delta",text}` … `{type:"done",latency,meta}` / `{type:"error",error}`
- `POST /inspect` → `{ total_tokens, total_chars, messages:[{role,content,tokens,chars}] }` (context inspector)
- `GET /tools` → `[{name,description}]`
- `GET /cart?session_id=` / `POST /session/reset` — session state
- `GET /rag/status` · `POST /rag/build` · `POST /rag/retrieve {query,k,rerank}` · `POST /rag/viz/query {query,k}`
- **WebSocket** `/ws` for the live voice loop: client → `audio_frame | interrupt | end_turn | config`;
  server → `asr_partial | asr_final | llm_token | tool_call | tts_chunk | latency | error`.

`meta` per turn carries: `model, mode, prompt_tokens, verbatim_messages, summarized_messages,
summary_used, tool_calls[], rag:{k, reranked, chunks[]}` — everything the dashboard and inspector
need.

## Frontend design notes
- The playground is a **standalone dark control panel** (3 columns: controls | chat | latency), not
  the marketing-site look. Grow it **incrementally** — show only controls that are live today; don't
  pre-render future controls as disabled stubs (it reads as broken/cluttered).
- The playground writes a shared `agent_config` to `localStorage`; the embeddable `widget.js` reads
  it, so the tuned config and the shipped widget stay in sync.
- Component vocabulary worth standardizing: segmented controls for mode/length/source, toggle
  switches for tools-enabled/rerank, range sliders (top-k, verbatim history, temperature) with a
  live value, health pills, `<dialog>` modals for API keys and the context inspector.
