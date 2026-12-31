---
name: verification
description: "Plan or add regression coverage and verify an existing change against its contracts. Report what passed and where evidence is still missing."
---

# Verification

Unless the user or project explicitly requires another workflow, defer executable checks until
implementation is complete. For a verification-only request, start with the finished work.

For implementation with local commit authority from the user or project, record the starting
revision and both diffs. Review each complete change with its tests and docs. Inspect the
working tree and full staged patch, isolating user edits. Make and confirm the local commit
before unrelated edits. Continue without renewed approval. Keep the testing schedule and
leave remote operations and history changes outside that permission.

## Prepare coverage

Read the existing tests and how CI runs them. For each changed contract, identify a likely
failure and prepare the smallest case that would expose it. Record what the command needs
and what you expect to observe. Keep a failing input and an unchanged baseline for comparisons.

Derive expectations independently of the code under test. Alongside normal use, cover a
meaningful boundary and an invalid input. Make runs repeatable with deterministic fixtures.
Control clocks where timing matters and record seeds or event traces. For stateful code,
check what survives a rejected operation and whether the next operation still works. Apply
the same check after reset or restore. Use real historical formats to test compatibility.

## Final verification

Follow required project checks in the established environment with the pinned tools. Match
additional checks to the consequences of failure. A corrected link may need only a link check.
Separate confirmed violations from advisory findings. Report unavailable required tools as
blocked. For agent evaluations, verify the resulting files against independent expectations
and record skill selection only when you can observe it.

- Run applicable formatting checks, lint, static analysis, unit tests and integration suites.
  When practical, reproduce the defect on the baseline and run the same case against the fix.
  Exercise error paths through the public interface.
- Confirm which backend loaded. Compare native bindings with the reference implementation
  on identical inputs, including the order of decisions and resulting state. Check that errors
  agree and justify any numerical tolerances.
- For build or distribution changes, inspect a clean build and install it outside the checkout.
  Run a consumer against the installed package. To test reproducibility, compare artifacts
  built from identical inputs.
- For performance claims, repeat comparable workloads on both versions. Report variation
  and resource costs.
- For integrations, record the actual host version and platform. A successful build leaves
  runtime behavior unverified. A mock covers only the behavior it models.
- Follow installation and upgrade instructions from a clean directory. Run documented
  commands and check defaults against observed behavior. Check affected links and examples.
  Reread all generated prose in context.
  Correct unsupported claims and remove rhetorical triads, including patterns that span
  adjacent sentences. Preserve necessary technical lists.
- Check every introduced commit from the starting revision against its subject and scope.
  Require one imperative sentence in sentence case within 72 Unicode code points without
  prefixes or final punctuation. To establish timing, inspect worktree evidence at each
  boundary. Final history alone cannot rule out retrospective splitting. Where practical, exercise intermediate
  revisions in disposable copies during this phase. Report any states you could only
  inspect. Recheck the index and local edits against their starting state.

If a check fails, stay in final verification. Fix the cause within scope and repeat affected
checks, including invalidated builds. Never hide errors or weaken assertions. Change an
expected result only when the contract justifies it.

Report the environment and commands with the counts that support each claim. A check
**passed** if it met expectations or **failed** if it ran and missed them. Mark a check
**skipped** if deliberately omitted or **blocked** if a prerequisite was missing. Identify
behavior that remains **unverified**, including live hosts or platforms you could not
exercise. Name the next check that would resolve the uncertainty.
