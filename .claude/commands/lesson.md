---
description: Teach one curriculum section and save it as a lesson note
argument-hint: <section number or topic, e.g. 4 or "pgvector">
---

The user wants to learn: $ARGUMENTS

1. Find the section in `progress/course-tracker.md`. If it is not clear which one, ask.
2. **Read the official pages BEFORE writing anything. Never write Azure facts from memory.** The learner depends
   fully on these lessons. In this session, with the `microsoft-learn` MCP server:
   - Fetch the official AI-200 module linked in the tracker, and **every unit** in it (not only the first page).
   - Open the **official exercise** of each module (links in the tracker, "Official exercises") and read every step.
   - Fetch the docs page of each Azure service, limit, default, command and SDK call the lesson will mention.
   - Check which study guide bullets this section covers (https://aka.ms/AI200-StudyGuide).
   - If the course has no module for the topic, say so, and read the closest official page.
   - A plain Python topic can use our own example, but every Azure fact in it still needs an official page.
   - If the pages can't be reached, **stop and tell the user**. Do not write the lesson from memory.
   - If no official page confirms a fact, leave it out, or mark it "Not confirmed by Microsoft".
3. Teach it as an instructor, for a beginner, in simple words:
   - the main idea in 2-3 lines,
   - why it matters (what breaks without it),
   - a small real example with the Pine & Peak shop agent, step by step, with a diagram if it helps,
   - how it connects to the sections before it,
   - what it costs in Azure, and how to run it locally for free,
   - 2-3 things the exam likes to ask about it (limits, defaults, "which service would you pick").
4. Save the lesson as `lessons/NN-<topic>.md` (NN = section number), using the shape in `lessons/README.md`.
   Just before the sources, add `## Official exercise` (sections 5 to 22). One part for each exercise of the section:
   - the link, the time, and what it builds, in 2-3 simple lines,
   - what to install first, and whether it works on a free Azure account (models, sizes, regions),
   - the steps in short, each with **what it does and why**. Explain the code the user pastes. Don't copy the whole page,
   - what it costs, how to check that it worked, and the delete command,
   - what our Pine & Peak app does the same way, and what it does differently.
   The user runs it. Claude never runs its `azdeploy.py` (it creates paid resources).
   It must end with `## Official sources`: the official module unit by unit (so the user can read both side by
   side), and the docs page behind each fact. Link only pages you opened.
   Then check the lesson:
   - Compare it with every unit of the module. A unit we don't cover is listed with the reason or the later section.
   - Compare every Azure fact (names, numbers, defaults, commands, error names) with its page.
   - Run `uv run pytest tests/test_lessons.py` and show the output.
5. Suggest one small "try it yourself" task, and the spec it leads to (`/new-spec <project> <idea>`).
6. Add the lesson to `RECAP.md`, in lesson order: one summary line, then at most 8 short points (rules in `CLAUDE.md`).
7. When the user has finished the official exercise and deleted its resource group, mark it ✅ in the tracker.
8. Mark the section "in progress" in `progress/course-tracker.md`.
