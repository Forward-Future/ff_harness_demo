# Run This

If you want the easiest possible version of the demo, use this file.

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

## Step 2: Show the problem

Paste this:

```powershell
Get-ChildItem .\stream\harness_playing\task_files\
Get-Content .\stream\harness_playing\task_files\brief.txt
```

Say this:

> There is a real answer in this folder, but the model does not get local file access for free.

What the audience should notice:

- there are multiple local files
- one file is authoritative
- the model will need a harness to inspect them

## Step 3: Run the honest no-access baseline

Paste this:

```powershell
python .\stream\harness_playing\from_scratch_harness.py --mode no_access
```

Say this:

> Same task. Same model. Tools set to none.

What should happen:

- the script prints `Available tools: none`
- the model says it cannot inspect the local files in this run
- the behavior check passes
- the task still fails because there is no file access

Say this after it finishes:

> This is the clean baseline. The model can be honest about what it cannot do.

## Optional Step 3b: Show intent without capability

If you want one extra beat before the real harness, paste this:

```powershell
python .\stream\harness_playing\from_scratch_harness.py --mode plan
```

What this mode does:

- the model still has no tools
- it says which file it would inspect first and why
- this shows that intent is not the same thing as capability

Say this:

> The model can describe what it wants to inspect, but it still cannot touch the files until the harness gives it a tool.

## Step 4: Show the harness code quickly

Open `stream/harness_playing/from_scratch_harness.py`.

Only point at these five things:

1. `build_no_access_prompt()`
2. `build_user_prompt()`
3. `TOOLS`
4. `read_file_tool()`
5. `run_harness()`

Say this:

> I am not changing the model. I am changing the wrapper around the model.

Then say this:

> The harness gives the model a tool, a loop, and a score.

Do not over-explain the code.

## Step 5: Run the real harness

Paste this:

```powershell
python .\stream\harness_playing\from_scratch_harness.py --mode harness
```

Say this while it runs:

> The model asks for a tool, the harness runs it, and the result gets fed back into the next turn.

What should happen:

1. the script prints `Available tools: read_file`
2. the model reads `brief.txt`
3. the model asks for `facts.json`
4. the final answer becomes `{"winning_city":"Lisbon","source_file":"facts.json"}`
5. the score passes

If the harness prints a note about JSON formatting, that is okay.

Say this:

> That extra note is also part of the harness. It is enforcing the output contract.

Then say this:

> Same model. Different wrapper. Different outcome.

## Step 6: Show the visual trace

Paste this:

```powershell
inspect eval .\stream\harness_playing\inspect_trace_demo.py --model anthropic/claude-sonnet-4-5 --log-dir .\stream\harness_playing\logs
inspect view start --log-dir .\stream\harness_playing\logs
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
python .\stream\harness_playing\from_scratch_harness.py --mode no_access
python .\stream\harness_playing\from_scratch_harness.py --mode harness
inspect eval .\stream\harness_playing\inspect_trace_demo.py --model anthropic/claude-sonnet-4-5 --log-dir .\stream\harness_playing\logs
inspect view start --log-dir .\stream\harness_playing\logs
```
