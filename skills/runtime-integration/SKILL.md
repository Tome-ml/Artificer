---
name: runtime-integration
description: "Connect a component to a running host through bindings or a process boundary. Diagnose lifecycle issues and failures in telemetry or commands."
---

# Runtime integration

Silently isolate the host contract from background.
Merge only clear duplicates. Keep concise or uncertain wording, full scope, exact details,
acceptance criteria, output format, permissions and test timing. Apply corrections in context.

Match installed host and platform to the pinned SDK and documented interface. Prefer a
native extension point. Add a bridge only for a missing capability. Start with one read-only
observation. Report unknown versions or missing access.

Check supported combinations against binary and protocol contracts, including saved state.
Change pins only for a demonstrated need. Document migrations beside host setup.

## Host lifecycle

The host decides when the component runs and which actions to apply. Keep optional dependencies
in the adapter and call the component's public API for domain behavior. Check calling conventions.
Convert types, units and encodings at the boundary. Translate exceptions into host errors
that identify the failed operation and its cause.

Keep shared settings separate from instance state. Track handle ownership and borrowed
lifetimes. Register callbacks on the required thread only after dependencies are ready.
Bound queued work per update and move slow inference or training off the host loop.

On failure or unload, invalidate the instance before unsubscribing. Ignore late callbacks
from earlier registrations. Stop workers and drain active calls before releasing acquired
resources in reverse dependency order. Repeated shutdown must be safe.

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

Keep interface changes with their bindings and installation updates.
With user or project commit permission, preserve user edits and review both diffs in full.
Commit each unit locally with tests and docs. Confirm it before starting independent work.
Use imperative sentence case within 72 Unicode code points without prefixes or final
punctuation. Respect test timing and check the introduced range in final verification.

## Final verification

Install the packaged component in a clean host environment. For a sample observation, confirm
which backend produced it and measure the overhead. Force a partial startup failure. Reload
and reconnect, checking for duplicate delivery and stale handles. How does the host recover
from dropped messages or incompatible schemas?
Include a recovery trace with installation and launch steps.

Separate fixture and mock results from live observations. If the host is unavailable, mark
runtime behavior unverified and list the remaining checks.
