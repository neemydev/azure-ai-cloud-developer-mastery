---
description: Start new work - write intent.md, then spec.md (stages 1 and 2)
argument-hint: <project> <short idea>
---

The user wants to build: $ARGUMENTS

Project: `shop_agent` (the only one, see CLAUDE.md). Numbers run across the whole course: 001, 002, ...

**Stage 1 - intent.md**
1. Pick the next number inside `specs/<project>/` (001, 002, ...) and a short feature name (lowercase, dashes).
   We work on `main` for now: no branch is needed.
2. Check that the matching lesson exists in `lessons/`. If not, suggest `/lesson` first.
3. Ask the user a few simple questions, one at a time, like an analyst: problem, outcome, what they want to learn,
   limits (local only, or a short Azure deploy too?).
4. Copy `specs/_templates/intent.md` to `specs/<project>/<NNN>-<feature>/intent.md` and fill it in with their words. Status: `Draft`.
5. Show it and ask for approval. Only when they say yes, set Status to `Approved`.

**Stage 2 - spec.md**
6. Research: search the `microsoft-learn` MCP server for the service, its Python SDK, its local Docker
   version (emulator), and its cost. Read the Microsoft Learn module linked in the tracker, and its official exercise.
   Write in the spec what we reuse from the exercise, and what we do differently and why.
7. Copy `specs/_templates/spec.md` and fill it in. Put doc links under "What the docs say".
   Fill in "Cost". Flag anything unclear under "Concerns".
8. Explain it simply. Discuss. Set Status to `Approved` only after the user says yes.

Do NOT write any code. The next step is `/plan <project>/<NNN>-<feature>`.
