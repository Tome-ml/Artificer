---
name: engineering
description: "Implement software features, fix defects, or investigate performance bottlenecks. Use for code changes with executable checks, not a review without a known defect or a plan for an unrun study."
---

# Engineering

Make the smallest change that meets the requirement. Read the project instructions, affected code, callers, and build tools before choosing an approach.

## Establish the failure

Reproduce the defect with a small input before editing. Preserve the error and stack trace for a crash. Test each suspected cause separately. Use a disposable copy of persistent data when a test could alter it.

## Implement and verify

- Use the project's language and test tools. Python is a reasonable default for new offline analysis when the project has no convention. Add a dependency only for a recurring need existing tools can't meet.
- Keep external APIs, file formats, and platform assumptions at explicit boundaries. Verify compatibility against the relevant version's documentation.
- Test the reproducing case, normal behavior, and a relevant boundary or failure. Preserve existing checks. Mocks test your interface contract; claims about a dependency require an integration test.

For performance work, profile a representative workload first. Set a latency or memory budget with units, change one measured cause, and compare the same workload before and after. Include allocations or I/O when relevant. Shorter code alone is not evidence of a speedup.

Return the change with a reproduction command and expected output. Report the checks actually run and any resource tradeoff. If execution is blocked, identify the missing environment or tool and give the remaining command without claiming a result.

If a line reader drops the final record in a file without a trailing newline, reproduce that case before editing. Include empty input and blank records in the regression checks so the fix does not silently discard valid data.
