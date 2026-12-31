---
name: coding-standards
description: "Apply project conventions to source code and commit subjects. Preserve public names and error behavior."
---

# Coding standards

Start with the user's requirements and the language's correctness rules. Read the project
instructions and formatter settings. Where they leave a choice open, look at maintained code
alongside its callers and tests. Follow consistent local practice unless it repeats a defect
such as silently discarding errors. Use the defaults below for unresolved choices.

In a new repository, show the target language's idioms in one working example and its test.
Define a new rule only when a recurring choice needs one.

## Make the contract easy to read

Use domain terms consistently, including in diagnostics and documentation. When units could
be ambiguous, prefer a name like `retry_delay_ms` to `delay`. Drop redundant prefixes and
obscure abbreviations. Use names like `Manager`, `Helper`, `Processor`, `Utils` or `Service`
only when they describe a real role in the project.

Give a function one observable purpose. Early exits for invalid inputs can keep the normal
path visible. Follow the caller's conventions for representing absence and failure. Both
must be distinguishable from a valid result such as zero or an empty collection.

Plain values suffice for data. A type with methods makes sense when it owns state or enforces
an invariant. Prefer immutable inputs and snapshots. Where updates happen in place, check
types and ranges before changing state, including constraints that span fields. Make resource
lifetimes explicit.

Keep helpers internal. Annotate public inputs and results where supported. Preserve import
paths, parameter names used by callers, defaults and serialized keys. At language boundaries,
translate names and encodings along with units and errors. Leave external callbacks and
generated identifiers intact.

Prefer the standard library or an existing dependency. Import only what you use, following
local grouping unless registration depends on import order. Give each fixed limit one name.
The module that owns configuration should pass validated values inward.

Catch errors where you can recover or add context. Preserve the cause and explain what the
failure means for the caller, including how to proceed. Log it once without private values.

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

A consistency pass stays within the agreed scope and leaves module ownership and file locations
alone. Review naming suggestions against the domain and public callers before changing an
identifier. Check the diff for accidental API changes.

In final verification, run applicable style and consumer checks, including markdownlint
for documentation if configured. A read-only standards check can catch whitespace errors
or broken links.

## Commit subjects

For a subject alone, read the relevant diff and return just the requested line. Leave Git
untouched. For edits with user or project commit permission, review the working tree and
stage only owned changes. Check the entire staged diff against one reversible purpose,
including related tests and docs. Commit locally and confirm the patch before independent
work. Preserve existing staged work. Continue without renewed permission or early tests.
Review the introduced range at final verification. Further Git actions need separate authority.

Use one imperative sentence in sentence
case. Count Unicode code points before the line ending. The hard limit is 72, including
spaces. Rewrite a long subject or reconsider unrelated changes. Never truncate it.

Prefer `Preserve learning state when feedback validation fails` to `Fixed bugs`.
Give the specific outcome. Omit generic claims, promotional wording and lists of edits.
Avoid unnecessary product names or versions. Keep meaningful identifiers such as `loadState`
and `config.toml` intact. A release commit can say `Prepare release 0.4.0`.

Use a single line without surrounding whitespace or terminal punctuation. Omit Conventional
Commit prefixes, emoji and decoration. An issue number alone cannot describe the change.
Retain required trailers and signatures. Keep Git's merge or revert form when it accurately
names the operation. Reserve `fixup!` and `squash!` for real autosquash targets. Generated
subjects have the same length limit. Review the resulting history for accuracy.
