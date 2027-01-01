# Specs

Every piece of work gets a spec folder here, written **before** any code.
This follows Anthropic's "AI-native SDLC playbook": each stage writes a small
file, the next stage reads it, and a human approves at each step.

## One project, numbered features

There is one app, `shop_agent`. Each feature gets one numbered folder, in the order we build them:

```text
specs/
  shop_agent/
    001-fake-tools/
      intent.md   Stage 1 - what and why, in your own words
      spec.md     Stage 2 - how it must behave
      plan.md     Stage 3 - which files, what order, how we prove it works
    002-vector-by-hand/
      plan.md     a small section: only a plan
    003-pgvector-search/
```

The folder name matches the code folder: `specs/shop_agent/` goes with `projects/shop_agent/`.
Small sections and small fixes may use a folder with only `plan.md`.

## The steps and the gates

| Step | File | Who writes | Gate (who says yes) |
|---|---|---|---|
| 0. Learn | lessons/NN-topic.md | Claude teaches, saves the note | You understand it |
| 0b. Practise | Microsoft's official exercise (explained in the lesson) | You run it, then delete it | It worked, and the group is gone |
| 1. Plan | intent.md | Claude asks questions, drafts | You approve |
| 2. Design | spec.md | Claude, using the docs | You approve |
| 3. Build plan | plan.md | Claude, in plan mode (read-only) | You approve |
| 4. Build | projects/shop_agent/ | Claude | The hook checks for an open plan |
| 5. Test | test output in plan.md | Claude runs the tests | You check the proof |
| 6. Azure (optional) | commands in plan.md | Claude writes them | You run them, then delete |

Templates are in `_templates/`. Shortcuts: `/lesson` (step 0), `/new-spec` (steps 1-2), `/plan` (step 3 onwards).

## Git

For now, all work happens on `main` (no feature branches).
At the end of each spec, Claude gives you a commit message. You commit and push:

```bash
git add -A
git commit -m "feat(shop_agent/001): ..."
git push
```

If you later want the team flow: one branch per spec, named like its folder
(e.g. `shop_agent/001-fake-tools`), merged to `main` through a Pull Request.

## Status words

- intent.md and spec.md: `Draft` → `Approved`
- plan.md: `Draft` → `Approved` → `Built` → `Tested`

A plan is **open** while it is `Approved` or `Built`. The hook only lets code into
`projects/shop_agent/` while it has an open plan. `Tested` closes it.

Claude may change intent.md and spec.md to `Approved` only after you say yes in the chat.
For **plan.md, you change the Status to `Approved` yourself**: that status opens the code gate,
so a human turns the key (Claude's safety check blocks Claude from doing it).

## Azure steps

Commands that create, change or delete Azure resources go in plan.md under "Azure steps".
Claude writes and explains them. You run them. The `azure_cost_guard` hook blocks Claude from running them.
Every Azure step list ends with the delete command, so nothing keeps costing money.
