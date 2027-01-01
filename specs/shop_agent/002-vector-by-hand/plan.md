# Plan: vector-by-hand (shop_agent/002)

**Status:** Built  <!-- Draft → Approved → Built → Tested -->
**Date:** 2026-12-19
**Project:** shop_agent
**Built from:** lesson [04-embeddings-by-hand.md](../../../lessons/04-embeddings-by-hand.md). This is a small
section, so it has only this plan (see `specs/README.md`).

## Context

`search_knowledge_base` in [tools.py](../../../projects/shop_agent/src/shop_agent/tools.py) still searches
by **keyword**. Lesson 4 showed that it finds nothing for "Can I send my boots back?". This plan moves the lesson 4
code into the package. `search_knowledge_base` then searches by **meaning** (cosine similarity over vectors),
using a **fake embedding function** with the lesson's hand-made vectors.

The tool keeps the same name, input (`query: str`) and output (`list[str]`), so `agent.py` does not change.
In section 6, pgvector and a real embedding model replace the inside again.

## How the fake embedding works (the one design choice)

The fake embedding is a **lookup table**: text → the hand-made vector from lesson 4. It knows the 6 FAQ chunks
and a few questions. This is the same idea as the fake model, which plays back a script.

- The FAQ chunks get their vectors **once**, when the module loads. This is the "indexing" step from lesson 4.
- A question gets its vector from the **same** fake function. This follows the lesson 4 rule: one model for both.
- A text that is not in the table raises a `KeyError` that names the text. That's fine: today every query comes
  from a fake script we write. A real embedding model (section 6) accepts any text.

## Files that change

| File                                                      | New or changed | What it does                                                                                                                                                                    |
| --------------------------------------------------------- | -------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `projects/shop_agent/src/shop_agent/vectors.py`         | new            | `dot`, `length`, `cosine_similarity`, `vector_search(query_vector, items, top_k=2)`: the lesson 4 code                                                                  |
| `projects/shop_agent/src/shop_agent/fake_embeddings.py` | new            | `FAKE_VECTORS` (6 chunks + 4 questions → 4-number vectors) and `fake_embed(text)`                                                                                          |
| `projects/shop_agent/src/shop_agent/tools.py`           | changed        | `FAQ` becomes the 6 lesson 4 chunks. `KB` holds each chunk with its vector. `search_knowledge_base` returns the text of the top 2 chunks. The other 4 tools stay the same |
| `projects/shop_agent/tests/test_vectors.py`             | new            | Cosine similarity and vector search on their own                                                                                                                                |
| `projects/shop_agent/tests/test_tools.py`               | changed        | The old keyword test is replaced by meaning tests (the 3 questions keyword search failed)                                                                                       |

`agent.py`, `fake_model.py`, `demo.py` and `test_agent.py` **don't change**. The demo's tool result changes from one
FAQ line to two (top 2), and that is expected.

The 4 known questions in the fake table:

- "Can I send my boots back?" → `[0.9, 0.3, 0.1, 0.0]`
- "How much does delivery cost?" → `[0.0, 0.7, 0.0, 0.7]`
- "My zip broke. Will you fix it?" → `[0.2, 0.0, 0.8, 0.4]`
- "return policy" → `[1.0, 0.0, 0.0, 0.0]`. The demo and the agent test already send this query.

## Order of work

1. **Tests first.** Write `test_vectors.py`, and change the knowledge-base test in `test_tools.py`.
   Run `uv run pytest projects/shop_agent` and **show them fail**: `vectors` doesn't exist yet, and the
   keyword search returns `[]` for the new questions.
2. **`vectors.py`.** The lesson 4 functions. The vector tests pass.
3. **`fake_embeddings.py` + the `tools.py` change.** All tests pass, including the 5 agent tests that didn't change.
4. **Demo.** Run `uv run python -m shop_agent.demo`: the knowledge-base step now returns 2 lines.
5. **Whole repo.** `uv run pytest`.
6. Paste the real output under "After building" and set Status to `Built`.

Each file is explained like a lesson as it is written.

## Risks

- **Ranking ties or near-ties** could make a test pass for the wrong reason. The tests check the **first** result
  for each question. Lesson 4's run shows clear gaps (0.98 vs 0.57, 0.99 vs 0.77, 0.99 vs 0.91).
- **Floating-point numbers.** `0.1 + 0.2` is not exactly `0.3` in Python. The cosine tests use
  `round(..., 2)` or `pytest.approx`, never `==` on raw floats.
- **A query the fake table doesn't know** raises `KeyError`. Today no script sends one. The error message names
  the text, so the fix is clear: add that text to the table.

## Proof (how we know it works)

- Command: `uv run pytest projects/shop_agent -v`. Then `uv run pytest` for the whole repo.
- Tests (fakes only, so they are free and give the same result every time):
  - [x] `cosine_similarity([3, 4], [4, 3])` ≈ 0.96, `[3, 4]` vs `[-4, 3]` ≈ 0.0, `[3, 4]` vs `[6, 8]` ≈ 1.0
  - [x] `vector_search` returns pairs sorted from the highest score down, and only `top_k` of them
  - [x] "Can I send my boots back?" → first result is "Returns are accepted within 60 days of delivery."
  - [x] "How much does delivery cost?" → first result is "Shipping is free on orders over $100."
  - [x] "My zip broke. Will you fix it?" → first result is "We repair broken zips for free during the warranty."
  - [x] `search_knowledge_base` returns exactly 2 lines (top 2)
  - [x] `fake_embed` of an unknown text raises `KeyError`
  - [x] the 5 agent tests and the other 4 tool tests still pass, unchanged
- Manual check: `uv run python -m shop_agent.demo`. The `search_knowledge_base` step shows 2 FAQ lines, and the
  returns line comes first.

## Azure steps (the user runs these)

None. Local only ($0). Real embeddings and pgvector come in sections 5 and 6.

## After building (filled in at the end)

**Test output** (2026-12-30)

- Before the code (the tests must fail first): `test_vectors.py` stopped with
  `ModuleNotFoundError: No module named 'shop_agent.fake_embeddings'`, and the 3 meaning tests failed because the
  keyword search returned `[]`. The other 9 tests passed.
- After the code:

```text
uv run pytest projects/shop_agent -v   →  17 passed
uv run pytest                          →  70 passed
```

- The demo (`uv run python -m shop_agent.demo`), the changed step:

```text
model asks for: search_knowledge_base({'query': 'return policy'})
tool returned:  ['Returns are accepted within 60 days of delivery.', 'Refunds go back to your card within 5 working days.']
```

**What we changed from the plan, and why:** the code does the same as planned. After the build we added short
comments to each step in the five files, because the user is also learning Python. Only comments changed, no logic.
