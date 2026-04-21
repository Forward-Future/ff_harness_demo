# Run This

If you are Matt and you just want to run the demo with as little thinking as possible, use this file.

This demo proves one thing:

> Same model, same task, different harness, different result.

## What you need

- Python
- PowerShell
- an Anthropic API key
- this repo cloned locally

## Before you record

Open these files in your editor:

1. `stream/harness_playing/RUN_THIS.md`
2. `stream/harness_playing/task_files/brief.txt`
3. `stream/harness_playing/from_scratch_harness.py`
4. `stream/harness_playing/inspect_trace_demo.py`

Keep one PowerShell terminal open at the repo root.

## Step 1: Setup

Paste this into PowerShell from the repo root:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
$env:ANTHROPIC_API_KEY = "paste-key-here"
$env:HARNESS_MODEL = "claude-sonnet-4-5"
```

If setup works, stop here and start the demo.

## Step 2: Show the problem

Paste this:

```powershell
Get-ChildItem .\stream\harness_playing\task_files\
Get-Content .\stream\harness_playing\task_files\brief.txt
```

Say this:

> There is a real answer in this folder, but the model does not get local file access for free.

What you are showing:

- there are multiple local files
- one of them contains the real answer
- the model will need a harness to inspect them

## Step 3: Run the naked model

Paste this:

```powershell
python .\stream\harness_playing\from_scratch_harness.py --mode baseline
```

Say this:

> Same task, same model, no harness.

What should happen:

- the model says it cannot inspect local files, or
- the model guesses

Either outcome is fine.

What matters:

> Without a harness, the model cannot reliably inspect the local environment.

## Step 4: Show the harness code quickly

Open `stream/harness_playing/from_scratch_harness.py`.

Only point at these five things:

1. `build_user_prompt()`
2. `TOOLS`
3. `read_file_tool()`
4. `run_harness()`
5. `score_answer()`

Say this:

> I am not changing the model. I am changing the wrapper around the model.

Then say this:

> The harness gives the model a tool, a loop, and a score.

Do not over-explain the code.

## Step 5: Run the harnessed model

Paste this:

```powershell
python .\stream\harness_playing\from_scratch_harness.py --mode harness
```

Say this while it runs:

> The model asks for a tool, the harness runs it, and the result gets fed back into the next turn.

What should happen:

1. the model reads `brief.txt`
2. the model asks for `facts.json`
3. the final answer becomes `{"winning_city":"Lisbon","source_file":"facts.json"}`
4. the score passes

Say this after it finishes:

> Same model. Different wrapper. Different outcome.

## Step 6: Show the visual trace

Paste this:

```powershell
inspect eval .\stream\harness_playing\inspect_trace_demo.py --model anthropic/claude-sonnet-4-5 --log-dir .\stream\harness_playing\logs
inspect view --log-dir .\stream\harness_playing\logs
```

In the viewer, click through these in order:

1. the system message
2. the user task
3. the `read_file` tool call
4. the tool result
5. the final answer
6. the scorer result

Say this:

> This is the same loop, just shown in a cleaner viewer.

Then say this:

> A harness is not just the prompt. It is the runtime around the model.

## Step 7: End with this line

Say this exactly:

> If you are not the model, you are the harness.

## If anything breaks

Open this file:

- `stream/harness_playing/sample_logs/baseline_vs_harness_expected.txt`

Then narrate from it instead.

That file is the backup.

## The shortest version

If you want the fast version, only do these:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
$env:ANTHROPIC_API_KEY = "paste-key-here"
$env:HARNESS_MODEL = "claude-sonnet-4-5"
Get-ChildItem .\stream\harness_playing\task_files\
Get-Content .\stream\harness_playing\task_files\brief.txt
python .\stream\harness_playing\from_scratch_harness.py --mode baseline
python .\stream\harness_playing\from_scratch_harness.py --mode harness
inspect eval .\stream\harness_playing\inspect_trace_demo.py --model anthropic/claude-sonnet-4-5 --log-dir .\stream\harness_playing\logs
inspect view --log-dir .\stream\harness_playing\logs
```
