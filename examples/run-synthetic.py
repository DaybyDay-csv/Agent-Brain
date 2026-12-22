"""Build and exercise a complete offline synthetic Agent-Brain instance."""
from __future__ import annotations

import argparse
import json
import pathlib
import shutil
import subprocess
import sys

SOURCE = pathlib.Path(__file__).resolve().parents[1]


def run(root: pathlib.Path, *arguments: str) -> subprocess.CompletedProcess[str]:
    result = subprocess.run(
        [sys.executable, str(root / arguments[0]), *arguments[1:]],
        capture_output=True,
        text=True,
        timeout=60,
    )
    if result.returncode:
        raise RuntimeError(f"{arguments[0]} failed:\n{result.stdout}\n{result.stderr}")
    return result


def git(root: pathlib.Path, *arguments: str) -> None:
    subprocess.run(["git", "-C", str(root), *arguments], check=True, capture_output=True)


def commit(root: pathlib.Path, message: str) -> None:
    git(root, "add", ".")
    git(root, "-c", "user.name=Synthetic Operator", "-c", "user.email=synthetic@example.invalid", "commit", "-m", message)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--target", required=True, help="New directory outside the public checkout")
    args = parser.parse_args()
    target = pathlib.Path(args.target).expanduser().resolve()
    if target.is_relative_to(SOURCE) or target.exists():
        parser.error("Target must be a new directory outside the public checkout")
    state = target.parent / f"{target.name}-state"
    if state.exists():
        parser.error("Synthetic state path already exists")
    target.mkdir(parents=True)
    shutil.copytree(
        SOURCE,
        target,
        dirs_exist_ok=True,
        ignore=shutil.ignore_patterns(".git", "__pycache__", "*.pyc", ".DS_Store", ".venv", ".local"),
    )
    git(target, "init", "-b", "main")
    commit(target, "Initialize synthetic Agent-Brain")
    projects = (
        ("demo-studio", "Synthetic Studio", "studio", "studio-workspace", "demo-memory.md", "agent-a"),
        ("demo-ops", "Synthetic Operations", "operations", "ops-workspace", "demo-ops-memory.md", "agent-b"),
    )
    for project, name, alias, workspace, memory, _ in projects:
        run(
            target,
            "bin/new-project.py",
            project,
            name,
            "--alias",
            alias,
            "--workspace-key",
            workspace,
            "--activate",
            "--confirm-private",
        )
        with (target / "examples" / memory).open() as source:
            sections = source.read().split("## ")[1:]
        for section in sections:
            title, *body = section.splitlines()
            filename = title.strip().split(" — ")[0] + ".md"
            if filename == "Session log.md":
                continue
            (target / "brain" / project / filename).write_text("\n".join(body).strip() + "\n")
        with (target / "global/PORTFOLIO.md").open("a") as portfolio:
            portfolio.write(f"\n- {project}: {name}. Synthetic example only.\n")
        commit(target, f"Add {project}")
    selections = {}
    for project, _, alias, workspace, _, agent in projects:
        selection = state / f"{agent}.json"
        selection.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
        if agent == "agent-a":
            selected = run(target, "bin/brain.py", "select", alias, "--session", agent, "--state", str(selection))
        else:
            selected = run(
                target,
                "bin/brain.py",
                "select",
                "--workspace-key",
                workspace,
                "--session",
                agent,
                "--state",
                str(selection),
            )
        selections[agent] = json.loads(selected.stdout)["currentProject"]
        for phase in ("start", "close"):
            run(
                target,
                "bin/brain.py",
                "log",
                "--state",
                str(selection),
                "--phase",
                phase,
                "--result",
                f"Synthetic {phase} for {project}",
                "--evidence",
                "examples/run-synthetic.py",
                "--timezone",
                "Etc/UTC",
            )
    commit(target, "Record two synthetic agent sessions")
    recovered = json.loads(
        run(target, "bin/brain.py", "read", "--state", str(state / "agent-b.json")).stdout
    )
    if recovered["project"]["id"] != "demo-ops" or "DEC-001" not in recovered["documents"]["decisions.md"]:
        raise RuntimeError("Second agent did not recover project memory and decisions")
    operations = target / "brain/demo-ops/OPERATIONS.md"
    operations.write_text(
        operations.read_text(encoding="utf-8")
        + "\nSynthetic agent-b follow-up: checklist reviewed locally. No external action.\n",
        encoding="utf-8",
    )
    commit(target, "Agent B continues from recovered context")
    config = state / "config.json"
    data = json.loads((target / "global/asistente/config.simulated.json").read_text())
    data["permissions"]["write_brain"] = True
    config.write_text(json.dumps(data))
    reports = {}
    for phase, timestamp in (("morning", "07:00"), ("midday", "14:00"), ("evening", "22:00")):
        result = run(
            target,
            "global/asistente/runtime.py",
            phase,
            "--config",
            str(config),
            "--state",
            str(state / "runtime"),
            "--now",
            f"2026-01-01T{timestamp}:00+00:00",
        )
        report = json.loads(result.stdout)
        if report["coverage"] != "COMPLETE":
            raise RuntimeError(f"Synthetic coverage incomplete: {report}")
        reports[phase] = report["status"]
    approved = state / "approved.md"
    approved.write_text("# Synthetic evening review\n\nHuman-reviewed fixture. No real action approved.\n")
    run(
        target,
        "global/asistente/writer.py",
        "--state",
        str(state / "runtime"),
        "--config",
        str(config),
        "--review",
        "2026-01-01-evening",
        "--approve",
        "2026-01-01-evening",
        "--markdown",
        str(approved),
    )
    commit(target, "Write approved synthetic evening review")
    (target / "bin/README.md").write_text("Outdated synthetic copy\n")
    commit(target, "Simulate outdated template file")
    updated = run(
        target,
        "bin/update-template.py",
        "--source",
        str(SOURCE),
        "--confirm-private",
    )
    print(
        json.dumps(
            {
                "target": str(target),
                "state": str(state),
                "projects": [project[0] for project in projects],
                "agent_selections": selections,
                "agent_b_recovered": {
                    "project": recovered["project"]["id"],
                    "decision": "DEC-001",
                    "continuation_commit": "Agent B continues from recovered context",
                },
                "git_trace": subprocess.check_output(
                    ["git", "-C", str(target), "log", "--oneline"], text=True
                ).strip().splitlines(),
                "reviews": reports,
                "writer": "global/DAILY/2026-01-01.md",
                "update": json.loads(updated.stdout),
                "external_calls": 0,
                "published": False,
            },
            ensure_ascii=False,
            indent=2,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
