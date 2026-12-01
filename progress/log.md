# Progress Log

Newest entry at the top. Each entry: what we did, what we learned, what is next.

---

## 2026-12-02 — Project set up

**Done**
- Created this repo with the same learning setup as `agent-state-machines-mastery`:
  lesson → intent → spec → plan → build → test → log.
- Three hooks, with tests: `protect_env` (keys stay private), `spec_gate` (no code without an approved plan),
  and `azure_cost_guard` (only the user runs Azure commands that create, change or delete resources).
- Researched exam AI-200 and wrote a 22-section curriculum in `progress/course-tracker.md`.
  It covers every bullet in the study guide and links each section to its Microsoft Learn module.

**Learned**
- AI-200 is about the back-end of AI apps, not about AI models: containers, vector databases,
  messaging, Functions, secrets and tracing. Python is the language.
- The biggest exam area is AI data (25–30%): Cosmos DB, PostgreSQL with pgvector, and Redis.

**Next**
- Install the Azure CLI and Functions Core Tools. Check that an Azure subscription works (`az login`).
- Choose the embeddings provider (Azure OpenAI in Foundry, OpenAI, or a small local model).
- `/lesson 1` — Azure basics.
