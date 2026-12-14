---
name: machine-learning
description: "Develop or diagnose predictive models, reinforcement learning, or continual adaptation. Use to test whether a learned approach earns its cost; ordinary application defects without a learning component are engineering work."
---

# Machine learning

Identify the decision, information available at prediction time, and useful outcome. Start with a simple rule as the baseline.

## Data and learning

Inspect real examples from input to outcome. Look for future information, repeated sessions, or identifiers that reveal the answer; remove unnecessary personal data. Split by subject for claims about new subjects, or by time for future observations of the same subject. Fit preprocessing on training data only and reserve the final test until model selection is complete.

A fraud scorer using a chargeback flag recorded after authorization leaks the outcome. Rebuild features from records available at authorization before rerunning the comparison.

Reuse the project's training tools and verify a small known pattern before a larger run. For reinforcement learning, define observation/action spaces, rewards, resets, and the environment-step budget. Check invalid actions, reward scale, and a short trajectory for ways to score well while failing the task. Distinguish terminal states from time-limit cutoffs and follow the algorithm's rules for future rewards. Offline logs can't establish the safety or value of untried actions.

## Compute and reproducibility

Measure memory under the intended workload, including other required processes. Try CPU rules, tabular methods, or a small model in a short pilot. Record peak RAM, device memory, and wall time; cap batches, sequence length, replay storage, and trial count. Parameter count alone does not establish that a model fits.

Save preprocessing, feature/action schemas, versions, configuration, seeds, and checkpoints. Record data and code revisions with the run command. Resuming training may also need optimizer state, random state, and replay data. Record nondeterministic operations. Before making reliability claims, compare separate training runs. Repeated evaluation episodes from one checkpoint do not measure training variability.

## Evaluation and deployment

Compare the model and rule on the same unseen cases with equal information and budgets. Check costly mistakes and performance losses in specific groups. Report the improvement, main failure case, and decision-time or memory cost on the intended hardware. Keep the rule if the gain does not justify the cost.

Check exported inference against the original on fixed inputs. Profile before optimization and recheck behavior afterward. Bound inference time, validate outputs, and retain a fallback. Keep online updates reversible and retest old behavior against frozen checkpoints after learning new tasks.

If training or measurement is blocked, name the missing input or tool and provide unexecuted steps.
