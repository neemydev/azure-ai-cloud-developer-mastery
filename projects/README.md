# Projects

One app: `shop_agent/`, the RAG support agent for **Pine & Peak Outfitters** (a made-up outdoor gear store).
It is a small Python package in the uv workspace. The folder is created by the first approved plan
(see `specs/README.md`).

The agent has five tools. They start as fakes (data in memory) and become real Azure services, one per section:

| Tool | Real service | Section |
|---|---|---|
| `search_knowledge_base` | PostgreSQL + pgvector | 5 |
| `lookup_item` | Cosmos DB point read | 7 |
| `search_catalogue` | Cosmos DB vector search | 8 |
| `add_lead` | Service Bus queue → Function | 10, 12 |
| `create_complaint_ticket` | Service Bus topic → Function, Event Grid | 10-12 |

Later parts package it (containers), then secure and trace it. Full map: `progress/course-tracker.md`.
