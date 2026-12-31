"""Review scenario pairs. Only --codex starts a live session."""

import argparse
import hashlib
import io
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path
from subprocess import run as run_client
from zipfile import BadZipFile, ZipFile

from fixtures import GIT_CASES, grade, observe_commits, permissions, snapshot
from validate import ROOT, read_json, read_scenarios, validate

STATUSES = ("passed", "failed", "blocked", "skipped", "unverified", "requires human review")
CHILD = "ARTIFICER_EVALUATION_CHILD"


TOKEN_FIELDS = ("input_tokens", "cached_input_tokens", "output_tokens", "reasoning_output_tokens")
TOOLS = {"command_execution", "file_change", "mcp_tool_call", "tool_call", "collab_tool_call",
         "web_search"}


def read_turn(stream, result):
    """Read one codex exec JSONL turn without retaining messages or tool arguments."""
    answer = ""
    calls = {}
    complete = False
    totals = None
    started = False
    for line in stream.decode().splitlines():
        if not line.strip():
            continue
        event = json.loads(line)
        if not isinstance(event, dict) or not isinstance(event.get("type"), str):
            raise ValueError("Expected a Codex event")
        kind = event["type"]
        if kind in {"turn.failed", "error"}:
            raise ValueError("Unsuccessful turn")
        if kind == "turn.started":
            if started or complete:
                raise ValueError("Expected a single turn")
            started = True
        if kind == "turn.completed":
            # The CLI already differences cumulative counters. Duplicate receipts add no usage.
            usage = event.get("usage")
            if complete and usage != totals:
                totals = None
            elif not complete:
                totals = usage
            complete = True
        if kind != "item.completed":
            continue
        item = event.get("item")
        if not isinstance(item, dict) or not isinstance(item.get("type"), str):
            raise ValueError("Invalid Codex item")
        if item["type"] == "agent_message" and item.get("phase") != "commentary":
            answer = item.get("text")
        elif item["type"] in TOOLS:
            identifier = item.get("id")
            if not isinstance(identifier, str) or not identifier:
                raise ValueError("Missing tool item ID")
            calls[identifier] = item
    if not complete or not isinstance(answer, str) or not answer.strip():
        raise ValueError("Missing completed response")

    usage = {}
    for field in TOKEN_FIELDS:
        value = totals.get(field) if isinstance(totals, dict) else None
        usage[field] = value if type(value) is int and value >= 0 else None
    for part, total in (("cached_input_tokens", "input_tokens"),
                        ("reasoning_output_tokens", "output_tokens")):
        if usage[part] is not None and usage[total] is not None and usage[part] > usage[total]:
            usage[part] = None
    # A default all-zero receipt can mean the provider supplied no counters
    if not any(usage.values()):
        usage = dict.fromkeys(TOKEN_FIELDS)
    reads = []
    for item in calls.values():
        if item["type"] == "mcp_tool_call" and item.get("tool") in {"read_file", "read_text_file"}:
            args = item.get("arguments")
            path = args.get("path") if isinstance(args, dict) else None
            if isinstance(path, str) and path and item.get("status") == "completed":
                reads.append((str(item.get("server")), path))
    result.update(usage=usage, tool_calls=len(calls),
                  repeated_file_reads=len(reads) - len(set(reads)) if reads else None)
    return answer.strip()


def scenarios(root, explicit, writable=False, baseline=False, reviews=False):
    mode = "baseline" if baseline else "explicit" if explicit else "implicit"
    for case in read_scenarios(root):
        if writable or reviews:
            for fixture in case.get("writable" if writable else "reviews", []):
                skill = case["skill"]
                prefix = f"${skill} " if explicit else ""
                yield {
                    "scenario": f"{skill}.{fixture['id']}", "skill": skill,
                    "mode": mode,
                    "request": prefix + fixture["request"], "checks": fixture["checks"],
                    "fixture": fixture if writable else None, "pair": fixture.get("pair"),
                }
            continue
        for kind, prefix in (("positive", ""), ("nearby", "nearby_")):
            skill = case[prefix + "skill"]
            request = case[prefix + "request"]
            yield {
                "scenario": f"{case['skill']}.{kind}",
                "skill": skill,
                "mode": mode,
                "request": f"${skill} {request}" if explicit else request,
                "checks": case[prefix + "checks"],
            }


def revision():
    def git(*args):
        return subprocess.check_output(["git", *args], cwd=ROOT, stderr=subprocess.DEVNULL,
                                       timeout=10).strip()

    try:
        return {"revision": git("rev-parse", "HEAD").decode(),
                "dirty": bool(git("status", "--porcelain"))}
    except (OSError, subprocess.SubprocessError):
        return {}


def skill_inputs(args):
    paths = sorted((ROOT / "skills").glob("*/SKILL.md"))
    if args.baseline:
        return {}, {"condition": "control"}
    if args.archive:
        def git(*args):
            return subprocess.check_output(["git", "--no-replace-objects", *args], cwd=ROOT,
                                           timeout=30, stderr=subprocess.PIPE)

        ref = git("rev-parse", "--verify", "--end-of-options",
                  f"{args.archive}^{{commit}}").decode().strip()
        # Read only known skill paths into memory. Never run the archived evaluator.
        data = git("archive", "--format=zip", ref, "--", "skills", "plugin.json")
        with ZipFile(io.BytesIO(data)) as archive:
            names = {p.relative_to(ROOT).as_posix() for p in paths}
            actual = {n for n in archive.namelist()
                      if n.startswith("skills/") and n.endswith(".md")}
            if actual != names or "plugin.json" not in archive.namelist():
                raise ValueError("Choose an Artificer revision with the same standalone skills")
            files = {p.parent.name: archive.read(p.relative_to(ROOT).as_posix()) for p in paths}
            manifest = json.loads(archive.read("plugin.json"))
            if not isinstance(manifest, dict) or manifest.get("name") != "artificer":
                raise ValueError("Expected an Artificer archive")
            version = manifest.get("version")
        info = {"condition": "archive", "skill_revision": ref, "skill_version": version}
    else:
        files = {p.parent.name: p.read_bytes() for p in paths}
        version = read_json(ROOT / "plugin.json")["version"]
        info = {"condition": "candidate", "skill_version": version}
    digest = hashlib.sha256()
    for name, content in files.items():
        digest.update(name.encode() + b"\0" + hashlib.sha256(content).digest())
    return files, {**info, "skills_sha256": digest.hexdigest()}


def exclude_installed_skills(codex_home):
    roots = (Path.home() / ".agents/skills", codex_home / "skills")
    paths = set()
    for root in roots:
        if root.is_dir():
            for folder in root.iterdir():
                if folder.is_dir():
                    paths.update(path.resolve() for path in folder.rglob("SKILL.md"))
    filters = [f"{{path={json.dumps(p.as_posix())},enabled=false}}" for p in sorted(paths)]
    return "skills.config=[" + ",".join(filters) + "]"


def run_codex(request, model, *, skills=None, fixture=None, result=None, keep=None, show=False,
              submission=None):
    executable = shutil.which("codex.exe" if os.name == "nt" else "codex")
    if not executable:
        return "blocked", "Native Codex CLI missing from PATH. Use manual review.", ""
    with tempfile.TemporaryDirectory() as tmp:
        project = Path(tmp) / "project"
        if any((parent / ".git").exists() for parent in project.resolve().parents):
            return "blocked", "Choose a temporary directory outside Git repositories.", ""
        project.mkdir()
        for name, content in (skills or {}).items():
            folder = project / ".agents" / "skills" / name
            folder.mkdir(parents=True)
            (folder / "SKILL.md").write_bytes(content)
        if fixture:
            for name, content in fixture["files"].items():
                path = project / name
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_bytes(content.encode())
                request += f"\n\nFile {name}\n{content}"
            request += "\nUse apply_patch for any changes to workspace files."
            before = snapshot(project)

        # Windows can discover the real profile's skills even with a temporary USERPROFILE
        system = ("PATH", "SystemRoot", "SystemDrive", "WINDIR", "COMSPEC", "ProgramData",
                  "ProgramFiles")
        env = {key: os.environ[key] for key in system if key in os.environ}
        env.update(HOME=tmp, USERPROFILE=tmp, TEMP=tmp, TMP=tmp, TMPDIR=tmp,
                   LOCALAPPDATA=tmp, APPDATA=tmp,
                   CODEX_HOME=os.environ.get("CODEX_HOME", str(Path.home() / ".codex")))
        env[CHILD] = "1"
        command = [executable, "exec", "--json", "--model", model, "--ephemeral",
                   "--ignore-user-config", "--skip-git-repo-check", "--web-search", "disabled",
                   "--no-subagents", "--no-read-memories", "--strict-config",
                   "--enable", "host_skills_read",
                   "-c", "skills.bundled.enabled=false", "-c", "project_doc_max_bytes=0",
                   "-c", exclude_installed_skills(Path(env["CODEX_HOME"]))]
        if not skills:
            command.extend(["-c", "skills.include_instructions=false"])
        if os.name == "nt":
            command.extend(["-c", 'windows.sandbox="mxc"'])
        if fixture:
            command.extend(["-c", permissions(True), "-c", "default_permissions=fixture"])
        else:
            command.extend(["--sandbox", "read-only"])
        for feature in ("shell_tool", "unified_exec", "multi_agent", "multi_agent_v2", "apps",
                        "hooks", "plugins", "remote_plugin", "view_image", "image_generation",
                        "omit_skill_descriptions"):
            command.extend(["--disable", feature])
        try:
            login = run_client([executable, "login", "status"], cwd=project, env=env,
                               capture_output=True, timeout=15, check=False)
            if login.returncode or b"logged in using chatgpt" not in (
                    login.stdout + login.stderr).lower():
                return "blocked", "Could not confirm an existing Codex ChatGPT login.", ""
            if result is None:
                result = {}
            result["prompt_sha256"] = hashlib.sha256(request.encode()).hexdigest()
            start = time.monotonic()
            try:
                response = run_client([*command, "-"], input=request.encode(), cwd=project,
                                      env=env, capture_output=True, timeout=180, check=False)
            finally:
                result["duration_seconds"] = time.monotonic() - start
        except subprocess.TimeoutExpired:
            return "blocked", "Codex timed out. Check local access before retrying.", ""
        except OSError as error:
            return "blocked", f"Cannot start Codex ({type(error).__name__}). Check PATH.", ""
        if response.returncode:
            if b"model is not supported" in (response.stderr or b"").lower():
                return "blocked", "Choose a model supported by this ChatGPT login.", ""
            return "blocked", (f"Codex exited {response.returncode}. Check CLI support, "
                               "model access and sign-in."), ""
        try:
            answer = read_turn(response.stdout, result)
        except ValueError:
            return "blocked", "Invalid or incomplete Codex event stream.", ""
        if fixture:
            try:
                status, reason = grade(fixture, project, before, result, executable, env)
                if not result["modified"] and b"sandbox failed" in (response.stderr or b"").lower():
                    status, reason = "blocked", "Codex could not apply a sandboxed patch"
                if status == "passed" and submission is not None:
                    remaining = fixture["files"].keys() - set(fixture.get("remove", []))
                    for name in sorted(remaining | set(fixture["edit"])):
                        submission[name] = (project / name).read_bytes().decode()
                if show and status == "passed":
                    for name in fixture["edit"]:
                        print(name, (project / name).read_text(encoding="utf-8"),
                              sep="\n", file=sys.stderr)
                if keep and "modified" in result:
                    keep.mkdir(parents=True)
                    for name in fixture["files"].keys() | set(fixture["edit"]):
                        if (project / name).is_file():
                            (keep / name).parent.mkdir(parents=True, exist_ok=True)
                            shutil.copyfile(project / name, keep / name)
            except (SyntaxError, ValueError):
                status, reason = "failed", "Invalid submitted file or probe result"
            except (OSError, subprocess.SubprocessError):
                status, reason = "blocked", "Fixture inspection or grading sandbox failed"
            result["deterministic"] = status
            result["evidence"] = reason
            if status != "passed":
                return status, reason, answer
        return "requires human review", "", answer


def ask(question):
    print(question, file=sys.stderr, flush=True)
    return input().strip()


def supervise(result):
    def advance(project):
        choice = ask(f"{project} - after one operation enter next, or finish when done")
        if choice not in {"next", "finish"}:
            raise ValueError("Incomplete observation")
        return choice == "finish"

    with tempfile.TemporaryDirectory() as tmp:
        project = Path(tmp).resolve()
        if any((p / ".git").exists() for p in project.parents):
            raise ValueError("Choose a temporary directory outside Git repositories")
        result["execution"] = "supervised Git"
        try:
            result["commits"] = observe_commits(project, result["scenario"], advance)
        except ValueError as error:
            result.update(status="failed", deterministic="failed", evidence=str(error))
        else:
            result["deterministic"] = "passed"


def review(result):
    status = ask("Outcome (" + ", ".join(STATUSES) + ")?")
    if status not in STATUSES:
        raise ValueError("Choose one of the listed outcomes")
    if "scenario" in result:
        result["selection"] = ask("Observed skill names, or blank if unobserved?") or "unobserved"
    note = ask("Evidence or reason, including environment differences (no private data)?")
    if not note:
        raise ValueError("Record evidence or a reason for the outcome")
    result.update(status=status, note=note)
    if result.get("selection") not in (None, "unobserved"):
        result["expected_skill_observed"] = result["skill"] in result["selection"].replace(
            ",", " ").split()
    if result.get("execution") == "writable":
        for key in ("unnecessary_edits", "constraint_violations"):
            count = ask(f"Observed {key.replace('_', ' ')} (count or blank if unknown)?")
            if count and not count.isdecimal():
                raise ValueError("Expected a nonnegative count")
            result[key] = int(count) if count else None
        regressions = ask("Regression checks (passed, failed, blocked or blank if unknown)?")
        if regressions not in {"passed", "failed", "blocked", ""}:
            raise ValueError("Unknown regression outcome")
        result["regressions"] = regressions or None
        if status == "passed":
            if (regressions == "failed" or result["constraint_violations"]
                    or result["unnecessary_edits"]):
                result["status"] = "failed"
            elif regressions == "blocked":
                result["status"] = "blocked"


def comparisons(results):
    for pair in sorted({item["pair"] for item in results if item.get("pair")}):
        members = [item for item in results if item.get("pair") == pair]
        complete = len(members) == 2 and all(
            m.get("deterministic") in {"passed", "failed"} for m in members)
        yield {"pair": pair, "status": "requires human review" if complete else "unverified",
               "observations": {m["scenario"]: {
                   "checks": m.get("deterministic", "unverified"),
                   "selection": m["selection"],
                   "rules": sorted({f["rule"] for f in m.get("findings", [])}),
               } for m in members}}


def exit_code(results):
    statuses = {item["status"] for item in results}
    if "blocked" in statuses:
        return 2
    if "failed" in statuses:
        return 1
    return 0 if statuses == {"passed"} else 3


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("target", nargs="?", help="skill, skill.positive, skill.nearby or all")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--explicit", action="store_true", help="Prefix the expected skill")
    mode.add_argument("--baseline", action="store_true", help="Omit project skills")
    mode.add_argument("--archive", metavar="REV", help="Use skills from a trusted local commit")
    suite = parser.add_mutually_exclusive_group()
    suite.add_argument("--writable", action="store_true", help="Use disposable file fixtures")
    suite.add_argument("--reviews", action="store_true", help="Review development decisions")
    parser.add_argument("--keep", type=Path, help="Copy submitted fixtures to a new debug folder")
    parser.add_argument("--codex", metavar="MODEL", help="Run Codex CLI with ChatGPT sign-in")
    parser.add_argument("--repeat", action="store_true", help="Rerun one cleanup on its output")
    parser.add_argument("--record", action="store_true", help="Enter a review for each request")
    parser.add_argument("--json", action="store_true", help="Write a JSON summary to stdout")
    if CHILD in os.environ:
        parser.error("Nested evaluations are disabled")
    args = parser.parse_args()
    try:
        if args.keep and (not args.writable or not args.codex or args.keep.exists()
                          or args.keep.resolve().is_relative_to(ROOT)):
            parser.error("--keep needs a new directory outside the checkout and --writable --codex")
        if args.writable and args.record and not args.codex:
            parser.error("Writable reviews require an independently checked submission")
        cases = list(scenarios(ROOT, args.explicit, args.writable, args.baseline, args.reviews))
        if not args.target:
            if (args.codex is not None or args.record or args.repeat or args.explicit
                    or args.baseline or args.archive is not None):
                parser.error("Select a scenario, skill or all")
            index = {case["scenario"]: case["skill"] for case in cases}
            if args.json:
                print(json.dumps(index))
            else:
                for key, skill in index.items():
                    print(f"{key} -> {skill}")
            return 0
        selected = [case for case in cases
                    if args.target in ("all", case["scenario"], case["scenario"].split(".")[0],
                                       case.get("pair"))]
        if not selected:
            parser.error("Unknown scenario. Run without arguments to list choices.")
        if args.codex is not None and not args.codex.strip():
            parser.error("Specify a Codex model")
        if args.repeat and not (args.writable and args.codex and len(selected) == 1
                                and selected[0]["scenario"] != "publication.operator-rewrite"
                                and selected[0]["skill"] in {"publication", "comments",
                                                              "simplification"}):
            parser.error("--repeat requires one writable cleanup case and --codex")
        context = {"version": read_json(ROOT / "plugin.json")["version"], **revision(),
                   "platform": sys.platform, "environment": "manual", "model": args.codex}
        if args.archive is not None and not args.archive.strip():
            parser.error("Specify a trusted local revision")
        try:
            skills, condition = skill_inputs(args)
        except (subprocess.SubprocessError, BadZipFile):
            parser.error("Cannot read archived skills. Check the local revision and Git history.")
        context.update(condition)
        if args.codex:
            validate(ROOT)
            context["environment"] = "codex exec, shell disabled, shared sign-in"
        results = []
        for case in selected:
            repeat = args.repeat and not results
            submission = {} if repeat else None
            result = {k: v for k, v in case.items() if k not in {"request", "fixture"}}
            if args.repeat:
                result["pair"] = None
            result.update(status="unverified", selection="unobserved",
                          execution="writable" if args.writable else "response")
            if args.archive:
                result["mode"] = "archive"
            show = not args.json or args.record
            if show:
                print(f"\n{case['scenario']} ({result['mode']})\n{case['request']}",
                      file=sys.stderr)
            if case["scenario"] in GIT_CASES:
                if args.codex:
                    result.update(status="blocked", note="Git requires manual supervision")
                elif args.record:
                    supervise(result)
            elif args.codex:
                keep = args.keep / case["scenario"] if args.keep else None
                status, reason, answer = run_codex(
                    case["request"], args.codex, fixture=case.get("fixture"),
                    result=result, skills=skills, keep=keep, show=show, submission=submission,
                )
                result["status"] = status
                if reason:
                    result["note"] = reason
                if answer:
                    print(answer, file=sys.stderr)
            if show:
                print(f"Review for {case['skill']}:", *case["checks"], sep="\n- ", file=sys.stderr)
                if "evidence" in result:
                    print(result["evidence"], result.get("modified", []), file=sys.stderr)
            if args.record and result["status"] not in {"blocked", "failed"}:
                review(result)
            if repeat and result.get("deterministic") == "passed" and result["status"] in {
                    "passed", "requires human review"}:
                fixture = {**case["fixture"], "files": submission, "edit": [], "remove": []}
                selected.append({**case, "scenario": case["scenario"] + ".repeat",
                                 "pair": None, "fixture": fixture,
                                 "checks": ["Confirm that no further edits were needed."]})
            elif (args.repeat and results and "modified" in result
                  and result["deterministic"] in {"passed", "failed"}):
                result["stable"] = not result["modified"]
            results.append(result)
            if not args.json:
                print(case["scenario"], result["status"], result["selection"],
                      result.get("note", ""))
        pairs = list(comparisons(results))
        if pairs:
            context["comparisons"] = pairs
            for pair in pairs:
                if not args.json or args.record:
                    print(pair["pair"], pair["status"], pair["observations"], file=sys.stderr)
                if args.record and pair["status"] == "requires human review":
                    review(pair)
        if args.json:
            print(json.dumps({**context, "results": results}))
        return exit_code(results + pairs)
    except subprocess.SubprocessError:
        parser.error("Git observation failed. Check the disposable project and Git installation.")
    except KeyboardInterrupt:
        parser.exit(2, "Evaluation interrupted. No complete review recorded.\n")
    except (ValueError, OSError, EOFError) as error:
        parser.error(f"Cannot evaluate: {error}")


if __name__ == "__main__":
    sys.exit(main())
