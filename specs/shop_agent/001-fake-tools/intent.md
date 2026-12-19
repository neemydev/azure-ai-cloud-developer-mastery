# Intent: fake-tools

**Status:** Approved  <!-- Draft → Approved -->
**Author:** neemydev
**Date:** 2026-12-19
**Lesson:** [lessons/02-agent-skeleton.md](../../../lessons/02-agent-skeleton.md)
**Exam skill:** None directly. The exam does not test agent code. This is the base that every later
Azure section plugs into (sections 6, 8, 9, 11-13 each swap one fake tool for a real service).

> Stage 1 — PLAN. Written in the user's own words. No technical design here.

## Problem

Lesson 2's demo was one script in a scratch folder. There is no real code in the project yet. I can't run
the agent from the repo, and I can't test it. I also want to see the agent loop working before any
Azure service is added.

## What I want (the outcome)

I run one command from the repo. I see a fake customer chat: someone asks about the JKT-204 jacket and the
return policy. The agent uses the fake tools (`lookup_item`, `search_knowledge_base`, ...) and answers.
I also run `uv run pytest`, and the tests pass with no Azure, no internet and no real model.

All five tools exist as fakes: `search_knowledge_base`, `search_catalogue`, `lookup_item`, `add_lead`,
`create_complaint_ticket`. The real AI model comes later, not in this spec.

## What I want to learn

- How the agent loop works in real project code, not a demo.
- How to keep each tool behind a small interface, so later I can swap a fake for an Azure service
  without changing the loop.
- How to test with fakes (a fake model and fake data), so tests are free and give the same result every time.
- How a uv workspace package and pytest fit together.

## Limits (constraints)

- **Local only, $0.** No Azure, no internet, no real model in this spec.
- **Plain Python 3.13 with uv.** Only the standard library, plus pytest for the tests.
- **No agent frameworks** (like LangChain or Semantic Kernel). The loop stays our own small, plain function.
- **Small and simple.** A beginner should understand each file in one read.
- **Model provider, decided now, used later:** Azure OpenAI in Microsoft Foundry, for both the chat model
  and the embeddings model. Nothing is set up for it in this spec.

## Open questions

- None for now. The spec (stage 2) decides the details: file names, how the fake model is scripted,
  and which tests prove each tool and the loop.
