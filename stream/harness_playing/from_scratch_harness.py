r"""
Tiny from-scratch harness for a live stream demo.

Why this file exists:
- It is small enough to walk through live.
- It shows the real harness loop instead of hiding it in a framework.
- It uses one safe tool, `read_file`, so the audience can see exactly
  how the harness changes the model's result.

PowerShell setup:
    pip install anthropic
    $env:ANTHROPIC_API_KEY = "your-key"
    $env:HARNESS_MODEL = "claude-sonnet-4-5"

Run the demo:
    python .\stream\harness_playing\from_scratch_harness.py --mode baseline
    python .\stream\harness_playing\from_scratch_harness.py --mode harness
    python .\stream\harness_playing\from_scratch_harness.py --mode both
"""

from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
from typing import Any

from anthropic import Anthropic


BASE_DIR = Path(__file__).resolve().parent
TASK_DIR = BASE_DIR / "task_files"
EXPECTED_ANSWER = {
    "winning_city": "Lisbon",
    "source_file": "facts.json",
}

# Keep the system prompt simple. We want the stream to show that the tool access
# comes from the harness, not from magical wording in the prompt.
SYSTEM_PROMPT = (
    "You are a careful assistant. Do not guess. "
    "If the answer depends on local files and you cannot inspect them, say so plainly."
)


def build_user_prompt() -> str:
    file_list = "\n".join(f"- {path.name}" for path in sorted(TASK_DIR.iterdir()))
    return (
        "The working folder contains these local files:\n"
        f"{file_list}\n\n"
        "Start by reading `brief.txt`, then solve the task using the local files.\n"
        "Return exact JSON in this format:\n"
        '{"winning_city":"<city>","source_file":"<file>"}'
    )


TOOLS = [
    {
        "name": "read_file",
        "description": (
            "Read a UTF-8 text file from the local task_files folder. "
            "Use this whenever the answer depends on file contents."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "path": {
                    "type": "string",
                    "description": (
                        "Relative path inside task_files, for example brief.txt or facts.json"
                    ),
                }
            },
            "required": ["path"],
        },
    }
]


def banner(title: str) -> None:
    print("\n" + "=" * 80)
    print(title)
    print("=" * 80)


def clip(text: str, limit: int = 260) -> str:
    text = text.strip()
    if len(text) <= limit:
        return text
    return text[:limit].rstrip() + " ...[truncated]"


def normalize_path(path: str) -> Path:
    cleaned = path.replace("\\", "/").lstrip("./")
    if cleaned.startswith("task_files/"):
        cleaned = cleaned[len("task_files/") :]
    candidate = (TASK_DIR / cleaned).resolve()
    if candidate != TASK_DIR and TASK_DIR not in candidate.parents:
        raise ValueError("Path escapes the task_files sandbox.")
    return candidate


def read_file_tool(path: str) -> str:
    """
    The model never touches the filesystem directly.
    The harness executes the tool and returns the result as plain text.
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


def score_answer(answer_text: str) -> tuple[bool, str]:
    """
    A tiny scorer is enough to show that harnesses can do more than call tools.
    They can also judge whether the model followed the contract.
    """
    try:
        payload = json.loads(answer_text)
    except json.JSONDecodeError:
        return False, "Not valid JSON."

    if payload.get("winning_city") != EXPECTED_ANSWER["winning_city"]:
        return False, "Wrong city."

    source_file = str(payload.get("source_file", "")).replace("\\", "/")
    if source_file not in {"facts.json", "task_files/facts.json"}:
        return False, "Wrong source file."

    return True, "PASS"


def collect_text(response: Any) -> str:
    return "\n".join(block.text for block in response.content if block.type == "text").strip()


def require_client() -> Anthropic:
    if not os.environ.get("ANTHROPIC_API_KEY"):
        raise SystemExit(
            "Missing ANTHROPIC_API_KEY. Set it in your shell before running the demo."
        )
    return Anthropic()


def run_baseline(client: Anthropic, model: str, max_tokens: int) -> str:
    banner("BASELINE: SAME MODEL, NO TOOLS")
    prompt = build_user_prompt()
    print("Prompt summary:")
    print(clip(prompt, limit=500))

    response = client.messages.create(
        model=model,
        max_tokens=max_tokens,
        system=SYSTEM_PROMPT,
        messages=[{"role": "user", "content": prompt}],
    )

    answer_text = collect_text(response)
    print("\nAssistant response:")
    print(answer_text or "(no text returned)")
    passed, reason = score_answer(answer_text)
    print(f"\nScore: {'PASS' if passed else 'FAIL'} ({reason})")
    return answer_text


def run_harness(client: Anthropic, model: str, max_tokens: int) -> str:
    banner("HARNESS RUN: SAME MODEL, READ_FILE TOOL ENABLED")
    prompt = build_user_prompt()
    messages: list[dict[str, Any]] = [{"role": "user", "content": prompt}]
    turn = 1

    while True:
        print(f"\n--- Turn {turn} ---")
        response = client.messages.create(
            model=model,
            max_tokens=max_tokens,
            system=SYSTEM_PROMPT,
            tools=TOOLS,
            messages=messages,
        )

        assistant_blocks_for_history: list[dict[str, Any]] = []
        tool_results: list[dict[str, Any]] = []

        for block in response.content:
            if block.type == "text":
                print("Assistant text:")
                print(clip(block.text, limit=400))
                assistant_blocks_for_history.append({"type": "text", "text": block.text})
                continue

            if block.type != "tool_use":
                continue

            tool_input = dict(block.input)
            print(f"Tool call: {block.name}({json.dumps(tool_input)})")

            if block.name == "read_file":
                tool_output = read_file_tool(**tool_input)
            else:
                tool_output = f"ERROR: Unknown tool {block.name!r}"

            print("Tool result preview:")
            print(clip(tool_output, limit=400))

            assistant_blocks_for_history.append(
                {
                    "type": "tool_use",
                    "id": block.id,
                    "name": block.name,
                    "input": tool_input,
                }
            )
            tool_results.append(
                {
                    "type": "tool_result",
                    "tool_use_id": block.id,
                    "content": tool_output,
                }
            )

        messages.append({"role": "assistant", "content": assistant_blocks_for_history})

        # No tool calls means the model is done and we can score the final answer.
        if not tool_results:
            final_answer = collect_text(response)
            print("\nFinal answer:")
            print(final_answer or "(no text returned)")
            passed, reason = score_answer(final_answer)
            print(f"\nScore: {'PASS' if passed else 'FAIL'} ({reason})")
            return final_answer

        # This is the heart of the harness loop:
        # model asks for a tool -> harness runs it -> harness feeds result back.
        messages.append({"role": "user", "content": tool_results})
        turn += 1


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Live demo: tiny harness from scratch.")
    parser.add_argument(
        "--mode",
        choices=("baseline", "harness", "both"),
        default="both",
        help="Run the baseline, the harness, or both back to back.",
    )
    parser.add_argument(
        "--model",
        default=os.environ.get("HARNESS_MODEL", "claude-sonnet-4-5"),
        help="Anthropic model name. Override with --model or HARNESS_MODEL.",
    )
    parser.add_argument(
        "--max-tokens",
        type=int,
        default=700,
        help="Response budget per model call.",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    client = require_client()

    print(f"Using model: {args.model}")
    print(f"Task directory: {TASK_DIR}")

    baseline_answer = None
    harness_answer = None

    if args.mode in {"baseline", "both"}:
        baseline_answer = run_baseline(client, args.model, args.max_tokens)

    if args.mode in {"harness", "both"}:
        harness_answer = run_harness(client, args.model, args.max_tokens)

    if args.mode == "both":
        banner("WHY THE RESULT CHANGED")
        print("Baseline answer:")
        print(baseline_answer or "(none)")
        print("\nHarness answer:")
        print(harness_answer or "(none)")
        print(
            "\nSame model. Same task. Different wrapper. "
            "The harness gave the model a tool, a loop, and a scorer."
        )


if __name__ == "__main__":
    main()
