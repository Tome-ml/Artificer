---
name: benchmarking
description: "Compare measured results for software systems or models, including quality, latency, memory, and uncertainty. Use for existing measurements; an unrun study or a single-code-path optimization is a different task."
---

# Benchmarking

Start with the decision the measurements should inform. Check units, denominators, time windows, and whether larger or smaller values are better.

## Make the comparison valid

Identify the independent unit, such as a participant, dataset, or training run. Requests in one session may share history. Compare matched runs as pairs; distinguish repeated evaluation of one trained model from separate training runs.

Hold scenarios, input access, settings, and budgets constant. Record versions, hardware, seeds, and run commands. For speed tests, account for warmup and startup costs, vary run order, and measure logging overhead. Synchronize asynchronous GPU work at measurement boundaries or use device timing tools.

Report sample count and median, with a tail measure only when the sample supports it. Separate inference time from observation-to-action delay, and host RAM from device memory. Account for every attempted trial as completed, failed, or missing. Report completion alongside speed, and explain how excluding failed pairs affects the comparison.

## Quantify the difference

Give raw values and absolute differences with units. Express rate changes in percentage points and name the denominator for relative changes. Check one calculation by hand.

Show variation across units. For small samples, retain individual observations or a range. If an interval is justified, state its confidence level and calculation method; resample at the independent unit. Statistical significance does not establish practical value, and an inconclusive difference does not prove equivalence. Test unfamiliar scenarios before claiming generalization.

Lead the result with the measured difference and its main tradeoff. Include a failure case and the inputs needed to repeat the measurement. State which missing observations prevent a decision.

An increase from 8 successes in 10 trials to 9 in 10 is 10 percentage points, or 12.5% relative to the original rate. If the slower attempts timed out, a faster average among successful attempts still can't establish an overall speedup.
