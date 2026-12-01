# Spec: <short name>

**Status:** Draft  <!-- Draft → Approved -->
**Date:** YYYY-MM-DD
**Built from:** intent.md (must be Approved first)

> Stage 2 — DESIGN. What the code must do and how it should behave.

## The big picture (diagram)
```text
How the parts connect: our Python code, the Azure service (or its local Docker version), the data.
```

## Sample run
> Customer: "Do you have a warm jacket for snow under $150?"
> Agent calls: `search_catalogue` with `{"query": "warm jacket for snow"}`
> Tool result: ...
> Agent: ...

## Must do
- [ ]

## Nice to have
- [ ]

## Not in this version (out of scope)
-

## Parts we will use
| Part | Choice | Why |
|---|---|---|
| Azure service | | |
| Local version (Docker) | | |
| Python SDK / library | | |
| Sign-in | DefaultAzureCredential / connection string | |

## Cost
What runs locally (free). What runs in Azure, which tier, and a rough cost per hour or per day.
How we delete it after.

## What the docs say
Links from Microsoft Learn (the `microsoft-learn` MCP server), with one-line notes.

## Concerns
Anything risky, unclear, or that conflicts with the intent.
