# Spec: fake-tools

**Status:** Approved  <!-- Draft → Approved -->
**Date:** 2026-12-19
**Built from:** [intent.md](intent.md) (Approved)

> Stage 2 — DESIGN. What the code must do and how it should behave.

## The big picture (diagram)

```text
  you run:  uv run python -m shop_agent.demo          uv run pytest
                     │                                      │
                     ▼                                      ▼
  ┌──────────────── projects/shop_agent/src/shop_agent/ ───────────────────┐
  │                                                                        │
  │  demo.py ──► agent.py: run_agent(model, user_message, max_steps=5)     │
  │                 │   1. reply = model(messages)                         │
  │                 │   2. plain text?  → return it (the final answer)     │
  │                 │   3. tool request → TOOLS[name](**args), add the     │
  │                 │      result to messages, go back to 1                │
  │                 │                                                      │
  │       ┌─────────┴──────────┐                                           │
  │       ▼                    ▼                                           │
  │  fake_model.py         tools.py                                        │
  │  make_fake_model()     5 fake tools + TOOLS dictionary                 │
  │  plays back a script   data in Python: FAQ, PRODUCTS, LEADS, TICKETS   │
  │                                                                        │
  └────────────────────────────────────────────────────────────────────────┘
   No Azure. No internet. No real model. Same result every run.
```

Later sections change only the **inside** of one function in `tools.py`, or add a real model next to
`fake_model.py`. `agent.py` does not change.

## Sample run

The demo runs the "broken zip" chat from lesson 2:

> Customer: "My Summit jacket's zip broke after a week. Can I return it?"
> Agent calls: `lookup_item` with `{"sku": "JKT-204"}`
> Tool result: `{"name": "Summit Jacket", "price": 189, "warranty_years": 2}`
> Agent calls: `search_knowledge_base` with `{"query": "return policy"}`
> Tool result: `["Returns are accepted within 60 days of delivery."]`
> Agent calls: `create_complaint_ticket` with `{"order_id": "O-77", "problem": "broken zip"}`
> Tool result: `"T-1001"`
> Agent: "Sorry about the zip. I opened ticket T-1001. You can return it within 60 days, and the Summit Jacket
> also has a 2-year warranty."

The demo prints each round like this, so you can watch the loop work.

## Must do

**The package**

- [ ] `projects/shop_agent/` is a uv workspace package named `shop-agent` (import name `shop_agent`).
      It is listed in the root `pyproject.toml` (workspace `members` and `dependencies`), so `uv run pytest`
      at the repo root finds it.
- [ ] It uses only the Python standard library. pytest is already a root dev tool.

**The five fake tools** (`tools.py`) — same names, inputs and outputs as lesson 2

| Tool | Input | Output | Fake behaviour |
|---|---|---|---|
| `search_knowledge_base` | `query: str` | `list[str]` of FAQ lines | keeps FAQ lines whose keyword is in the query (case ignored) |
| `search_catalogue` | `query: str` | `list[dict]` of products | keeps products whose name contains any word of the query |
| `lookup_item` | `sku: str` | product `dict`, or `None` | reads `PRODUCTS` by SKU |
| `add_lead` | `name: str`, `interest: str` | `"Lead saved."` | appends to `LEADS` |
| `create_complaint_ticket` | `order_id: str`, `problem: str` | ticket id, e.g. `"T-1001"` | appends to `TICKETS`; ids count up: T-1001, T-1002, ... |

- [ ] `TOOLS` is a dictionary from each tool's name to its function. The loop finds tools only through it.
- [ ] The data (`FAQ`, `PRODUCTS`) is the lesson 2 data: 3 FAQ lines and 3 products (JKT-204, TNT-101, BTS-330).

**The model and the loop**

- [ ] A model is **any function** that takes `messages` (a list of dicts) and returns one reply:
      `{"text": "..."}` for a final answer, or `{"tool": "<name>", "args": {...}}` for a tool request.
- [ ] `make_fake_model(script)` returns a model that hands out the script's replies in order, one per call.
- [ ] `run_agent(model, user_message, max_steps=5)`:
  - starts `messages` with the customer's message;
  - on a text reply, returns the text;
  - on a tool request, runs the tool, then adds two messages: the request (`role: "assistant"`) and the
    result (`role: "tool"`, with the tool's name and the result), and asks the model again;
  - after `max_steps` rounds with no final answer, returns `"Sorry, I got stuck."`.

**The demo**

- [ ] `uv run python -m shop_agent.demo` prints the sample run above (each tool request, each result, the final
      answer, and the saved tickets).

**Tests** (`projects/shop_agent/tests/`) — all use fakes; none needs Azure, internet or a key

- [ ] `lookup_item("JKT-204")` returns the Summit Jacket. `lookup_item("XXX-000")` returns `None`.
- [ ] `search_knowledge_base("what is your return policy?")` returns the returns line.
      A question with no keyword returns `[]`.
- [ ] `search_catalogue("warm jacket")` returns the Summit Jacket only.
- [ ] `add_lead` returns `"Lead saved."` and the lead is in `LEADS`.
- [ ] Two calls to `create_complaint_ticket` return `T-1001`, then `T-1002`.
- [ ] Each test starts with empty `LEADS` and `TICKETS` (a pytest fixture clears them), so tests don't affect each other.
- [ ] `run_agent` with a model that answers text at once returns that text and calls no tool.
- [ ] The "broken zip" script returns the final answer, and `TICKETS` holds one ticket for order O-77.
- [ ] The model **sees each tool result**: in the round after a tool runs, the last message it gets has
      `role: "tool"` and that tool's result.
- [ ] A model that asks for tools forever gets `"Sorry, I got stuck."` after `max_steps` rounds.

## Nice to have

- [ ] None. We keep this spec small on purpose.

## Not in this version (out of scope)

- A real AI model, tool descriptions (the JSON "schemas" a real model needs), and the `openai` library.
  These come in a later spec.
- Handling a model that asks for a tool that doesn't exist, or gives wrong inputs. Today that raises a Python
  error, and the test run shows it. We add handling when the real model arrives (see Concerns).
- Several tool requests in one reply.
- A web API (FastAPI comes in section 15), logging, retries, a config file, a `.env`.
- Any Azure service.

## Parts we will use

| Part | Choice | Why |
|---|---|---|
| Azure service | None | This spec is local only (intent: $0) |
| Local version (Docker) | None | Data lives in Python lists and a dictionary |
| Python SDK / library | Standard library only; pytest for tests | Smallest code a beginner can read in one go |
| Sign-in | None | Nothing to sign in to yet |

## Cost

**$0.** Everything runs on your computer. Nothing is created in Azure, so nothing has to be deleted.

## What the docs say

There is no Azure service in this spec. These links are for the later real-model spec, so our small reply
shape stays easy to convert:

- [Function calling with Azure OpenAI](https://learn.microsoft.com/azure/ai-foundry/openai/how-to/function-calling)
  — The model never runs a function. It returns `tool_calls`, and **our code** runs them and sends the results
  back. That is the same idea as our loop.
- Same page — One reply can hold **several** tool calls (parallel function calls). Each one has an `id`, and each
  result message must carry that `tool_call_id`.
- [Azure OpenAI REST reference](https://learn.microsoft.com/azure/ai-foundry/openai/reference-preview#components)
  — Tool inputs arrive as a **JSON string**. "The model does not always generate valid JSON, and may hallucinate
  parameters". So validate them before calling the function.

## Concerns

- **The real model's reply looks different from ours.** Azure OpenAI returns `tool_calls` with JSON-string
  inputs, maybe several at once. Plan: in the real-model spec, a small adapter turns that reply into our
  `{"tool", "args"}` shape. Running several tools in one reply may need a small change to the loop then.
  We accept that, to keep today's loop simple.
- **Bad tool requests crash the loop.** This is fine with a fake model, because we write its script.
  It will not be fine with a real model. This is written down here so we don't forget it.
- **Global lists (`LEADS`, `TICKETS`).** They are simple, but they keep their data between calls in the same
  Python run. The test fixture clears them. In real sections they become Service Bus messages, so this goes away.
