# Harness Building/Playing

This folder is a self-contained live segment for teaching what a model harness is.

If you only want the simplest operator instructions, start with:

- `stream/harness_playing/RUN_THIS.md`

If you want the slightly more detailed operator version, use:

- `stream/harness_playing/MATT_RUNBOOK.md`

The segment proves one simple idea:

> Same model, same task, different wrapper, different result.

Use it when you want to build the concept live, not just define it.

## Why this version works on stream

- The task is tiny and visual.
- The scratch harness is small enough to explain line by line.
- The no-access baseline is now honest and easy to follow.
- There is an optional plan mode if you want to show intent before capability.
- The `inspect-ai` version gives you a clean viewer for the exact same loop.
- The task is evergreen because it teaches the mechanism, not a product UI.

## Files in this demo

- `task_files/brief.txt`: the task definition the model should read first
- `task_files/notes.txt`: non-authoritative brainstorming
- `task_files/stale_email.txt`: stale evidence
- `task_files/facts.json`: the authoritative answer
- `from_scratch_harness.py`: the tiny hand-built harness
- `inspect_trace_demo.py`: the same task packaged for `inspect-ai`
- `fallback_notes.md`: rescue plan if the live run gets weird
- `sample_logs/baseline_vs_harness_expected.txt`: a pre-written trace you can read from if needed

## One-time setup

These commands use PowerShell.

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
$env:ANTHROPIC_API_KEY = "your-key"
$env:HARNESS_MODEL = "claude-sonnet-4-5"
```

If the model name changes over time, swap in any current tool-calling model you trust.

## Before you go live

Have these open in advance:

- `stream/harness_playing/task_files/brief.txt`
- `stream/harness_playing/from_scratch_harness.py`
- `stream/harness_playing/inspect_trace_demo.py`
- one terminal in the repo root
- one browser tab ready for `inspect view start`

## Live run of show

### Step 1: Set up the problem

Open `brief.txt`, then quickly show the other files in `task_files/`.

If you want a terminal command for the file list:

```powershell
Get-ChildItem .\stream\harness_playing\task_files\
```

What to say:

- "There is a real answer in this folder, but the model does not get local file access for free."
- "One file is authoritative. The others are noise."
- "That difference between having a brain and having hands is the whole demo."

What the audience should understand:

- The answer exists outside the prompt.
- The model needs a harness if it is going to inspect the local environment.

### Step 2: Run the honest no-access baseline first

Run:

```powershell
python .\stream\harness_playing\from_scratch_harness.py --mode no_access
```

What to say:

- "I did not change the model. I only set the available tools to none."
- "This is the honest baseline."
- "I want the model to say it cannot inspect the files, not pretend that it can."

What to point at:

- The script prints `Available tools: none`.
- The model says it cannot inspect the local files in this run.
- The behavior check passes.
- The task still fails because there is no file access.

Teaching line:

> A raw model can talk about tools, but the harness is what makes the tools real.

### Optional Step 2b: Show intent before capability

If you want one extra beat between the no-access baseline and the harness, run:

```powershell
python .\stream\harness_playing\from_scratch_harness.py --mode plan
```

Use this only if you want the audience to see that the model can describe what it wants to inspect without actually touching the files.

### Step 3: Open the scratch harness and explain it in five chunks

Open `from_scratch_harness.py` and scroll in this order.

1. `build_no_access_prompt()`
   - Say: "This is the clean no-access baseline."
2. `build_user_prompt()`
   - Say: "This is the real tool-enabled task."
3. `TOOLS`
   - Say: "This is the contract. The model can ask for `read_file`, but it still cannot run code itself."
4. `read_file_tool()`
   - Say: "The harness is the thing that touches the filesystem. Not the model."
5. `run_harness()`
   - Say: "This while loop is the harness. Model response, tool request, tool execution, tool result, repeat."
6. `score_answer()`
   - Say: "A harness can also judge whether the output followed the rules."

Keep this section moving. You are teaching shape, not every line.

### Step 4: Run the harnessed version

Run:

```powershell
python .\stream\harness_playing\from_scratch_harness.py --mode harness
```

What to say as the trace appears:

- "Turn one: the model asks for a tool."
- "Notice that the tool call is just structured output."
- "Then the harness runs the tool and feeds the result back as another message."
- "That loop is the harness."
- "If the harness asks for JSON-only on the last turn, that is the wrapper enforcing the contract."

Expected flow:

1. The script prints `Available tools: read_file`.
2. The model reads `brief.txt`.
3. It realizes it needs the authoritative file.
4. It reads `facts.json`.
5. It returns the final JSON.
6. The scorer marks the run as a pass.

Teaching line:

> The model did not become smarter. The environment became richer.

### Step 5: Show the before/after in one sentence

If you want a compact replay, run:

```powershell
python .\stream\harness_playing\from_scratch_harness.py --mode compare
```

What to say:

- "Same model."
- "Same task."
- "Only the wrapper changed."
- "That wrapper changed the outcome."

### Step 6: Replay the same idea in a trace viewer

Run the eval:

```powershell
inspect eval .\stream\harness_playing\inspect_trace_demo.py --model anthropic/claude-sonnet-4-5 --log-dir .\stream\harness_playing\logs
```

Open the viewer:

```powershell
inspect view start --log-dir .\stream\harness_playing\logs
```

What to click through in the viewer:

1. The system message
2. The user task
3. The `read_file` tool call
4. The tool result
5. The final answer
6. The scorer result

What to say:

- "This is the same loop, just packaged in a framework."
- "The viewer makes the harness visible."
- "A harness is not only the prompt. It is the runtime around the model."

Important note for the audience:

- The scorer in this demo is intentionally tiny.
- It only checks for the winning city so the trace stays easy to explain.
- In a real eval harness, you would likely use a structured scorer.

### Step 7: Land the lesson

Close with something close to this:

> If you are not the model, you are the harness.  
> The harness decides what the model can see, what tools it can use, how long it can loop, and how success gets judged.

## Suggested pacing for a 25+ minute segment

- 2 minutes: show the files and frame the problem
- 3 minutes: run the no-access baseline and explain the limitation
- 2 minutes: optional plan mode if you want the extra bridge
- 8 minutes: walk the scratch harness code
- 5 minutes: run the harness and narrate the loop
- 5 minutes: run `inspect-ai` and click through the viewer
- 2 minutes: recap and connect back to other products

## A clean bridge back to the rest of your stream

After this segment, you can say:

> Now that you have seen a harness in its smallest useful form, the rest of the products make more sense. Cursor, Claude Code, Codex, and friends are not just models. They are models plus harness decisions.
