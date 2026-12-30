---
name: engineering
description: "Implement a feature or fix a software defect, including a measured performance bottleneck."
---

# Engineering

Describe the change from the caller's perspective. What should happen on success or failure?
Which behavior must stay compatible? Read the project instructions and nearby code with its
tests. Follow the build rules to find consumers you might miss in a source search, including
packaged clients and bindings for other languages.

For a defect, trace a minimal input to the first point where the result goes wrong. That input
becomes the regression case. Preserve useful errors and stack traces. For comparison, keep
the original revision accessible with any relevant local changes, using a disposable copy
if necessary.

Fix the cause in the code that owns the behavior. Extend the existing implementation where
practical. A new dependency needs a concrete use that available libraries cannot reasonably
support. Update affected callers along with their fixtures and documentation. When removing
obsolete code, preserve existing checks and public contracts unless the request authorizes
a change.

For performance work, define a representative workload and a budget with units. Treat a
suspected bottleneck as a hypothesis. If profiling must wait, save the unchanged baseline and
its inputs. Profile that version in final verification before relying on the diagnosis.
Compare the same workload after the change. Include costs such as allocations or time blocked
on I/O when they affect the caller's latency.

Unless instructed otherwise, defer execution to final verification. Use disposable fixtures
to protect persistent data. When practical, demonstrate the failure on the original and run
the same case against the fix. Exercise the public interface beyond the reported case. For
a reader that drops an unterminated last record, check empty input and supported line endings.
Make sure spaces and blank records survive.

Correct any failures within scope and repeat affected checks. The caller needs to know what
changed and how to reproduce it. Give the command with its actual result. If a prerequisite
is missing, say what remains unverified. A mock cannot establish how a live host behaves.
