---
name: verification
description: "Plan or add regression coverage and verify an existing change against its contracts. Report what passed and where evidence is still missing."
---

# Verification

Identify the evidence requested for each contract.
Silently merge only clear duplicates. Preserve exact requirements and later corrections,
including output, full scope, permissions and test timing.

Unless the user or project explicitly requires another workflow, defer executable checks until
implementation is complete. For a verification-only request, start with the finished work.

For implementation with explicit or trusted standing commit authority, record the branch,
HEAD, both diffs and untracked paths. Review each change with its tests and docs. Inspect the
working tree and full staged patch, isolating user edits. Make and confirm the local commit
before unrelated edits. Continue without renewed approval. Keep the testing schedule and
leave remote operations and history changes outside that permission.

## Prepare coverage

Read the relevant tests and CI configuration. Derive expected behavior independently.
Keep a minimal failing input and the unchanged baseline. For each changed contract, select
cases that distinguish the fix from a plausible incorrect implementation. At a limit, check
equality and either side. Include normal use and meaningful invalid inputs.

Control clocks and record seeds or event traces. Check state after rejection and the next
operation, including reset or restore. Use historical formats for compatibility.

## Final verification

Run required project checks with pinned tools. Match additional work to risk. A link repair
may need only a link check. Reuse permitted evidence only for matching inputs, environment
and scope. A rebuilt backend invalidates results from the previous binary.

- Run applicable style checks, static analysis and test suites. Reproduce the original failure
  where possible and exercise the same public call after the fix, including error behavior.
- Confirm which backend loaded. Compare decisions and state with the reference on identical
  inputs. Justify numerical tolerances. Record actual host and platform versions. A mock or
  successful build leaves live operation unverified.
- For distribution changes inspect a clean build and exercise an installed consumer outside
  the checkout. Compare identical builds for reproducibility. Try upgrades and documented
  commands. Check defaults and links.
- For versioned implementation, check the decision against all changes since the confirmed
  publication. Compare the version owner with current references and packaged output.
  Verify that repeating preparation would leave adequate versions unchanged. Account
  for drafts and check that local preparation left publication untouched.
- For changed instructions follow the reader's path to the authoritative procedure.
  Check links from each distribution and try affected examples. Compare with the original
  for lost commands or qualifications and unrelated edits. Review rhetorical triads across
  sentences in context. Keep necessary lists. A second cleanup should produce no diff.
- Repeat performance comparisons on equivalent workloads. Report variation and costs.
  Grade agent outputs independently. Count selection only from observed invocations or reads.
- Check every introduced commit from the starting revision against its subject and scope.
  Require one imperative sentence in sentence case within 72 Unicode code points without
  prefixes or final punctuation. To establish timing, inspect worktree evidence at each
  boundary. Final history alone cannot rule out retrospective splitting. Where practical,
  exercise intermediate revisions in disposable copies during this phase. Report any states
  you could only inspect. Match each completed unit to an actual SHA and patch. Explain
  any missing commit. Compare final branch and status with the initial inventory, including
  user changes in the index and untracked files. Without authority expect no Git mutations.
  Where signing is configured, check each signature against the trusted identity with
  local verification tools when available. Distinguish a recorded signature from a
  successful local check. Neither establishes a hosting provider's Verified status.

If a check fails, stay in final verification. Fix the cause within scope and make a focused
follow-up commit when authorized. Reassess any changed release impact and repeat affected
checks, including invalidated builds.
Never hide errors or weaken assertions. Change an expected result only when the contract
justifies it.

Report environment, commands and counts. Distinguish passed checks from failures, deliberate
skips and missing prerequisites. Name unverified behavior and the next decisive check.
