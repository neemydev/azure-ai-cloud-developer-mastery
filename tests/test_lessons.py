"""Every lesson must end with its official Microsoft sources, and be in the quick recap.

This checks that the links are THERE. It cannot check that the facts are right:
that is the job of the steps in .claude/commands/lesson.md.
"""
import re
from pathlib import Path

import pytest

LESSONS = sorted((Path(__file__).resolve().parent.parent / "lessons").glob("[0-9][0-9]-*.md"))


@pytest.mark.parametrize("lesson", LESSONS, ids=lambda path: path.name)
def test_lesson_ends_with_official_sources(lesson):
    last_section = lesson.read_text(encoding="utf-8").split("\n## ")[-1]

    assert last_section.startswith("Official sources"), "the last section must be '## Official sources'"
    assert re.search(r"\*\*Checked:\*\* \d{4}-\d{2}-\d{2}", last_section), "the check date is missing"
    assert "### Read next to this lesson" in last_section
    assert "### Docs used for the facts" in last_section
    assert "https://learn.microsoft.com/" in last_section, "no Microsoft Learn link"


@pytest.mark.parametrize("lesson", LESSONS, ids=lambda path: path.name)
def test_lesson_is_in_the_recap(lesson):
    recap = (lesson.parent.parent / "RECAP.md").read_text(encoding="utf-8")

    assert f"(lessons/{lesson.name})" in recap, "add this lesson to RECAP.md"
