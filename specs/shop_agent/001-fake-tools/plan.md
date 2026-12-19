# Plan: fake-tools (shop_agent/001)

**Status:** Tested
**Date:** 2026-12-19
**Project:** shop_agent
**Built from:** [spec.md](spec.md) (Approved)

## Context

The repo has no real code yet: `projects/` only holds a README, and the root `pyproject.toml` has an empty
uv workspace. Lesson 2's agent was a scratch script. This plan turns it into the first real package,
`shop_agent`. It has five fake tools, a fake model, the agent loop, a demo and tests. Everything runs
locally for $0. Later sections swap one fake tool at a time for an Azure service, without touching the loop.

## Files that change

| File                                                 | New or changed | What it does                                                                                                                                                                                     |
| ---------------------------------------------------- | -------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| `pyproject.toml` (root)                            | changed        | Adds `projects/shop_agent` to the workspace `members`, adds `shop-agent` to `dependencies`, and adds `[tool.uv.sources] shop-agent = { workspace = true }` so `uv run` can import it |
| `projects/shop_agent/pyproject.toml`               | new            | The package: name `shop-agent`, Python ≥ 3.13, **no dependencies**, build backend `uv_build`                                                                                          |
| `projects/shop_agent/src/shop_agent/__init__.py`   | new            | Marks the folder as a package (one comment line)                                                                                                                                                 |
| `projects/shop_agent/src/shop_agent/tools.py`      | new            | `FAQ`, `PRODUCTS`, `LEADS`, `TICKETS`, the 5 fake tools, the `TOOLS` dictionary (lesson 2 code)                                                                                        |
| `projects/shop_agent/src/shop_agent/fake_model.py` | new            | `make_fake_model(script)`: plays back the script, one reply per call                                                                                                                           |
| `projects/shop_agent/src/shop_agent/agent.py`      | new            | `run_agent(model, user_message, max_steps=5)`: the loop                                                                                                                                        |
| `projects/shop_agent/src/shop_agent/demo.py`       | new            | The "broken zip" chat, printed round by round. Run: `uv run python -m shop_agent.demo`                                                                                                         |
| `projects/shop_agent/tests/conftest.py`            | new            | A fixture that empties `LEADS` and `TICKETS` before every test                                                                                                                               |
| `projects/shop_agent/tests/test_tools.py`          | new            | 5 tests, one per tool                                                                                                                                                                            |
| `projects/shop_agent/tests/test_agent.py`          | new            | 5 tests for the loop                                                                                                                                                                             |
| `uv.lock`                                          | changed by uv  | uv adds the new package automatically. We never edit it by hand                                                                                                                                  |

`src/shop_agent/` is the standard layout `uv init --package` makes. The code lives under `src/`, so tests import
the installed package, not loose files.

## Order of work

1. **Package skeleton.** Write both `pyproject.toml` changes and an empty `__init__.py`.
   Run `uv sync` and check that `uv run python -c "import shop_agent"` works.
2. **Tests first.** Write `conftest.py`, `test_tools.py` and `test_agent.py`.
   Run `uv run pytest projects/shop_agent` and **show them fail**, because `tools.py`, `fake_model.py` and
   `agent.py` don't exist yet.
3. **`tools.py`.** Run the tests: the 5 tool tests pass, and the agent tests still fail.
4. **`fake_model.py` + `agent.py`.** Run the tests: all 10 pass.
5. **`demo.py`.** Run `uv run python -m shop_agent.demo` and compare with the spec's sample run.
6. **Whole repo.** Run `uv run pytest` at the root, so the hook tests in `tests/test_hooks.py` still pass too.
7. Paste the real output under "After building" and set Status to `Built`.

Each file is explained like a lesson as it is written, line by line.

## Risks

- **uv can't find or build the package.** The usual cause is a wrong build backend or a missing workspace
  source. Step 1 checks the import before any test is written.
- **Two test folders named `tests/`** (root and package). pytest handles this as long as no two test files share
  a name. `test_hooks.py`, `test_tools.py` and `test_agent.py` are all different.
- **Global lists keep data between tests.** The `conftest.py` fixture clears them, so test order doesn't matter.
- **The demo and a test both make ticket `T-1001`.** That is fine: they run in separate Python processes.

## Proof (how we know it works)

- Command: `uv run pytest projects/shop_agent -v`. Then `uv run pytest` for the whole repo.
- Tests (fakes only, so they are free and give the same result every time):
  - [ ] `lookup_item("JKT-204")` gives the Summit Jacket; `lookup_item("XXX-000")` gives `None`
  - [ ] `search_knowledge_base("what is your return policy?")` gives the returns line; `"hello"` gives `[]`
  - [ ] `search_catalogue("warm jacket")` gives only the Summit Jacket
  - [ ] `add_lead("Ana", "tents")` gives `"Lead saved."` and the lead is in `LEADS`
  - [ ] two tickets in a row get `T-1001`, then `T-1002`
  - [ ] a model that answers text at once: `run_agent` returns that text, no tool runs
  - [ ] the "broken zip" script: the final answer is returned; `TICKETS` holds one ticket for `O-77`
  - [ ] after a tool runs, the next `messages` the model sees ends with `role: "tool"` and that result
  - [ ] a model that asks for tools forever: `"Sorry, I got stuck."` after 5 rounds
  - [ ] `max_steps=2` stops after 2 rounds (the limit is really used, not fixed at 5)
- Manual check: `uv run python -m shop_agent.demo` prints the zip chat from the spec and one saved ticket.

## Azure steps (the user runs these)

None. This spec is local only ($0). Nothing is created in Azure, so nothing needs deleting.

## After building (filled in at the end)

- Tests first, before the code existed (step 2), they failed as expected:

  ```text
  ImportError while loading conftest '.../projects/shop_agent/tests/conftest.py'.
  E   ModuleNotFoundError: No module named 'shop_agent.tools'
  ```

- Test output, `uv run pytest projects/shop_agent -v` (2026-12-19, Mac):

  ```text
  collecting ... collected 10 items

  projects/shop_agent/tests/test_agent.py::test_plain_text_reply_is_returned_at_once PASSED [ 10%]
  projects/shop_agent/tests/test_agent.py::test_broken_zip_chat_uses_three_tools_and_saves_a_ticket PASSED [ 20%]
  projects/shop_agent/tests/test_agent.py::test_the_model_sees_each_tool_result PASSED [ 30%]
  projects/shop_agent/tests/test_agent.py::test_a_model_that_never_stops_gets_stuck_after_five_rounds PASSED [ 40%]
  projects/shop_agent/tests/test_agent.py::test_max_steps_sets_the_limit PASSED [ 50%]
  projects/shop_agent/tests/test_tools.py::test_lookup_item_finds_a_product_by_sku PASSED [ 60%]
  projects/shop_agent/tests/test_tools.py::test_search_knowledge_base_finds_the_matching_faq_line PASSED [ 70%]
  projects/shop_agent/tests/test_tools.py::test_search_catalogue_finds_products_by_a_word_in_the_name PASSED [ 80%]
  projects/shop_agent/tests/test_tools.py::test_add_lead_saves_the_lead PASSED [ 90%]
  projects/shop_agent/tests/test_tools.py::test_ticket_ids_count_up PASSED [100%]

  ============================== 10 passed in 0.04s ==============================
  ```

- Whole repo, `uv run pytest`: `55 passed in 3.11s` (our 10 + the 45 hook tests).
- Demo, `uv run python -m shop_agent.demo`:

  ```text
  Customer: My Summit jacket's zip broke after a week. Can I return it?
    model asks for: lookup_item({'sku': 'JKT-204'})
    tool returned:  {'name': 'Summit Jacket', 'price': 189, 'warranty_years': 2}
    model asks for: search_knowledge_base({'query': 'return policy'})
    tool returned:  ['Returns are accepted within 60 days of delivery.']
    model asks for: create_complaint_ticket({'order_id': 'O-77', 'problem': 'broken zip'})
    tool returned:  T-1001
  Agent: Sorry about the zip. I opened ticket T-1001. You can return it within 60 days, and the Summit Jacket also has a 2-year warranty.
  Tickets saved: [{'id': 'T-1001', 'order_id': 'O-77', 'problem': 'broken zip'}]
  ```

- What we changed from the plan, and why: one small addition. `demo.py` has a `watch(model)` helper that
  wraps the model and prints each tool request and result. The loop itself prints nothing (it shouldn't),
  so the demo watches from the outside. This works because a model is just a function. `agent.py` is unchanged.
