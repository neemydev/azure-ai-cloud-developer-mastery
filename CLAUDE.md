# Azure AI Cloud Developer — Learning Project

This project is for **learning to build the back-end of AI apps on Azure, and passing exam AI-200
(Microsoft Certified: Azure AI Cloud Developer Associate)**.
The user is the learner and learns by doing. Claude is the instructor: explain each idea simply
before using it, explain the code you write, and suggest small "try it yourself" tasks.
The user starts as a beginner in Azure. Never skip a step because it "looks obvious".

## The project: Pine & Peak shop agent

One app, built step by step through the whole course: a **RAG agent for Pine & Peak Outfitters**,
a made-up online store for outdoor gear (tents, jackets, boots).
Code: `projects/shop_agent/` · Specs: `specs/shop_agent/`.
The repo is public on GitHub, so keep it clean and secret-free.

The agent has five tools. Each one is backed by an exam service:

| Tool | What it does | Backed by | Section |
|---|---|---|---|
| `search_knowledge_base` | RAG over FAQ and policies (returns, shipping, warranty) | PostgreSQL + pgvector | 6 |
| `search_catalogue` | find products by meaning | Cosmos DB vector search | 9 |
| `lookup_item` | get one product by SKU, e.g. `JKT-204` | Cosmos DB point read | 8 |
| `add_lead` | save a sales lead | Service Bus queue → Function | 11, 13 |
| `create_complaint_ticket` | open a support ticket | Service Bus topic → Function, Event Grid | 11-13 |

**How it grows:** in section 2 all five tools are fakes (data in memory). Each later section swaps one
fake for the real Azure service. The agent loop stays a small plain Python loop: the exam does not test
agent code, so the time goes to the Azure services.

Course parts map to exam areas: B = AI data, C = events and Functions, D = containers,
E = secure and observe, F = capstone and exam prep. Part G (Bicep, then optional Terraform) is our own extra
after the capstone. It is not on the exam.
The full curriculum, exam facts and progress: `progress/course-tracker.md`.

## How we work (from Anthropic's AI-native SDLC playbook)

Every piece of work goes through these steps. Each step writes a file. The user approves each one.

1. **Lesson** → `lessons/NN-<topic>.md` (the idea explained, before any code) — `/lesson`
   The lesson includes Microsoft's **official exercise** for the section. The user runs it before we build our own.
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
- **Comment every step of the code.** The user is learning Python at the same time. Put a short, plain comment on
  each line or step of logic: what it does and how, with a tiny example using real values. Example for
  `sum(x * y for x, y in zip(a, b))`: "zip pairs up the numbers: (3, 4), (4, 3). x * y gives 12, 12. sum adds them: 24".
  Explain each Python trick (`zip`, a list built in one line, `[:2]`, f-strings) where it is used. This applies to app code,
  tests and code in lessons. Skip only what is plain to see, like a simple import or a closing bracket.
- **Docs, not memory. This is strict.** The user depends fully on what Claude writes. Before writing a lesson, Azure
  code or a command, read the official pages in the same session: the AI-200 module for that section and the docs
  page of each service (`microsoft-learn` MCP server). Can't reach them? Stop and say so. No official page confirms
  a fact? Leave it out or mark it "Not confirmed by Microsoft".
- **Every lesson ends with `## Official sources`**: the official module unit by unit, to read side by side, and the
  page behind each fact. `tests/test_lessons.py` checks that it is there. Steps: `.claude/commands/lesson.md`.
- **Official exercises are part of the course.** Every AI-200 module has one exercise with real steps. All 25 are listed
  in `progress/course-tracker.md` under "Official exercises". In each section: the lesson explains the exercise
  (`## Official exercise`), the user runs it, then the spec and plan say what our app reuses from it and what we do
  differently. Read the exercise page again before writing about it. The user runs it, never Claude: its `azdeploy.py`
  script creates paid Azure resources, and the `azure_cost_guard` hook does **not** see that script.
  Microsoft's files go in `exercises/NN-<name>/` (git-ignored). Never copy them into `projects/`.
- **By hand first.** Build each idea in plain Python before using the Azure service that does it
  (for example: cosine similarity on a list before pgvector, a Python list before a Service Bus queue).
  Then name what the service saved us.
- **Tools behind a small interface.** Each tool is a plain function. Swapping a fake for the real service
  must not change the agent loop. Tests keep using the fakes.
- **Local first, then Azure.** Run each service in Docker on the user's PC first (free). Then one short
  deploy to real Azure. Always end an Azure session with the delete command for the resource group.
- **The user changes Azure, not Claude.** Claude may run read-only `az` commands (`show`, `list`, `query`).
  Commands that create, change, deploy or delete Azure resources are written by Claude, explained
  (what it does, what it costs), and run by the user. The `azure_cost_guard` hook enforces this.
- **Proof before "done".** Run the tests and show the output. A bug fix starts with a failing test.
- **Tests without Azure or a model where possible.** Use fakes (a fake model, a fake embedding function)
  and local Docker services, so tests are free and give the same result every time.
  Tests that need a real Azure resource or key are skipped (not failed) when it is missing.
- **Git: the user commits, not Claude.** Never run `git commit` or `git push`. At the end of a piece of work,
  give the user a ready-to-copy commit message. Never add `Co-Authored-By` or any Claude/AI attribution.
- **Branches: work on `main` for now.** No feature branches (the user's choice). If the user asks to
  switch to branches, use one branch per spec named like its folder, e.g. `shop_agent/001-fake-tools`.
- **Secrets.** Never read, print or change `.env`. Code loads it with python-dotenv. New key names go in
  `.env.example` (empty values). Prefer `DefaultAzureCredential` (sign in with `az login`) over keys.
- **No work code here.** This repo is public. Never copy code, names, prompts or data from the user's
  work projects into it. Use made-up examples.

## Quick recap

`RECAP.md`: everything learned so far, in lesson order. It replaced the glossary, which the user never read.
Claude adds a part right after each new lesson, without asking: one summary line, then **at most 8** short points.
Only the key ideas and exam traps. Explain a term inside its point. No A-Z lists, no tables. Every fact must already
be in the lesson. If a lesson changes, fix its recap too.

## Commands

- Tests (all): `uv run pytest` · the app only: `uv run pytest projects/shop_agent`
- uv workspace: `projects/shop_agent` is a package listed in the root `pyproject.toml` (`[tool.uv.workspace] members`).
  Add a package to it: `uv add --package shop-agent <package>` · root dev tools: `uv add --dev <package>`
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

- **Two computers, one repo.** The user works on both. Check which one you are on (`uname`) before giving commands.
  - **Windows 11 laptop** (personal): Claude Code runs commands in Git Bash.
  - **Mac** (Intel, `x86_64`, macOS; the office gives it to the user, so it also holds work accounts): Claude Code runs commands in zsh.
    Docker Desktop may not be running. Start it before any Docker step.
- Python 3.13 with `uv` (pinned in `.python-version`) on both computers.
- Docker Desktop is installed on both. Azure CLI (`az`) is installed on the Mac. Azure Functions Core Tools (`func`)
  must be installed by the user (see README "You need").
- Write commands that work on both (use `uv run ...`, forward slashes). When a command differs (paths, shell syntax),
  show both versions.
- Git repo on branch `main`. Before you commit or push on either computer, pull first, so the two copies stay in step.
- **GitHub: PERSONAL account only (`neemydev`), never the work one.** This matters most on the Mac, which also has work accounts.
  - Commit identity (set locally in this repo): `neemydev <neemydev@gmail.com>`. Never remove the local setting.
  - On the Mac the remote uses the SSH name `github-personal`. Never change it to the default `github.com`.
- `.env` is created by the user from `.env.example`. The model and embeddings provider is chosen in the
  first intent (`specs/shop_agent/001-...`).

## Lessons learned (add a line each time Claude repeats a mistake)

- Bash commands whose text contains a `.env` path (even inside a heredoc) are blocked. Write such files with the Write tool.
- Claude cannot set a `plan.md` to `Approved` (it opens the code gate; the safety check blocks it). Save the plan as `Draft` and ask the user to change the Status line.
- **Name each Azure part at its exact level. Never blur two levels into one.** Lesson 3 first called a container app
  "one app", which made it sound like one running container. In fact it is a definition that Azure runs as
  revisions → replicas → containers. The learner trusts the lessons fully, so a loose definition teaches a wrong
  idea. Before defining an Azure term in a lesson or the recap, check its Microsoft Learn page. Say which level
  it is (service, resource, version, running copy, process). Show the levels in a picture when there are more than two.
