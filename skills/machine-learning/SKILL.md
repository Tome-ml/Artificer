---
name: machine-learning
description: "Develop or diagnose predictive models and learned policies, including online learning. Weigh gains against training and deployment costs."
---

# Machine learning

Silently isolate the learning objective from background.
Merge only clear duplicates. Keep concise or uncertain wording, full scope, exact details,
acceptance criteria, output format, permissions and test timing. Apply corrections in context.

Define the prediction or decision and what errors cost. Compare with the current system
and a simple rule using the same information. Save a pre-training score. Isolate learning
from stored history or hand-coded changes by varying one mechanism at a time under the same
budget. Keep the cheaper method unless learning clears a practical threshold.

## What was knowable at prediction time?

Trace real examples from collection to label, checking coverage and label quality. Look for
missing values and duplicate records. Each feature needs a source and an availability time.
A chargeback recorded after authorization cannot inform that authorization. Keep privileged
training signals out of deployed inputs and remove unnecessary identifiers.

Claims about new people require held-out participants. For future events, split the data
chronologically and keep related sessions together where needed. Fit preprocessing on
training data. Model selection and calibration, including the choice of decision thresholds,
belong on validation data. Reserve the final test for the chosen procedure.
Keep duplicates and derived samples on the same side of each split. Check generalization
under the shift expected in deployment.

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

For online learning, replay in arrival order against a frozen model. Score each prediction
before updating from its label. Match delayed
feedback to the original decision and apply it once. Decide what carries across sessions.
A checkpoint must retain pending feedback and any state needed to resume, including optimizer
state, random streams and replay storage. Compare resumed behavior with uninterrupted learning.
Track drift and losses on earlier tasks, including calibration changes. Keep updates reversible.

## Is the gain worth the cost?

On matched unseen cases, separate variation across training runs from variation across
repeated evaluations of one checkpoint.

Examine costly errors by group. For probability estimates, compare predictions with observed
frequencies. Interpret the effect size and uncertainty against a practical threshold. Better
predictions alone say little about the user's experience.

Keep each model change with the evaluation needed to interpret it.
With user or project commit permission, preserve user edits and review both diffs in full.
Commit each unit locally with tests and docs. Confirm it before starting independent work.
Use imperative sentence case within 72 Unicode code points without prefixes or final
punctuation. Respect test timing and check the introduced range in final verification.

During final verification, compare exported predictions with the original on fixed inputs
and measure end-to-end cost. Set an inference deadline. Fall back to a known rule on timeout
or invalid output. Retain the simpler method when the gain cannot justify its cost. Identify
missing measurements and any training or deployment checks left unrun.
