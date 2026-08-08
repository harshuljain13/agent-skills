# Grounding (RAG vs RAGless) and tool-calling over voice

Two ways an agent gets beyond its own weights: **retrieval** (facts) and **tools** (actions +
computation). A voice agent needs both, routed intelligently so neither adds latency on turns that
don't need it.

## Corpus prep (the input to both paths)
- Scrape/normalize the source of truth (site, catalog JSON, docs, GitHub) into **clean per-topic
  Markdown** (`docs/faq.md`, `docs/pricing.md`, `docs/products.md`, policies, …) **plus one
  combined `context.md`** that captures the whole dataset in clean form.
- Keep bootcamp-meta / README / boilerplate **out** of agent grounding — only real content.
- `docs/*.md` feed the RAG chunker; `context.md` is the RAGless payload.

## RAG path — chunk · embed · index · retrieve · rerank
1. **Chunk** the docs with metadata (`{id, text, metadata:{product_id, category, section, tier?}}`)
   so citations and filtering work.
2. **Embed** with the profile's model (hosted small model for `light`, local MiniLM for `rich`).
3. **Index** in **FAISS** (local file index — no vector DB service needed at agent scale).
4. **Retrieve top-k** (k is a frontend slider) by vector similarity.
5. **Rerank** the top-k (LLM reranker in `light`, cross-encoder in `rich`) and keep the best few.
6. Inject the surviving chunks into the prompt **with source citations**; return `rag_ms`.

**Visualization (optional but high-value for teaching/debugging):** project chunk vectors to 2-D to
show clustering, and overlay a **query point + its nearest-k chunks** so retrieval is legible.
Expose top-k sliders on that view.

## RAGless path — one clean document straight into context
Inject the whole `context.md` directly into the LLM prompt. No retrieval step, no index.
- **Pro:** zero retrieval latency, no "missed the relevant chunk" failure, dead simple.
- **Con:** burns tokens (whole corpus every turn), and doesn't scale past what fits the context
  window.
- Return its `latency`/token cost so it's **directly comparable** to RAG.

## Route between them — don't retrieve on every turn
Encode routing in the **system prompt**, and make it explicit which questions use which path:
- **RAG / RAGless (grounding):** factual questions about catalog, pricing, policies, FAQs.
- **Tools (no RAG):** cart math, actions, state changes, computed values — retrieval adds nothing.
- **Neither:** greetings, chit-chat, clarifications.
Always-on RAG wastes latency + tokens and can *degrade* answers by stuffing irrelevant chunks into
turns that needed none. When RAG finds nothing relevant, the prompt should fall back to "not in my
docs" / RAGless — never hallucinate to fill the gap.

**RAG vs RAGless as a first-class comparison:** let the user toggle at runtime and show token cost +
latency for each. The lesson (and the right default) comes from the numbers, not dogma.

## Tools — registry, allowlist, timed loop, shared state

### Registry + allowlist
- Define each tool with a **JSON schema** in a `registry.py` that carries an **enable/disable map**.
- **Only advertise allowed tools to the LLM.** A manual per-tool on/off panel (all / none / any
  subset) is a genuine requirement — it lets you scope what the agent can do and A/B tool impact.
- A disabled tool that gets called → the orchestrator **refuses cleanly** and the LLM **re-plans**.
  Never silently execute a disallowed tool.

### The tool-call loop
- Runs in the orchestrator. Model emits tool calls → execute them (**each timed → `tool_ms`**) →
  append results → re-invoke the model.
- In **streaming mode**, stream the final continuation token-by-token into TTS **while tools run**
  (see `latency-and-streaming.md` → "streaming tool loop"). Multiple rounds allowed, capped.

### Shared state (don't let voice and UI diverge)
- Bridge agent state to whatever the app already uses. In the reference build, cart tools read/write
  the **site's existing `nimbus_cart`** (localStorage, item shape `{product_id, product_name, tier,
  seats, price}`) so the on-screen cart and the voice-driven cart are the **same object**. The user
  says "add the Pro plan," and the site cart updates live.
- Design tools around real user intents. Worked example — 11 cart/pricing tools:
  `add_to_cart`, `cart_total`, `checkout` (whole cart), `annual_price`, `annual_savings_pct`,
  `sort_products_by_price(order)`, `top_k_expensive(k)`, `remove_item`, `checkout_item`,
  `clear_cart`, `product_lookup` (fetch product/tier details for grounding).

### Tools vs RAG for facts
When the answer is a **computation or a stored value** (cart total, annual savings %, "the 3 most
expensive plans"), that's a **tool**, not retrieval. RAG is for prose facts in the corpus; tools are
for math, actions, and structured lookups. Routing them correctly is half of keeping latency low.
