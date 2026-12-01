# Course Tracker — AI-200: Developing AI Cloud Solutions on Azure

Our own curriculum for the **Microsoft Certified: Azure AI Cloud Developer Associate** cert (exam **AI-200**).
It covers every skill in the official study guide, in an order that builds one app step by step.

Status: ⬜ not started · 🟨 in progress · ✅ done

## The exam in short

| Fact | Value |
|---|---|
| Exam | AI-200 — Developing AI Cloud Solutions on Azure |
| Length and pass mark | 120 minutes · 700 out of 1000 |
| Language used | Python (the study guide lists "Python programming") |
| Renewal | Every year, with a free online assessment on Microsoft Learn |

Official links:
- Cert page: https://learn.microsoft.com/en-us/credentials/certifications/azure-ai-cloud-developer-associate/
- Study guide (the list of skills): https://aka.ms/AI200-StudyGuide
- Official course AI-200T00 (9 learning paths, 28 modules): https://learn.microsoft.com/en-us/training/courses/ai-200t00
- Free practice assessment: http://aka.ms/AI200-PA
- Exam sandbox (try the exam screens): https://go.microsoft.com/fwlink/?linkid=2226877

Not confirmed by Microsoft (checked 2026-12-02): whether AI-200 officially replaces AZ-204,
and whether the exam is still in beta. Check the cert page before you book.

## The four exam areas → our four projects

| Exam area (weight) | Our project | Parts |
|---|---|---|
| Develop AI solutions with Azure data services (25–30%) | `projects/ai_data/` | B |
| Connect to and consume Azure services (20–25%) | `projects/events_functions/` | C |
| Develop containerized solutions (20–25%) | `projects/containers/` | D |
| Secure, monitor, and troubleshoot (20–25%) | `projects/secure_observe/` | E + F |

**Why this order and not the exam's order:** the exam starts with containers.
But you need an app before you can put it in a container. So we build the data part first
(the AI heart of the app), then the events, then we package and ship it, then secure and watch it.

## The running example: Leaf & Kettle tea finder

A made-up tea shop. One small back-end grows through all four projects:

```text
Customer types:  "something smoky for a cold evening"
   │
   ▼
tea-api  ──embedding──►  vector search (PostgreSQL pgvector / Cosmos DB)  ──►  "Lapsang Souchong"
   │                         ▲
   │ cache answers           │ re-embed when a tea changes (Cosmos change feed / Event Grid)
   ▼                         │
Redis                    Function  ◄── order queue (Service Bus)
   
All of it: in containers (ACR → App Service / Container Apps / AKS),
secrets in Key Vault, settings in App Configuration, traces in Application Insights (KQL).
```

## Cost rule

**Local first, then Azure.** Each section runs first on your PC in Docker (free).
Then one short deploy to real Azure, and you delete the resource group the same day.
The `azure_cost_guard` hook makes sure only you run commands that create or delete Azure resources.

---

## Part A — Azure basics (setup, no project yet)

| # | Section | Microsoft Learn | Status |
|---|---|---|---|
| 1 | Azure basics: subscription, resource group, region, `az` CLI, a cost budget, how to delete everything. Signing in from Python with `DefaultAzureCredential` and managed identity (idea only). | — | ⬜ |

## Part B — AI data (`ai_data`) · exam area 25–30%

| # | Section | Microsoft Learn | Status |
|---|---|---|---|
| 2 | Embeddings and vector search **by hand**: 5 teas, a list of numbers each, cosine similarity in plain Python | — | ⬜ |
| 3 | PostgreSQL: connect with Python, design the `teas` table, pick data types, run queries (Docker, then Azure Flexible Server) | [Build and query](https://learn.microsoft.com/en-us/training/modules/build-query-azure-database-postgresql/) | ⬜ |
| 4 | pgvector: store embeddings, similarity search, RAG with a metadata filter (`WHERE type = 'black'`) | [Vector search](https://learn.microsoft.com/en-us/training/modules/implement-vector-search-azure-database-postgresql/) | ⬜ |
| 5 | Tune pgvector: HNSW and IVFFlat indexes, compute, memory and storage, connection pooling | [Optimize vector search](https://learn.microsoft.com/en-us/training/modules/optimize-vector-search-azure-database-postgresql/) | ⬜ |
| 6 | Cosmos DB for NoSQL: SDK, items, partition keys, queries, Request Units (RUs), indexing policies, consistency levels | [Build queries](https://learn.microsoft.com/en-us/training/modules/build-query-azure-cosmos-db/) · [Optimize](https://learn.microsoft.com/en-us/training/modules/optimize-query-performance-azure-cosmos-db/) | ⬜ |
| 7 | Cosmos DB vector search, and the change feed processor (react when a tea is added or changed) | [Vector search](https://learn.microsoft.com/en-us/training/modules/implement-vector-search-azure-cosmos-db/) | ⬜ |
| 8 | Azure Managed Redis: cache, expiry (TTL), invalidation, and a vector index | [Data operations](https://learn.microsoft.com/en-us/training/modules/implement-data-operations-azure-managed-redis/) · [Vector storage](https://learn.microsoft.com/en-us/training/modules/implement-vector-storage-azure-managed-redis/) | ⬜ |

Exam skills covered: every bullet under "Develop AI solutions by using Azure data management services".
Course extra (not in the skills list): Redis event messaging.

## Part C — Events and Functions (`events_functions`) · exam area 20–25%

| # | Section | Microsoft Learn | Status |
|---|---|---|---|
| 9 | Service Bus: queues, topics and subscriptions, the dead-letter queue | [Service Bus](https://learn.microsoft.com/en-us/training/modules/queue-process-operations-service-bus/) | ⬜ |
| 10 | Event Grid: custom events, filters, retries | [Event Grid](https://learn.microsoft.com/en-us/training/modules/event-driven-workflows-event-grid/) | ⬜ |
| 11 | Azure Functions: a serverless API, triggers and bindings, configure and deploy a function app | [Functions](https://learn.microsoft.com/en-us/training/modules/build-backends-azure-functions/) | ⬜ |
| 12 | Course extras (optional): Durable Functions and Web PubSub | [Durable](https://learn.microsoft.com/en-us/training/modules/orchestrate-durable-functions/) · [Web PubSub](https://learn.microsoft.com/en-us/training/modules/real-time-ai-web-pubsub/) | ⬜ |

## Part D — Containers (`containers`) · exam area 20–25%

| # | Section | Microsoft Learn | Status |
|---|---|---|---|
| 13 | Docker by hand, then Azure Container Registry: build, store, tag (version) images, and ACR Tasks | [ACR](https://learn.microsoft.com/en-us/training/modules/store-manage-containers-azure-container-registry/) | ⬜ |
| 14 | App Service for containers: environment variables and secrets | [App Service](https://learn.microsoft.com/en-us/training/modules/deploy-containers-azure-app-service/) | ⬜ |
| 15 | Container Apps: environments, revisions, KEDA scaling (scale on queue length) | [Deploy](https://learn.microsoft.com/en-us/training/modules/deploy-containers-azure-container-apps/) · [Manage](https://learn.microsoft.com/en-us/training/modules/manage-containers-azure-container-apps/) · [Scale](https://learn.microsoft.com/en-us/training/modules/scale-containers-azure-container-apps/) | ⬜ |
| 16 | AKS: deploy with manifest files, then troubleshoot with logs, events and connectivity checks (AKS and Container Apps) | [Deploy](https://learn.microsoft.com/en-us/training/modules/deploy-apps-azure-kubernetes-service/) · [Configure](https://learn.microsoft.com/en-us/training/modules/configure-apps-azure-kubernetes-service/) · [Monitor](https://learn.microsoft.com/en-us/training/modules/monitor-apps-azure-kubernetes-service/) | ⬜ |

Course extras (not in the skills list): App Service sidecars, Container Apps dynamic sessions.

## Part E — Secure and observe (`secure_observe`) · exam area 20–25%

| # | Section | Microsoft Learn | Status |
|---|---|---|---|
| 17 | Key Vault: store and read secrets from Python, rotation, managed identity | [Key Vault](https://learn.microsoft.com/en-us/training/modules/manage-app-secrets-key-vault/) | ⬜ |
| 18 | App Configuration: settings, labels, refresh, Key Vault references | [App Configuration](https://learn.microsoft.com/en-us/training/modules/manage-app-settings-app-config/) | ⬜ |
| 19 | OpenTelemetry: trace one request across the API, the queue and the function (Application Insights) | [OpenTelemetry](https://learn.microsoft.com/en-us/training/modules/instrument-app-opentelemetry/) | ⬜ |
| 20 | KQL: write queries over logs and metrics | [Logs and metrics](https://learn.microsoft.com/en-us/training/modules/analyze-telemetry-logs-metrics/) | ⬜ |

## Part F — Capstone and exam

| # | Section | Microsoft Learn | Status |
|---|---|---|---|
| 21 | Capstone: the full Leaf & Kettle tea finder, deployed end to end, then deleted | — | ⬜ |
| 22 | Exam prep: practice assessment, exam sandbox, fix weak areas, book the exam | [Practice assessment](http://aka.ms/AI200-PA) | ⬜ |
