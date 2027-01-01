# Lessons

One note per curriculum section, written by `/lesson` **before** any code for that section.
Azure facts come from Microsoft's official pages, never from Claude's memory (rules: `.claude/commands/lesson.md`).
`tests/test_lessons.py` fails if a lesson has no official sources at the end.
They are the textbook of this repo: read them again before an interview or a new project.

File name: `NN-<topic>.md`, for example `06-pgvector.md`.

## Shape of a lesson note

```markdown
# NN — <topic>

**Section:** NN of 26 · **Project:** <project> · **Date:** YYYY-MM-DD

## In one sentence
The main idea.

## Why it matters
What breaks, or what you cannot do, without it.

## How it works
A real example, step by step. A diagram if it helps.

## In code
The smallest code that shows the idea, with each line explained.

## On the exam
What the exam likes to ask: limits, defaults, "which service would you pick".

## Cost and local version
What it costs in Azure, and how to run it for free in Docker.

## Connects to
What it builds on, and what comes next.

## Try it yourself
One small task.

## Check yourself
2-3 questions. The answers are folded:
<details><summary>Answers</summary>...</details>

## Official exercise
Sections 5 to 22. Microsoft's own exercise for this topic, one part per exercise: link, time, what to install,
the steps and why, the cost, how to check it, the delete command, and how our app is the same or different.

## Official sources
**Checked:** YYYY-MM-DD, against the Microsoft pages below.

### Read next to this lesson
The official AI-200 module for this topic, unit by unit, and where each unit is covered:
| Official unit | Where we cover it |
A unit we skip is listed too, with the reason. If the course has no module for the topic, say so
and link the closest official page.

### Docs used for the facts
- <fact>: [<page title>](<Microsoft Learn link>)
Say which parts are our own example. List any fact Microsoft's pages do not confirm.
```
