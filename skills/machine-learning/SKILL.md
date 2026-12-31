---
name: machine-learning
description: "Develop or diagnose predictive models and learned policies, including online learning. Weigh gains against training and deployment costs."
---

# Machine learning

Define what would justify learning for this task.
Silently merge only clear duplicates. Preserve exact requirements and later corrections,
including output, full scope, permissions and test timing.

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

Check a known pattern before scaling up. Bound trials, batch size, sequence length and replay
storage. Pilot under actual contention. Measure time and peak host and device memory. Record
code and data revisions, commands, schemas, preprocessing, configuration, seeds and sources
of nondeterminism.

For policies specify observations, actions, rewards, resets and step budget. Inspect a
trajectory for invalid actions and rewards without task success. Treat truncation separately
from terminal states when estimating future rewards. Logs alone cannot value untried actions.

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

With user or project commit authority, review full working and staged diffs. Preserve user
edits. Commit each model change locally with tests and docs before unrelated work.
Confirm each commit. Use imperative sentence case (72 Unicode code points maximum, no
prefix or terminal punctuation). Check the range in final verification.

During final verification, compare exported predictions with the original on fixed inputs
and measure end-to-end cost. Set an inference deadline. Fall back to a known rule on timeout
or invalid output. Retain the simpler method when the gain cannot justify its cost. Identify
missing measurements and any training or deployment checks left unrun.
