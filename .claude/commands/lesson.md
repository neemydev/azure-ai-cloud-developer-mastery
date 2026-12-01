---
description: Teach one curriculum section and save it as a lesson note
argument-hint: <section number or topic, e.g. 4 or "pgvector">
---

The user wants to learn: $ARGUMENTS

1. Find the section in `progress/course-tracker.md`. If it is not clear which one, ask.
2. Check the facts first. Search the `microsoft-learn` MCP server for the Azure service, and read the
   Microsoft Learn module linked in the tracker. Also check which study guide bullets this section covers
   (https://aka.ms/AI200-StudyGuide). For plain Python topics, no docs are needed.
3. Teach it as an instructor, for a beginner, in simple words:
   - the main idea in 2-3 lines,
   - why it matters (what breaks without it),
   - a small real example with the Leaf & Kettle tea shop, step by step, with a diagram if it helps,
   - how it connects to the sections before it,
   - what it costs in Azure, and how to run it locally for free,
   - 2-3 things the exam likes to ask about it (limits, defaults, "which service would you pick").
4. Save the lesson as `lessons/NN-<topic>.md` (NN = section number), using the shape in `lessons/README.md`.
5. Suggest one small "try it yourself" task, and the spec it leads to (`/new-spec <project> <idea>`).
6. Suggest glossary terms that came up. Add them only if the user says yes.
7. Mark the section "in progress" in `progress/course-tracker.md`.
