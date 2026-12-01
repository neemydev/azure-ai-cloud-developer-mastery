# Azure AI Cloud Developer — Learning Project

This project is for **learning to build the back-end of AI apps on Azure, and passing exam AI-200
(Microsoft Certified: Azure AI Cloud Developer Associate)**.
The user is the learner and learns by doing. Claude is the instructor: explain each idea simply
before using it, explain the code you write, and suggest small "try it yourself" tasks.
The user starts as a beginner in Azure. Never skip a step because it "looks obvious".

## The four projects

Each project matches one exam area. All four grow the same made-up app:
the **Leaf & Kettle tea finder** (a tea shop back-end that finds teas by meaning, with vector search).
Each project has its own folder in `projects/` and its own specs in `specs/`.
The repo is public on GitHub, so keep it clean and secret-free.

| Project | Code | Specs | Curriculum part |
|---|---|---|---|
| AI data | `projects/ai_data/` | `specs/ai_data/` | B: embeddings, PostgreSQL + pgvector, Cosmos DB, Redis (sections 2-8) |
| Events and Functions | `projects/events_functions/` | `specs/events_functions/` | C: Service Bus, Event Grid, Functions (sections 9-12) |
| Containers | `projects/containers/` | `specs/containers/` | D: ACR, App Service, Container Apps, AKS (sections 13-16) |
| Secure and observe | `projects/secure_observe/` | `specs/secure_observe/` | E + F: Key Vault, App Config, OpenTelemetry, KQL, capstone (sections 17-22) |

Section 1 (Azure basics) is setup only, with no project folder.
The full curriculum, exam facts and progress: `progress/course-tracker.md`.

## How we work (from Anthropic's AI-native SDLC playbook)

Every piece of work goes through these steps. Each step writes a file. The user approves each one.

1. **Lesson** → `lessons/NN-<topic>.md` (the idea explained, before any code) — `/lesson`
2. **Intent** → `specs/<project>/NNN-<feature>/intent.md` (what and why, in the user's words) — `/new-spec`
3. **Spec** → `spec.md` in the same folder (how it must behave)
4. **Plan** → `plan.md`, made in **plan mode** (read-only) — `/plan`
5. **Build** → `projects/<project>/` — only while the project has an open plan (Approved or Built)
6. **Test** → run the tests, paste the output into plan.md
7. **Log** → `/log-progress`

Set a status to `Approved` only after the user says yes in the chat. Details: `specs/README.md`.
A small section may use a spec folder with only `plan.md`.

## Rules

- **Simple code.** Write the smallest plain code that shows the idea. A beginner should see the idea
  in one read of one short file. No extras (error mapping, CLI flags, retries, pretty output) unless the
  user asks or something actually breaks. Mention possible hardening in plain words instead.
- **Docs, not memory.** Azure changes fast. Before writing Azure code or commands, check the
  `microsoft-learn` MCP server (Microsoft Learn docs and code samples) and the exam module for that section.
- **By hand first.** Build each idea in plain Python before using the Azure service that does it
  (for example: cosine similarity on a list before pgvector). Then name what the service saved us.
- **Local first, then Azure.** Run each service in Docker on the user's PC first (free). Then one short
  deploy to real Azure. Always end an Azure session with the delete command for the resource group.
- **The user changes Azure, not Claude.** Claude may run read-only `az` commands (`show`, `list`, `query`).
  Commands that create, change, deploy or delete Azure resources are written by Claude, explained
  (what it does, what it costs), and run by the user. The `azure_cost_guard` hook enforces this.
- **Proof before "done".** Run the tests and show the output. A bug fix starts with a failing test.
- **Tests without Azure where possible.** Use fakes (for example, a fake embedding function) and local
  Docker services, so tests are free and give the same result every time.
  Tests that need a real Azure resource or key are skipped (not failed) when it is missing.
- **Git: the user commits, not Claude.** Never run `git commit` or `git push`. At the end of a piece of work,
  give the user a ready-to-copy commit message. Never add `Co-Authored-By` or any Claude/AI attribution.
- **Branches: work on `main` for now.** No feature branches (the user's choice). If the user asks to
  switch to branches, use one branch per spec named like its folder, e.g. `ai_data/001-vector-by-hand`.
- **Secrets.** Never read, print or change `.env`. Code loads it with python-dotenv. New key names go in
  `.env.example` (empty values). Prefer `DefaultAzureCredential` (sign in with `az login`) over keys.
- **No work code here.** This repo is public. Never copy code, names, prompts or data from the user's
  work projects into it. Use made-up examples.

## Glossary

`GLOSSARY.md` — one file, grouped by topic, A-Z inside each group. Each entry: 2-3 simple lines.
Add terms the user asks for. When a new key term comes up, **suggest** adding it (don't add without asking).

## Commands

- Tests (all): `uv run pytest` · one project: `uv run pytest projects/<project>`
- uv workspace: each project is a package listed in the root `pyproject.toml` (`[tool.uv.workspace] members`).
  Add a package to one project: `uv add --package <name> <package>` · root dev tools: `uv add --dev <package>`
- Run a lesson script: `uv run python -m <package>.<module>`
- Local services: `docker compose up -d` (a `docker-compose.yml` is added when the first section needs one)

## Hooks (always on, in `.claude/settings.json`)

- `protect_env.py` — blocks any tool or command that touches `.env`.
- `spec_gate.py` — blocks code in `projects/<project>/` unless `specs/<project>/*/plan.md` is Approved or Built.
- `azure_cost_guard.py` — blocks `az`, `azd` and `func ... publish` commands that create, change, deploy or
  delete Azure resources. Read-only commands are allowed. It does not watch `kubectl`.
- Their tests: `tests/test_hooks.py`.

## Courses and docs

- Our curriculum: `progress/course-tracker.md` — `/lesson <section number or topic>`
- Exam study guide (skills measured): https://aka.ms/AI200-StudyGuide
- Official course AI-200T00: https://learn.microsoft.com/en-us/training/courses/ai-200t00
- Microsoft Learn docs (also through the `microsoft-learn` MCP server): https://learn.microsoft.com/azure
- Anthropic AI-native SDLC playbook: https://academy.claude.com/courses/ai-native-sdlc-playbook

## Setup facts

- Windows 11. Claude Code runs commands in Git Bash. Python 3.13 with `uv` (pinned in `.python-version`).
- Docker Desktop is installed. Azure CLI (`az`) and Azure Functions Core Tools (`func`) must be installed
  by the user (see README "You need").
- Git repo on branch `main`.
- **GitHub: PERSONAL account only (`neemydev`), never the work one.**
  - Commit identity (set locally in this repo): `neemydev <neemydev@gmail.com>`. Never remove the local setting.
- `.env` is created by the user from `.env.example`. The embeddings provider is chosen in the first intent.

## Lessons learned (add a line each time Claude repeats a mistake)

- Bash commands whose text contains a `.env` path (even inside a heredoc) are blocked. Write such files with the Write tool.
- Claude cannot set a `plan.md` to `Approved` (it opens the code gate; the safety check blocks it). Save the plan as `Draft` and ask the user to change the Status line.
