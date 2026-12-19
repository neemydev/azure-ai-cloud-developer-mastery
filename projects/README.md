# Projects

One app: `shop_agent/`, the RAG support agent for **Pine & Peak Outfitters** (a made-up outdoor gear store).
It is a small Python package in the uv workspace. The folder is created by the first approved plan
(see `specs/README.md`).

The agent has five tools. They start as fakes (data in memory) and become real Azure services, one per section:

| Tool | Real service | Section |
|---|---|---|
| `search_knowledge_base` | PostgreSQL + pgvector | 6 |
| `lookup_item` | Cosmos DB point read | 8 |
| `search_catalogue` | Cosmos DB vector search | 9 |
| `add_lead` | Service Bus queue → Function | 11, 13 |
| `create_complaint_ticket` | Service Bus topic → Function, Event Grid | 11-13 |

Later parts package it (containers), then secure and trace it. Full map: `progress/course-tracker.md`.
