---
description: Make the build plan in plan mode (stage 3), then build after approval
argument-hint: <project>/<NNN-feature>
---

Work item: $ARGUMENTS  (folder: `specs/$ARGUMENTS/`)

1. Check that `intent.md` and `spec.md` in that folder both say `Approved` (a small section may have only `plan.md`).
   If not, stop and tell the user.
2. Enter plan mode (read-only). Read the spec, the existing code in `projects/<project>/`, and the docs
   (`microsoft-learn` MCP server, and the Microsoft Learn module for this section with its official exercise).
3. Propose the plan using the sections of `specs/_templates/plan.md`: the official exercise, files that change, order of work, risks,
   proof, and Azure steps. Every plan must include tests and the exact test command.
   Prefer tests with fakes or local Docker services. Keep the code small and plain (see CLAUDE.md "Simple code").
4. Explain the plan simply, so the user can question it. Wait for approval.
5. After the user approves: write `specs/$ARGUMENTS/plan.md` with Status `Draft`, and ask the user to change
   the Status line to `Approved` themselves (Claude's safety check blocks Claude from doing it).
   Once it says `Approved`, the spec_gate hook lets code into `projects/<project>/`.
6. Build it, step by step, explaining each part like an instructor. Write the tests first and show them fail.
7. Run the tests. Paste the real output into plan.md under "After building". Set Status to `Built`.
8. Azure steps: give the user the commands one at a time, explain each one and its cost.
   The user runs them (the azure_cost_guard hook blocks Claude). Claude may run read-only checks
   (`az resource list`, `az ... show`). Always finish with the delete command.
9. Set Status to `Tested` only after the user has tried it and is happy. That closes the plan.
10. Never say "done" without showing passing test output.
11. When the plan is `Tested`: give the user a ready-to-copy commit message (we work on `main` for now).
