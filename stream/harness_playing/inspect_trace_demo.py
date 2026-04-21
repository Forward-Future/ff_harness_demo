r"""
Same task as `from_scratch_harness.py`, but expressed in inspect-ai.

Why this file exists:
- The scratch harness teaches the mechanics.
- This file gives you a clean viewer so the audience can inspect the loop.

PowerShell setup:
    pip install inspect-ai anthropic
    $env:ANTHROPIC_API_KEY = "your-key"

Run:
    inspect eval .\stream\harness_playing\inspect_trace_demo.py --model anthropic/claude-sonnet-4-5 --log-dir .\stream\harness_playing\logs
    inspect view start --log-dir .\stream\harness_playing\logs
"""

from __future__ import annotations

from pathlib import Path

from inspect_ai import Task, task
from inspect_ai.dataset import Sample
from inspect_ai.scorer import includes
from inspect_ai.solver import generate, system_message, use_tools
from inspect_ai.tool import tool


BASE_DIR = Path(__file__).resolve().parent
TASK_DIR = BASE_DIR / "task_files"

# Keep the prompt very close to the scratch harness version so the audience can
# see that the framework is mostly packaging around the same core loop.
SYSTEM_PROMPT = (
    "You are a careful assistant. Do not guess. "
    "If the answer depends on local files, inspect them with tools first. "
    "When you have enough information, reply with ONLY raw JSON and no explanation."
)

USER_PROMPT = """The working folder contains these local files:
- brief.txt
- facts.json
- notes.txt
- stale_email.txt

Start by reading `brief.txt`, then solve the task using the local files.
Return ONLY raw JSON in this exact format and nothing else:
{"winning_city":"<city>","source_file":"<file>"}"""


def normalize_path(path: str) -> Path:
    cleaned = path.replace("\\", "/").lstrip("./")
    if cleaned.startswith("task_files/"):
        cleaned = cleaned[len("task_files/") :]
    candidate = (TASK_DIR / cleaned).resolve()
    if candidate != TASK_DIR and TASK_DIR not in candidate.parents:
        raise ValueError("Path escapes the task_files sandbox.")
    return candidate


@tool
def read_file():
    async def execute(path: str) -> str:
        """
        Read a UTF-8 text file from the local task_files folder.

        Args:
            path: Relative path inside task_files, for example brief.txt or facts.json.
        """
        try:
            candidate = normalize_path(path)
        except ValueError as exc:
            return f"ERROR: {exc}"

        if not candidate.exists():
            return f"ERROR: {candidate.name} does not exist."

        if not candidate.is_file():
            return f"ERROR: {candidate.name} is not a file."

        return candidate.read_text(encoding="utf-8")

    return execute


@task
def harness_trace_demo() -> Task:
    return Task(
        dataset=[
            Sample(
                input=USER_PROMPT,
                # The scorer is intentionally small for the stream. The point is to
                # show the harness trace clearly, not to build a production-grade eval.
                target="Lisbon",
            )
        ],
        solver=[
            system_message(SYSTEM_PROMPT),
            use_tools(read_file()),
            generate(),
        ],
        scorer=includes(),
    )
