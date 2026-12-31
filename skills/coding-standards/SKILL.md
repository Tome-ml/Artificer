---
name: coding-standards
description: "Apply project conventions to source code and commit subjects. Preserve public names and error behavior."
---

# Coding standards

Silently isolate the requested edit or subject from background.
Merge only clear duplicates. Keep concise or uncertain wording, full scope, exact details,
acceptance criteria, output format, permissions and test timing. Apply corrections in context.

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

Respect EditorConfig and formatter output. Use UTF-8 with repository line endings and a final
newline. Remove stray trailing spaces without changing significant whitespace. Aim for 100
columns. Indent Python and C++ by four spaces, YAML and CMake by two. Group related statements
without decorative separators. Use the project's pinned tools where available. The defaults
below require no new tools.

- **Python** uses `snake_case` for modules, functions and variables. Use `PascalCase` for types
  and `UPPER_CASE` for constants. Prefix internal names with an underscore. Group standard
  library imports first and local imports last, with third-party packages between them.
  Ruff settings govern style. Use context managers for resources and chain translated exceptions.
- **C++** uses `PascalCase` types and `snake_case` functions and variables. Follow local filename
  conventions. Headers should include direct dependencies without exposing private details.
  Use `constexpr` for fixed values. Tie cleanup to object lifetime (RAII). Pass small values by
  value and borrow larger read-only inputs by const reference. Follow clang-format and
  applicable clang-tidy checks.
- **Rust** uses `snake_case` for modules and functions. Use `UpperCamelCase` for types and
  `SCREAMING_SNAKE_CASE` for constants. Borrow when ownership stays with the caller. Use
  `Option` for absence and `Result` for fallible operations. Follow rustfmt and Clippy.
- **TypeScript and JavaScript** use `camelCase` helpers and `PascalCase` types or classes. Prefer
  `const` for stable bindings. Narrow unknown inputs at runtime and use type-only imports where
  supported. Follow the project's module system and Biome settings if present.
- **Lua** favors local `camelCase` helpers and explicit module exports. Host names must stay
  intact. Preserve load order and multiple return values. Follow StyLua.
- **PowerShell** uses approved Verb-Noun function names and full command names. Keep objects on
  the output stream and handle native exit codes explicitly. Follow PSScriptAnalyzer.
- **CMake** uses target-scoped settings. Declare which includes and dependencies consumers need
  with `PUBLIC`, `PRIVATE` or `INTERFACE`. Preserve exported target names.

Keep formatting local. Avoid reflowing unaffected code, moving files or switching between
equivalent styles. Check the diff against public callers. In final verification run configured
style checks and relevant consumer tests, including documentation checks where applicable.

## Commit subjects

For a subject alone, read the relevant diff and return just the requested line. Leave Git
untouched. For edits with user or project commit permission, review the working tree and
stage only owned changes. Check the entire staged diff against one reversible purpose,
including related tests and docs. Commit locally and confirm the patch before independent
work. Preserve existing staged work. Continue without renewed permission or early tests.
Review the introduced range at final verification. Further Git actions need separate authority.

Use one imperative sentence in sentence case. Count up to 72 Unicode code points before
the line ending, including spaces. Rewrite a long subject or reconsider unrelated changes.
Never truncate it.

Prefer `Preserve learning state when feedback validation fails` to `Fixed bugs`.
Give the specific outcome. Omit generic claims, promotional wording and lists of edits.
Avoid unnecessary product names or versions. Keep meaningful identifiers such as `loadState`
and `config.toml` intact. A release commit can say `Prepare release 0.4.0`.

Use a single line without surrounding whitespace or terminal punctuation. Omit Conventional
Commit prefixes, emoji and decoration. An issue number alone cannot describe the change.
Retain required trailers and signatures. Keep Git's merge or revert form when it accurately
names the operation. Reserve `fixup!` and `squash!` for real autosquash targets. Generated
subjects have the same length limit. Review the resulting history for accuracy.
