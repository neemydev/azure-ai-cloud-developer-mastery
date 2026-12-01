# Glossary

Short, simple explanations of the terms, services and ideas used in this project.
Each entry is 2-3 lines. Grouped by topic, A-Z inside each group.

**Contents:** [Azure basics](#azure-basics) · [Agent and RAG](#agent-and-rag) · [AI data](#ai-data) · [Events and Functions](#events-and-functions) · [Containers](#containers) · [Secure and observe](#secure-and-observe) · [How we work (SDLC)](#how-we-work-sdlc) · [Claude Code](#claude-code)

---

## Azure basics

## Agent and RAG

## AI data

## Events and Functions

## Containers

## Secure and observe

## How we work (SDLC)

### Hook (Claude Code hook)
A script Claude Code runs before a tool call. It can block the call.
Here: `protect_env` keeps `.env` private, `spec_gate` blocks code without an approved plan,
and `azure_cost_guard` leaves Azure changes (create, deploy, delete) to you.

### Intent, spec, plan
The three files written before code. Intent = what and why, in your words. Spec = how it must behave.
Plan = which files change, in what order, and how we prove it works.

### Plan mode
A read-only mode of Claude Code: it can read and think, but not change files.
We use it to make the build plan before any code is written.

## Claude Code

### MCP server
A plug-in that gives Claude extra tools. Here: `microsoft-learn`, which searches the official
Microsoft Learn docs, so Azure facts come from the docs and not from memory.

### Slash command
A saved prompt you run by typing `/name`. Here: `/lesson`, `/new-spec`, `/plan`, `/log-progress`.
They live in `.claude/commands/`.
