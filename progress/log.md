# Progress Log

Newest entry at the top. Each entry: what we did, what we learned, what is next.

---

## 2026-12-19 — Lessons 1-3, and the first real code (spec 001)

**Done**
- Lesson 1 (Azure basics) read, with extra depth on managed identity.
- Lesson 2 (the agent skeleton) read.
- New lesson 3: the big picture of Azure. It has 4 own diagrams (layers, Pine & Peak map, one request
  step by step, container app levels), 11 official Microsoft diagrams, and the AWS / Google Cloud mapping.
- Course renumbered to 26 sections (the new section 3 moved the rest down by one).
  Part G added: Bicep, then optional Terraform, after the capstone.
- CLAUDE.md now covers both computers (Windows 11 and the Mac), and has a new lesson learned:
  name each Azure part at its exact level.
- Glossary: 34 terms from lessons 1-3, and a new Networking group.
- Spec 001 `fake-tools`: intent, spec and plan approved. Built the `shop_agent` package: 5 fake tools,
  fake model, agent loop, demo. Tests written first (they failed), then 10 passed (55 in the whole repo).
  Plan status: **Tested**.
- Sections 2 and 3 ticked ✅. Section 1 stays 🟨 until a subscription with a budget works.
- No Azure resources were created, so there is nothing to delete.

**Learned**
- Every Azure app sits on the same layers: physical, Resource Manager, identity, network, services, observe.
- Control plane = managing a thing (`management.azure.com`). Data plane = using it (the service's own address).
- A private endpoint needs three steps: the endpoint, a private DNS zone linked to the VNet, and public access off.
- A container app is a **definition**, not one container: it runs as revisions → replicas → containers.
- A "model" is just a function. So a fake model makes tests free and the same every time, and later
  the real model plugs in without changing the loop.

**Next**
- Get a working Azure subscription on the personal account, and set a budget (finishes section 1).
- `/lesson 4`: embeddings and vector search by hand, the first step toward a real `search_knowledge_base`.

---

## 2026-12-02 — Project set up

**Done**
- Created this repo with the same learning setup as `agent-state-machines-mastery`:
  lesson → intent → spec → plan → build → test → log.
- Three hooks, with tests: `protect_env` (keys stay private), `spec_gate` (no code without an approved plan),
  and `azure_cost_guard` (only the user runs Azure commands that create, change or delete resources).
- Researched exam AI-200 and wrote a 23-section curriculum in `progress/course-tracker.md`.
  It covers every bullet in the study guide and links each section to its Microsoft Learn module.
- Chose the project: a RAG support agent for **Pine & Peak Outfitters** (made-up outdoor gear store),
  in one package `projects/shop_agent/`. Five tools: `search_knowledge_base`, `search_catalogue`,
  `lookup_item`, `add_lead`, `create_complaint_ticket`. They start as fakes, then each becomes an Azure service.

**Learned**
- AI-200 is about the back-end of AI apps, not about AI models: containers, vector databases,
  messaging, Functions, secrets and tracing. Python is the language.
- The biggest exam area is AI data (25–30%): Cosmos DB, PostgreSQL with pgvector, and Redis.

**Next**
- Install the Azure CLI and Functions Core Tools. Check that an Azure subscription works (`az login`).
- Choose the model and embeddings provider (Azure OpenAI in Foundry, or OpenAI).
- `/lesson 1` — Azure basics. Then `/lesson 2` — the agent skeleton with fake tools.
