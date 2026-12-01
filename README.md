<div align="center">

# Azure AI Cloud Developer Mastery

**Learning to build the back-end of AI apps on Azure — vector search, events, containers,
secrets and tracing — on the way to exam AI-200.**

[![Python 3.13](https://img.shields.io/badge/Python-3.13-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![Azure](https://img.shields.io/badge/Azure-AI--200-0078D4?logo=microsoftazure&logoColor=white)](https://learn.microsoft.com/en-us/credentials/certifications/azure-ai-cloud-developer-associate/)
[![Docker](https://img.shields.io/badge/Docker-local%20first-2496ED?logo=docker&logoColor=white)](https://www.docker.com/)
[![uv](https://img.shields.io/badge/uv-package%20manager-DE5FE9)](https://docs.astral.sh/uv/)
[![Tests](https://img.shields.io/badge/tests-pytest-0A9EDC?logo=pytest&logoColor=white)](tests/)

[Projects](#-the-four-projects) ·
[The app](#-the-app-leaf--kettle-tea-finder) ·
[Quick start](#-quick-start) ·
[How this repo is built](#-how-this-repo-is-built) ·
[Learning notes](#-learning-notes)

<sub>A personal learning project.</sub>

</div>

---

## 🎯 The four projects

One project per exam area. Each one adds a layer to the same app.

| | Project | What it builds | Exam weight |
|:---:|---|---|:---:|
| 🧠 | `projects/ai_data/` | Vector search with PostgreSQL + pgvector, Cosmos DB and Redis | 25–30% |
| 📨 | `projects/events_functions/` | Service Bus queues, Event Grid events, Azure Functions | 20–25% |
| 📦 | `projects/containers/` | Container Registry, App Service, Container Apps, AKS | 20–25% |
| 🔐 | `projects/secure_observe/` | Key Vault, App Configuration, OpenTelemetry, KQL, capstone | 20–25% |

## 🍵 The app: Leaf & Kettle tea finder

A made-up tea shop. A customer describes a taste, and the back-end finds the closest tea by meaning.

```text
"something smoky for a cold evening"
   → tea-api turns the text into an embedding (a list of numbers)
   → vector search in PostgreSQL / Cosmos DB finds the nearest tea: Lapsang Souchong
   → Redis caches the answer · orders go through Service Bus · a Function processes them
   → runs in containers · secrets in Key Vault · every request traced in Application Insights
```

The full 22-section curriculum, mapped to the exam skills: [`progress/course-tracker.md`](progress/course-tracker.md).
New to these words? See the [glossary](GLOSSARY.md).

## 🚀 Quick start

You need:
- **Python 3.13** and **[uv](https://docs.astral.sh/uv/)**
- **[Docker Desktop](https://www.docker.com/products/docker-desktop/)** — every service runs locally first
- **[Azure CLI](https://learn.microsoft.com/cli/azure/install-azure-cli)** (`az`) and an Azure subscription — for the Azure steps
- **[Azure Functions Core Tools](https://learn.microsoft.com/azure/azure-functions/functions-run-local)** (`func`) — from Part C

```bash
git clone https://github.com/neemydev/azure-ai-cloud-developer-mastery
cd azure-ai-cloud-developer-mastery

cp .env.example .env      # then fill in your own values
uv sync                   # install dependencies
uv run pytest             # run the tests
```

> **Cost:** everything runs in Docker first, for free. Each Azure step ends with
> `az group delete --name rg-leaf-kettle`, so nothing keeps running and costing money.

## 🛠️ How this repo is built

Every feature is learned, then planned, then coded, following Anthropic's
[AI-native SDLC playbook](https://claude.com/resources/articles/the-ai-native-sdlc-playbook).
Each step writes a file, and each file is approved before the next step starts.

```text
lesson  →  intent.md  →  spec.md  →  plan.md  →  build  →  tested
 learn      what/why     behavior    files+proof   code     proof in plan.md
```

```text
.
├── projects/            # the four projects, one per exam area
├── lessons/             # one lesson note per curriculum section
├── specs/               # intent → spec → plan for every feature
├── tests/               # repo-level tests (the hooks)
├── progress/            # learning diary and curriculum tracker
└── GLOSSARY.md          # every key term, in 2-3 simple lines
```

## 📚 Learning notes

| | |
|---|---|
| 📘 Curriculum | [`progress/course-tracker.md`](progress/course-tracker.md) |
| 📝 Lesson notes | [`lessons/`](lessons/) |
| 📖 Glossary | [`GLOSSARY.md`](GLOSSARY.md) |
| 📅 Learning diary | [`progress/log.md`](progress/log.md) |
| 🎓 Exam | [Study guide](https://aka.ms/AI200-StudyGuide) · [Course AI-200T00](https://learn.microsoft.com/en-us/training/courses/ai-200t00) · [Practice assessment](http://aka.ms/AI200-PA) |
| 🧪 How we work | [AI-native SDLC playbook](https://academy.claude.com/courses/ai-native-sdlc-playbook) |

---

<div align="center">
<sub>Built while learning, by <a href="https://github.com/neemydev">neemydev</a>.</sub>
</div>
