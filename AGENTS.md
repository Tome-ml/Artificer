# Working on Artificer

Use the simplest reliable method to solve the problem. Explain enough for another developer to check or repeat the work.

## Make skills portable

- Give each skill one job, described with a concrete verb and a named decision or deliverable.
- A skill must work when copied on its own. Do not require this file, another skill, or a prescribed sequence.
- Put it in `skills/<name>/SKILL.md`. Use only `name` and `description` in the YAML header, with the name matching its folder exactly.
- Keep application code, data, and environment setup in the consuming project. Add supporting files only for a recurring task that benefits from them.

## Write for the reader

Lead with the answer or action. Write plain, precise technical prose. Explain essential terms and cut repetition.

- For documentation, show a minimal working example and its expected result. Explain a likely failure and how to recover.
- For results, report counts and units with a useful comparison. Separate observations from estimates and planned work. State what remains unknown.
- For errors, explain the effect and the next action: "The log has no timestamps. Turn on event timing and rerun to measure delays."
- Prefer clear names in code. Keep comments for intent or constraints the code can't express. Preserve license notices and required tool directives.

## Check a change

1. Read the affected files and existing tools before editing. Reuse code, keep changes local, and preserve correctness checks. Add a dependency only for a demonstrated recurring need.
2. Check revised skills against a realistic request and a nearby task that belongs elsewhere. Test each skill on its own. Distinguish file validation from observed assistant behavior.
3. Check the manifest, folder names, links, and examples. Build release packages twice from the same source snapshot. Exclude private data and local settings.
4. Report the change, actual test results, and anything not verified. Never claim an unrun check passed.
