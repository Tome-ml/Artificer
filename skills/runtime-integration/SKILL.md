---
name: runtime-integration
description: "Connect a component to a running host through bindings or a process boundary. Diagnose lifecycle issues and failures in telemetry or commands."
---

# Runtime integration

Which host build and platform will run the component? Check the installed interface against
documentation for the matching runtime and API or SDK version. If any of these are unknown,
say so. Start with one read-only observation through the simplest supported path. A file or
local queue may suffice.

Trace the host's actual dependency pin and runtime requirements. A newer upstream release
alone gives no reason to change them. Check each supported combination against its protocol
and saved state. Document any required migration beside the host setup steps. If access is
missing, name the specific consumer behavior that still needs evidence.

## Host lifecycle

The host decides when the component runs and which actions to apply. Keep optional dependencies
in the adapter and call the component's public API for domain behavior. Check binary
compatibility. Convert values to the expected types and units at the boundary, accounting
for differences in encoding. Translate exceptions into host errors that identify the failed
operation and its cause.

Separate shared settings from per-instance state. Each handle needs an owner and each
borrowed buffer a known lifetime. Callbacks must run on the thread the host requires.
To limit time spent in the host loop, bound queue depth and work per update. Run training
and slow inference elsewhere. On shutdown or partial startup failure, stop callbacks and
workers before releasing their resources.

## Across processes

Define field types and units in a versioned schema, including how to represent missing values.
Use the session ID to group records and the sequence number to order them. Log gaps and flag
duplicate or out-of-order messages. Durations need a monotonic clock. Comparing timestamps
across processes requires a common time basis.

Keep evaluator-only data private. Limit local transports to local connections and remove
sensitive content from logs and sample records.

Before dispatch, check that the action is allowed and its arguments are in range. Reject
expired commands and requests with the wrong session ID, even after a restart. Match replies
to requests and distinguish receipt, acceptance and execution. Lost telemetry leaves execution
uncertain. If an acknowledgement goes missing, check status or deduplicate by request ID
before retrying an action that must happen only once.

Define how the host continues under overload or after a disconnect. Specify a fallback for
invalid output and report incompatible versions explicitly.

## Final verification

Install the packaged component in a clean host environment. For a sample observation, confirm
which backend produced it and measure the overhead. Exercise shutdown and restart, including
reconnection. How does the host recover from dropped messages or incompatible schemas?
Include a recovery trace with installation and launch steps.

Separate fixture and mock results from live observations. If the host is unavailable, mark
runtime behavior unverified and list the remaining checks.
