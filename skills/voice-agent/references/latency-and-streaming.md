# Latency budget, streaming, and the streaming tool loop

The user perceives **time-to-first-audio (TTFA)** — the gap between finishing their sentence and
hearing the first syllable of the reply. Everything here optimizes that, not end-to-end total.

## The canonical trace — emit on every turn
```
{ asr_ms, rag_ms, llm_ttft_ms, llm_total_ms, tool_ms, tts_ms, buffer_ms, total_ms }
```
Rules:
- **Every stage emits its own `*_ms`** from the moment it first exists in the pipeline. Latency is
  a first-class return value, not a debug log.
- `llm_ttft_ms` (time to first token) is tracked **separately** from `llm_total_ms`. The delta is
  the entire value proposition of streaming.
- `buffer_ms` is deliberate — it's the audio you pre-buffered to avoid choppiness. Show it so the
  buffer size is a visible tradeoff, not hidden lag.
- `total_ms` is wall-clock for the turn. In a well-overlapped pipeline it is **less** than the sum
  of stages, because stages overlap — that's the point.

## TTFA is a sum of prefixes, not a sum of stages
Naive (batch) TTFA ≈ `asr + rag + llm_total + tts`. Every stage waits for the previous to finish.

Streamed/overlapped TTFA ≈ `asr + rag + llm_ttft + tts_first_chunk`:
- Start **RAG the instant the transcript is final** (don't wait for anything else).
- Stream LLM tokens; **don't wait for `llm_total`** — the moment you have the first sentence/clause,
  hand it to TTS.
- TTS **the first chunk** while the LLM keeps generating the rest. Audio for chunk 1 plays while
  chunk 2 is still being synthesized.

This is why a streamed pipeline can feel 2–3× faster than a batch one doing identical work.

## Streaming vs batch — offer both, compare them
- **Batch mode:** await each stage; return one complete reply. Simplest; good for debugging and for
  providers/tools that don't stream. Baseline for the comparison.
- **Streaming mode:** pipeline LLM tokens into TTS chunks; emit `delta` events over SSE/WebSocket.
- Surface a **side-by-side comparison**: `llm_ttft_ms` vs `llm_total_ms`, and streamed `total_ms`
  vs batch `total_ms`. Let the user pick the mode. Seeing the numbers is the lesson.
- **Fallback:** a non-streaming provider selected in streaming mode → transparently run batch and
  **report** that you fell back. Never hang waiting for tokens that won't stream.

## The streaming tool loop (the tricky bit)
Tool-calling and streaming fight each other: you can't stream a final answer until you know whether
the model wants to call a tool. Resolve it like this:

1. Stream the LLM turn. If the model emits **tool calls** instead of content, buffer them.
2. Execute the tool calls (each timed → `tool_ms`), append their results to the message list.
3. Re-invoke the LLM with the tool results — **this** continuation is what you stream token-by-token
   into TTS. So: *tools run first (usually fast), then the final answer streams while any
   remaining/parallel tool work finishes.*
4. Support multiple rounds (model calls a tool, sees the result, calls another) up to a small cap.

Net effect for the user: a short pause while tools run, then the spoken answer streams out — not a
long silence followed by a wall of audio.

## TTS buffering — the smoothness/latency dial
Streaming TTS chunk-by-chunk risks **underruns**: if synthesis or network stalls, audio stutters.
A small playback **buffer** (`buffer_ms`) smooths this at the cost of a little added TTFA.
- Too small → choppy audio, gaps between chunks.
- Too large → smooth but laggy start.
- Make it tunable and **show `buffer_ms`** next to `tts_ms` so the tradeoff is explicit. Different
  TTS providers have different chunk cadence; the right buffer differs per provider.

## The dashboard: find the bottleneck, don't admire the total
Render per-turn **stage % contribution** (pie/bar) + total ms, and **highlight the single biggest
contributor**. Optimization is iterative: kill the top bar, re-measure, repeat. Common findings:
- Cold-start/first-request latency (idle cloud container) dwarfs everything — warm it or accept it.
- RAG rerank (LLM-based) can cost more than retrieval itself — cache or use a cheaper reranker.
- `llm_ttft` dominated by a heavy model — route simple turns to the lite model.
- TTS is the long pole → shorten replies (response-length control) or stream earlier chunks.
