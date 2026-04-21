# Matt Runbook

If you want the shortest copy-paste version, start with:

- `stream/harness_playing/RUN_THIS.md`

This file is the slightly more detailed operator version.

The point of the demo is not "look at this clever prompt."
The point is:

> The same model gives a different result when the harness changes what it can do.

In this repo, the harness changes three things:

1. It gives the model a `read_file` tool.
2. It gives the model a loop so it can ask for a tool, get the result, then continue.
3. It gives the model a tiny scorer so you can show pass/fail.

## What Matt needs

- Windows PowerShell
- Python installed
- an Anthropic API key
- 10 to 15 minutes to do one dry run before recording

## What Matt should open before recording

Open these four files in the editor:

1. `stream/harness_playing/MATT_RUNBOOK.md`
2. `stream/harness_playing/task_files/brief.txt`
3. `stream/harness_playing/from_scratch_harness.py`
4. `stream/harness_playing/inspect_trace_demo.py`

Keep one terminal open in the repo root.

Optional backup tab:

- `stream/harness_playing/sample_logs/baseline_vs_harness_expected.txt`

## One-time setup

From the repo root, run these exact commands in PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
$env:ANTHROPIC_API_KEY = "paste-key-here"
$env:HARNESS_MODEL = "claude-sonnet-4-5"
```

If the model name changes later, swap in any current Anthropic tool-calling model you trust.

## The exact demo order

Do these steps in this order.

### Step 1: Show the challenge

Run:

```powershell
Get-ChildItem .\stream\harness_playing\task_files\
Get-Content .\stream\harness_playing\task_files\brief.txt
```

What Matt says:

- "There is a real answer in this folder."
- "The model does not get file access automatically."
- "One file is authoritative. The others are noise."

What the audience should notice:

- The answer exists outside the prompt.
- The model will need some kind of runtime help to inspect local files.

### Step 2: Run the same model with no harness

Run:

```powershell
python .\stream\harness_playing\from_scratch_harness.py --mode baseline
```

What Matt says:

- "This is the raw model run."
- "Same task, same model, but no file-reading tool."
- "If it refuses or guesses, both outcomes prove the point."

What the audience should notice:

- The model knows there are files.
- It still cannot actually inspect them.
- The run fails the score.

One-line takeaway:

> A model by itself is text in, text out.

### Step 3: Show the harness code briefly

Open `stream/harness_playing/from_scratch_harness.py` and scroll to these parts in this order:

1. `build_user_prompt()`
2. `TOOLS`
3. `read_file_tool()`
4. `run_harness()`
5. `score_answer()`

What Matt says:

- "I am not changing the task. I am changing the wrapper around the model."
- "The tool definition is the contract."
- "The model never touches the filesystem directly. The harness does."
- "This loop is the whole trick: model asks for a tool, harness runs it, harness gives the result back."
- "Then the harness can also score whether the output followed the rules."

Keep this short. Do not teach every line.

### Step 4: Run the same model with the harness enabled

Run:

```powershell
python .\stream\harness_playing\from_scratch_harness.py --mode harness
```

What Matt says while it runs:

- "Turn one: the model asks for `read_file`."
- "That tool call is just structured output."
- "The harness executes the tool."
- "Then the harness feeds the result back in and lets the model continue."

What the audience should notice:

1. The model reads `brief.txt`.
2. The model then asks for `facts.json`.
3. The final answer becomes `{"winning_city":"Lisbon","source_file":"facts.json"}`.
4. The run now passes.

One-line takeaway:

> The model did not get smarter. The environment got richer.

### Step 5: State the contrast clearly

Matt should say this directly:

> Same model. Same task. Different harness. Different outcome.

If he wants the before-and-after in one terminal command, run:

```powershell
python .\stream\harness_playing\from_scratch_harness.py --mode both
```

That command is optional. The baseline run plus harness run are the main event.

### Step 6: Show the same idea in a viewer

Run:

```powershell
inspect eval .\stream\harness_playing\inspect_trace_demo.py --model anthropic/claude-sonnet-4-5 --log-dir .\stream\harness_playing\logs
```

Then run:

```powershell
inspect view --log-dir .\stream\harness_playing\logs
```

What Matt clicks on in the viewer:

1. The system message
2. The user task
3. The `read_file` tool call
4. The tool result
5. The final answer
6. The scorer result

What Matt says:

- "This is the same harness loop, just shown in a nicer viewer."
- "Now you can actually see the tool call, the tool result, and the scoring."
- "A harness is not just a prompt. It is the runtime around the model."

### Step 7: Land the lesson

Matt closes with this:

> If you are not the model, you are the harness.  
> The harness decides what the model can see, what tools it can use, how long it can loop, and how success gets judged.

## The shortest possible version

If Matt wants the compressed version:

1. Show `brief.txt`
2. Run baseline
3. Run harness
4. Say "same model, different wrapper, different result"
5. Skip the viewer if time is short

## If anything goes wrong

### If the model refuses in the baseline

That is fine. That still proves the point.

### If the model guesses in the baseline

That is also fine. Say:

> Without a harness, the model either refuses or guesses. Neither is reliable file access.

### If the harness run is slow

Open:

- `stream/harness_playing/sample_logs/baseline_vs_harness_expected.txt`

Then narrate from that file.

### If `inspect view` is annoying

Skip it. The scratch harness output already proves the concept.

## The exact commands only

If Matt wants nothing but the command list, here it is:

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
