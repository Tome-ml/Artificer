---
name: runtime-integration
description: "Connect a running application to external tools through a verified interface. Use for telemetry, command protocols, or connection failures; an offline replay does not require a live bridge."
---

# Runtime integration

Start by passing one read-only observation from the application to the external tool. A supported export, file, or local queue may be sufficient; control commands can follow once observation works.

## Verify the interface

Identify the application build, platform, and API or SDK version. Check current documentation and one minimal call. Do not invent an API or promise compatibility without testing it. Keep application-specific bindings in the consuming project.

## Define the protocol

- Specify field types, units, missing values, schema version, session ID, and sequence number. Retain a raw sample beside the decoded record. Separate internal evaluation state from information exposed to the consumer.
- Order events by sequence within a session. Use a monotonic clock for durations; timestamps from different processes still need synchronization. Record gaps, duplicates, and reordered events. Missing telemetry does not prove an action never occurred.
- For commands, define allowed actions, argument bounds, expiry, and correlation IDs. State whether an acknowledgement means receipt, acceptance, or execution. Reject stale or wrong-session commands. For actions that are unsafe to repeat, deduplicate retries or check status before trying again.

Respect threading and event-loop constraints. Bound queues and work per update, and measure telemetry overhead. Keep training and slow inference outside time-sensitive callbacks. Fall back to the application's existing behavior on disconnect, overload, or invalid output.

Exercise reconnects, restarts, schema mismatches, and delayed or dropped messages. Limit local transports to local connections and exclude credentials or private content from logs. Supply a sample record, launch/stop steps, and a failure/recovery trace. Identify which checks used a fake transport; without application access, leave the live integration unverified.

A spawn command delayed across a game server restart belongs to the old session and must be rejected. An adapter fixture can test rejection. Verify that the server changes its session ID with a live restart test.
