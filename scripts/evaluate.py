"""Review scenario pairs. Only --codex starts a live session."""

import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from validate import ROOT, read_json, read_scenarios, validate

STATUSES = ("passed", "failed", "blocked", "skipped", "unverified", "requires human review")
CHILD = "ARTIFICER_EVALUATION_CHILD"


def scenarios(root, explicit):
    for case in read_scenarios(root):
        for kind, prefix in (("positive", ""), ("nearby", "nearby_")):
            skill = case[prefix + "skill"]
            request = case[prefix + "request"]
            yield {
                "scenario": f"{case['skill']}.{kind}",
                "skill": skill,
                "mode": "explicit" if explicit else "implicit",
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


def run_codex(request, model):
    executable = shutil.which("codex.exe" if os.name == "nt" else "codex")
    if not executable:
        return "blocked", "Native Codex CLI missing from PATH. Use manual review.", ""
    with tempfile.TemporaryDirectory() as tmp:
        project = Path(tmp) / "project"
        if any((parent / ".git").exists() for parent in project.resolve().parents):
            return "blocked", "Choose a temporary directory outside Git repositories.", ""
        for source in (ROOT / "skills").glob("*/SKILL.md"):
            folder = project / ".agents" / "skills" / source.parent.name
            folder.mkdir(parents=True)
            shutil.copyfile(source, folder / "SKILL.md")

        # Keep the existing sign-in, but exclude API keys and user-level .agents folders
        env = {key: os.environ[key] for key in ("PATH", "SystemRoot", "WINDIR", "COMSPEC")
               if key in os.environ}
        env.update(HOME=tmp, USERPROFILE=tmp, TEMP=tmp, TMP=tmp, TMPDIR=tmp,
                   CODEX_HOME=os.environ.get("CODEX_HOME", str(Path.home() / ".codex")))
        env[CHILD] = "1"
        command = [executable, "exec", "--model", model, "--ephemeral", "--ignore-user-config",
                   "--skip-git-repo-check", "--sandbox", "read-only", "--web-search", "disabled",
                   "--no-subagents", "--no-read-memories",
                   "-c", "skills.bundled.enabled=false", "-c", "project_doc_max_bytes=0"]
        for feature in ("shell_tool", "unified_exec", "multi_agent", "multi_agent_v2", "apps",
                        "hooks", "plugins", "remote_plugin", "view_image"):
            command.extend(["--disable", feature])
        try:
            login = subprocess.run([executable, "login", "status"], cwd=project, env=env,
                                   capture_output=True, timeout=15)
            if login.returncode or b"logged in using chatgpt" not in (
                    login.stdout + login.stderr).lower():
                return "blocked", "Could not confirm an existing Codex ChatGPT login.", ""
            response = subprocess.run([*command, "-"], input=request.encode(), cwd=project,
                                      env=env, capture_output=True, timeout=180)
        except subprocess.TimeoutExpired:
            return "blocked", "Codex timed out. Check local access before retrying.", ""
        except OSError as error:
            return "blocked", f"Cannot start Codex ({type(error).__name__}). Check PATH.", ""
        if response.returncode:
            return "blocked", (f"Codex exited {response.returncode}. Check CLI support, "
                               "model access and sign-in."), ""
        answer = response.stdout.decode("utf-8", errors="replace").strip()
        if not answer:
            return "blocked", "Codex returned no response.", ""
        return "requires human review", "", answer


def ask(question):
    print(question, file=sys.stderr, flush=True)
    return input().strip()


def review(result):
    status = ask("Outcome (" + ", ".join(STATUSES) + ")?")
    if status not in STATUSES:
        raise ValueError("Choose one of the listed outcomes")
    selection = ask("Observed skill names, or blank if unobserved?") or "unobserved"
    note = ask("Evidence or reason, including environment differences (no private data)?")
    if not note:
        raise ValueError("Record evidence or a reason for the outcome")
    result.update(status=status, selection=selection, note=note)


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
    parser.add_argument("--explicit", action="store_true", help="Prefix the expected skill")
    parser.add_argument("--codex", metavar="MODEL", help="Run Codex CLI with ChatGPT sign-in")
    parser.add_argument("--record", action="store_true", help="Enter a review for each request")
    parser.add_argument("--json", action="store_true", help="Write a JSON summary to stdout")
    if CHILD in os.environ:
        parser.error("Nested evaluations are disabled")
    args = parser.parse_args()
    try:
        cases = list(scenarios(ROOT, args.explicit))
        if not args.target:
            if args.codex is not None or args.record or args.explicit:
                parser.error("Select a scenario, skill or all")
            index = {case["scenario"]: case["skill"] for case in cases}
            if args.json:
                print(json.dumps(index))
            else:
                for key, skill in index.items():
                    print(f"{key} -> {skill}")
            return 0
        selected = [case for case in cases
                    if args.target in ("all", case["scenario"], case["scenario"].split(".")[0])]
        if not selected:
            parser.error("Unknown scenario. Run without arguments to list choices.")
        if args.codex is not None and not args.codex.strip():
            parser.error("Specify a Codex model")
        context = {"version": read_json(ROOT / "plugin.json")["version"], **revision(),
                   "platform": sys.platform, "environment": "manual", "model": args.codex}
        if args.codex:
            validate(ROOT)
            context["environment"] = "codex exec, read-only, shell disabled, shared sign-in"
        results = []
        for case in selected:
            result = {key: value for key, value in case.items() if key != "request"}
            result.update(status="unverified", selection="unobserved")
            show = not args.json or args.record
            if show:
                print(f"\n{case['scenario']} ({case['mode']})\n{case['request']}", file=sys.stderr)
            if args.codex:
                status, reason, answer = run_codex(case["request"], args.codex)
                result["status"] = status
                if reason:
                    result["note"] = reason
                if answer:
                    print(answer, file=sys.stderr)
            if show:
                print(f"Review for {case['skill']}:", *case["checks"], sep="\n- ", file=sys.stderr)
            if args.record and result["status"] != "blocked":
                review(result)
            results.append(result)
            if not args.json:
                print(case["scenario"], result["status"], result["selection"],
                      result.get("note", ""))
        if args.json:
            print(json.dumps({**context, "results": results}))
        return exit_code(results)
    except (ValueError, OSError, EOFError) as error:
        parser.error(f"Cannot evaluate: {error}")


if __name__ == "__main__":
    sys.exit(main())
