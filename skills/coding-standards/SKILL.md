---
name: coding-standards
description: "Apply project conventions to source code and commit subjects. Preserve public names and error behavior."
---

# Coding standards

Distinguish a requested edit from a subject or review alone.
Silently merge only clear duplicates. Preserve exact requirements and later corrections,
including output, full scope, permissions and test timing.

Apply explicit requirements and language constraints. Read the nearest project rules and
effective formatter settings. Resolve gaps from maintained peers in the same package and
their callers. Generated files and isolated exceptions make poor precedents. In new code,
use an idiomatic example with a test before adding a rule for a recurring choice.

## Make the contract easy to read

Reuse domain terms in code and diagnostics. Clarify units (`retry_delay_ms`). Remove a vague
suffix like `Manager` only when the role is unclear and the rename is in scope. Preserve
imports, keyword parameters, defaults, serialized keys, external callbacks and generated
names. Translate units and encodings at language boundaries.

Keep helpers internal. Annotate public inputs and results where supported. Use plain values
for data and methods for owned invariants. Validate cross-field constraints before mutation.
Make resource lifetimes explicit. Distinguish absence and failure from valid zero or empty
results. Handle a specific error where recovery or added context helps. Preserve its cause
and give a safe remedy without logging private values or repeating diagnostics.

Import only what is needed. Preserve registration order. Keep limits with their owner and
pass validated settings inward.

## Language defaults

Follow EditorConfig and pinned formatters. Default to UTF-8, repository line endings,
a final newline and 100 columns. Preserve meaningful whitespace. Use four spaces for
Python and C++, two for CMake and YAML.

- **Python** uses `snake_case`, `PascalCase` types and `UPPER_CASE` constants. Prefix internal
  names with an underscore. Order imports from standard library through third-party to local.
  Follow Ruff. Use context managers and chain translated exceptions.
- **C++** uses `PascalCase` types and `snake_case` functions and variables. Include direct
  dependencies. Keep private details out of headers. Prefer RAII and `constexpr` constants.
  Pass small values directly and larger read-only inputs by const reference. Follow
  clang-format and clang-tidy.
- **Rust** uses `snake_case`, `UpperCamelCase` types and `SCREAMING_SNAKE_CASE` constants.
  Borrow caller-owned data. Use `Option` for absence and `Result` for errors. Follow rustfmt
  and Clippy.
- **TypeScript and JavaScript** use `camelCase` helpers and `PascalCase` types. Prefer `const`.
  Narrow unknown inputs at runtime. Respect module and Biome settings. Use type imports
  where supported.
- **Lua** favors local `camelCase` helpers and explicit exports. Preserve host names, load
  order and multiple returns. Follow StyLua.
- **PowerShell** uses approved Verb-Noun names and full commands. Return objects and check
  native exit codes. Follow PSScriptAnalyzer.
- **CMake** scopes settings by target. Mark consumer dependencies `PUBLIC`, `PRIVATE` or
  `INTERFACE` as appropriate. Preserve exported names.

Keep formatting local. Preserve the project's Markdown conventions and leave unaffected
lines intact. Avoid incidental moves and switches between equivalent styles. Check the
diff against public callers. In final verification run configured style checks and
relevant consumer tests, including documentation checks where applicable.

## Commit subjects

For a subject alone, read the relevant diff and return just the requested line. Leave Git
untouched. For edits with explicit or trusted standing permission, review the working tree and
stage only owned changes. Check the entire staged diff against one reversible purpose,
including related tests and docs. Commit locally and confirm the patch before independent
work. Preserve existing staged work. Continue without renewed permission or early tests.
Review the introduced range at final verification. Further Git actions need separate authority.

Write one imperative line in sentence case within 72 Unicode code points including spaces.
Rewrite long subjects without truncating identifiers. Give the specific outcome, such as
`Preserve learning state when feedback validation fails`. Omit surrounding whitespace,
prefixes, decoration and terminal punctuation. Name the affected behavior. Omit generic
claims and product names that add no information. Check the verb against the patch even
when a mechanical check passes.

Retain required trailers. Preserve accurate Git merge and revert forms.
Reserve `fixup!` and `squash!` for actual autosquash targets. The limit still applies.

Keep the configured author and email, including noreply addresses. Inspect the effective
signing settings without displaying key material. Preserve the configured signer and
hooks. If signing fails, inspect the diagnostic and signer availability. Keep the work
pending and report the blocker. Never change credentials or retry unsigned.
