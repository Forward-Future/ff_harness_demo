# Fallback Notes

Use this file if the live demo gets slow, weird, or too verbose.

## If the no-access baseline is very short

That is still useful.

Say:

- "That is still the right lesson."
- "Without a harness, the model cannot actually inspect the local environment."

## If the no-access baseline still tries to simulate file reads

That is still useful.

Say:

- "This is exactly why we are showing the harness."
- "Talking about file access is not the same thing as having file access."

## If the harness reads the wrong file first

That is fine.

Say:

- "This is normal agent behavior. The model is exploring."
- "The key point is not the exact order. The key point is that the harness gave it a way to inspect evidence instead of guessing."

## If the model gets chatty and does not return exact JSON

Say:

- "The scorer is doing its job here. The harness is not only giving tools; it is enforcing a contract."
- "If I tighten the prompt or the scorer, the harness becomes stricter without changing the underlying model."

## If the API is slow

Switch to the pre-written trace in `sample_logs/baseline_vs_harness_expected.txt`.

Say:

- "I already ran this once so I can still show you the loop clearly."
- "What matters for the lesson is the sequence: tool request, tool result, final answer, score."

## If `inspect view` misbehaves

Do not stall. Use the scratch harness output instead.

Say:

- "The viewer is nice, but it is optional."
- "You already saw the real loop in the terminal. The framework is just making the same events easier to inspect."

## Minimum viable version of the segment

If you need to compress everything into a few minutes:

1. Run the no-access baseline.
2. Run the harness.
3. Read the one sentence: "Same model, same task, different wrapper, different result."
4. Skip the viewer if needed.

## Best recovery line

> The exact UI can fail. The concept does not.  
> A harness is the runtime that gives the model tools, memory, rules, and a loop.
