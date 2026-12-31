---
name: machine-learning
description: "Develop or diagnose predictive models and learned policies, including online learning. Weigh gains against training and deployment costs."
---

# Machine learning

Define the target and the cost of a mistake at the moment a prediction or action is needed.
To judge whether model complexity helps, compare with a simple baseline such as a fixed
rule or the last observation.

Describe what updates from experience and when. Distinguish learned parameters from
handwritten rules and stored history. Tie any claim of adaptation to observed changes
under a controlled comparison.

## What was knowable at prediction time?

Trace real examples from collection to label, checking coverage and label quality. Look for
missing values and duplicate records. Each feature needs a source and an availability time.
A chargeback recorded after authorization cannot inform that authorization. Keep privileged
training signals out of deployed inputs and remove unnecessary identifiers.

Claims about new people require held-out participants. For future events, split the data
chronologically and keep related sessions together where needed. Fit preprocessing on
training data. Model selection and calibration, including the choice of decision thresholds,
belong on validation data. Reserve the final test for the chosen procedure.

## Training and deployment limits

Check a small known pattern with existing tools before a pilot. Set limits on trial count,
batch size, sequence length and replay storage. The pilot should measure wall time and peak
memory on the host and device under the intended workload, including other applications
that share the device.

For reproduction, record code and data revisions, commands, schemas, preprocessing,
configuration, seeds and nondeterministic operations.

For a policy, define observations and allowed actions. Specify how rewards and resets work
within the step budget. Inspect a short trajectory for invalid actions or ways to earn reward
while failing the task. A time limit can interrupt a nonterminal state. Account for that
difference when estimating future rewards. Offline logs alone cannot establish the value of
untried actions.

For online learning, score each prediction before updating from its label. Match delayed
feedback to the original decision and apply it once. Decide what carries across sessions.
A checkpoint must retain pending feedback and any state needed to resume, including optimizer
state, random streams and replay storage. Compare resumed behavior with uninterrupted learning.
Against a frozen checkpoint, check for drift and losses on earlier tasks, including changes
in calibration. Keep updates reversible.

## Is the gain worth the cost?

Compare methods on the same unseen cases with equal information and budgets. Report variation
across independent training runs separately from repeated evaluations of one checkpoint.

Examine costly errors by group. For probability estimates, compare predictions with observed
frequencies. Interpret the effect size and uncertainty against a practical threshold. Better
predictions alone say little about the user's experience.

During final verification, compare exported predictions with the original on fixed inputs
and measure end-to-end cost. Set an inference deadline. Fall back to a known rule on timeout
or invalid output. Retain the simpler method when the gain cannot justify its cost. Identify
missing measurements and any training or deployment checks left unrun.
