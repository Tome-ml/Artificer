---
name: verification
description: "Plan or add regression coverage and verify an existing change against its contracts. Report what passed and where evidence is still missing."
---

# Verification

Silently isolate the required evidence from background.
Merge only clear duplicates. Keep concise or uncertain wording, full scope, exact details,
acceptance criteria, output format, permissions and test timing. Apply corrections in context.

Unless the user or project explicitly requires another workflow, defer executable checks until
implementation is complete. For a verification-only request, start with the finished work.

For implementation with local commit authority from the user or project, record the starting
revision and both diffs. Review each complete change with its tests and docs. Inspect the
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
  commands. Check defaults and links. Review claims in context, including rhetorical triads
  across sentences. Keep necessary lists.
- Repeat performance comparisons on equivalent workloads. Report variation and costs.
  Grade agent outputs independently. Count selection only from observed invocations or reads.
- Check every introduced commit from the starting revision against its subject and scope.
  Require one imperative sentence in sentence case within 72 Unicode code points without
  prefixes or final punctuation. To establish timing, inspect worktree evidence at each
  boundary. Final history alone cannot rule out retrospective splitting. Where practical,
  exercise intermediate revisions in disposable copies during this phase. Report any states
  you could only inspect. Recheck the index and local edits against their starting state.

If a check fails, stay in final verification. Fix the cause within scope and repeat affected
checks, including invalidated builds. Never hide errors or weaken assertions. Change an
expected result only when the contract justifies it.

Report the environment and commands with the counts that support each claim. A check
**passed** if it met expectations or **failed** if it ran and missed them. Mark a check
**skipped** if deliberately omitted or **blocked** if a prerequisite was missing. Identify
behavior that remains **unverified**, including live hosts or platforms you could not
exercise. Name the next check that would resolve the uncertainty.
