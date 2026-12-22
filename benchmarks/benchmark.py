"""Offline benchmark: Agent-Brain vs a manual grep/cat workflow.

Measures deterministic, reproducible quantities on synthetic data:
- bytes loaded to recover project context and find a recorded decision
- wall-clock time for that recovery
- estimated tokens (bytes/4) and optional estimated cost at a stated price
- structural continuity checks (state persistence, duplicate cycle guard, per-session logs)

No network, model provider or paid call is used. See benchmarks/README.md.
"""
from __future__ import annotations

import argparse
import json
import os
import pathlib
import shutil
import statistics
import subprocess
import sys
import tempfile
import time

SOURCE = pathlib.Path(__file__).resolve().parents[1]
PROJECTS = 5
TARGET = 3
DECISION = "DEC-3-001"
PROJECT_NAME = "Benchmark Project 3"
SESSIONS = ("bench-session-a", "bench-session-b")


def run(command: list[str], cwd: pathlib.Path | None = None) -> subprocess.CompletedProcess[str]:
    return subprocess.run(command, cwd=cwd, capture_output=True, text=True, timeout=120)


def check(result: subprocess.CompletedProcess[str], label: str) -> subprocess.CompletedProcess[str]:
    if result.returncode:
        raise RuntimeError(f"{label} failed ({result.returncode}): {result.stdout}\n{result.stderr}")
    return result


def build_instance(base: pathlib.Path) -> pathlib.Path:
    target = base / "instance"
    shutil.copytree(
        SOURCE,
        target,
        dirs_exist_ok=True,
        ignore=shutil.ignore_patterns(".git", "__pycache__", "*.pyc", ".DS_Store", ".venv", ".local"),
    )
    check(run(["git", "init", "-q", "-b", "main"], target), "git init")
    check(run(["git", "config", "user.name", "Synthetic Benchmark"], target), "git config name")
    check(run(["git", "config", "user.email", "synthetic@example.invalid"], target), "git config email")
    check(run(["git", "add", "."], target), "git add bootstrap")
    check(run(["git", "commit", "-qm", "Initialize synthetic benchmark instance"], target), "git commit bootstrap")
    for index in range(1, PROJECTS + 1):
        project_id = f"bench-{index}"
        check(
            run(
                [
                    sys.executable, "bin/new-project.py", project_id, f"Benchmark Project {index}",
                    "--alias", f"bench alias {index}", "--workspace-key", f"bench-ws-{index}",
                    "--activate", "--confirm-private",
                ],
                target,
            ),
            f"register {project_id}",
        )
        folder = target / "brain" / project_id
        (folder / "_index.md").write_text(
            f"# Benchmark Project {index}\n\nSynthetic project used only for the offline benchmark.\n",
            encoding="utf-8",
        )
        (folder / "OBJECTIVES.md").write_text(
            f"OBJ-{index}-001: Complete synthetic task {index}. Success: deterministic local check.\n",
            encoding="utf-8",
        )
        (folder / "decisions.md").write_text(
            f"DEC-{index}-001: Use the synthetic local workflow for project {index}. Status: approved in fixture.\n",
            encoding="utf-8",
        )
        (folder / "BACKLOG.md").write_text(
            f"TASK-{index}-001: Verify fixture {index}. TASK-{index}-002: Archive fixture {index}.\n",
            encoding="utf-8",
        )
        for name in ("ROADMAP", "COMMITMENTS", "BLOCKERS", "METRICS", "OPERATIONS"):
            (folder / f"{name}.md").write_text(f"Synthetic {name} for project {index}.\n", encoding="utf-8")
        (folder / "log" / "README.md").write_text("# Session logs\n", encoding="utf-8")
        check(run(["git", "add", "."], target), "git add project")
        check(run(["git", "commit", "-qm", f"Add {project_id}"], target), "git commit project")
    return target


def baseline_discover_and_read(target: pathlib.Path) -> tuple[int, str]:
    """Manual path: scan project indexes, then read every document of the match."""
    total = 0
    matched: pathlib.Path | None = None
    for index_file in sorted((target / "brain").glob("*/_index.md")):
        data = index_file.read_bytes()
        total += len(data)
        if PROJECT_NAME in data.decode("utf-8"):
            matched = index_file.parent
            break
    if matched is None:
        raise RuntimeError("baseline could not find project")
    text = ""
    for doc in sorted(matched.glob("*.md")):
        data = doc.read_bytes()
        total += len(data)
        text += data.decode("utf-8")
    return total, text


def measure_with(target: pathlib.Path, state: pathlib.Path) -> dict:
    state.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    start = time.perf_counter()
    selected = check(
        run(
            [
                sys.executable, "bin/brain.py", "select", f"bench-{TARGET}", "--session", "bench",
                "--state", str(state),
            ],
            target,
        ),
        "brain.py select",
    )
    read = check(run([sys.executable, "bin/brain.py", "read", "--state", str(state)], target), "brain.py read")
    elapsed = time.perf_counter() - start
    payload = json.loads(read.stdout)
    ok = payload["project"]["id"] == f"bench-{TARGET}" and DECISION in json.dumps(payload["documents"])
    return {"elapsed_s": elapsed, "bytes": len(read.stdout.encode("utf-8")), "success": ok,
            "selected": payload["project"]["id"], "select_stdout_bytes": len(selected.stdout.encode("utf-8"))}


def measure_without(target: pathlib.Path) -> dict:
    start = time.perf_counter()
    loaded, text = baseline_discover_and_read(target)
    elapsed = time.perf_counter() - start
    return {"elapsed_s": elapsed, "bytes": loaded, "success": DECISION in text}


def measure_resume_with(target: pathlib.Path, state: pathlib.Path) -> dict:
    start = time.perf_counter()
    read = check(run([sys.executable, "bin/brain.py", "read", "--state", str(state)], target), "resume read")
    elapsed = time.perf_counter() - start
    return {"elapsed_s": elapsed, "bytes": len(read.stdout.encode("utf-8")),
            "success": f"bench-{TARGET}" in read.stdout and DECISION in read.stdout}


def measure_resume_without(target: pathlib.Path) -> dict:
    start = time.perf_counter()
    loaded, text = baseline_discover_and_read(target)
    elapsed = time.perf_counter() - start
    return {"elapsed_s": elapsed, "bytes": loaded, "success": DECISION in text}


def measure_logging_with(target: pathlib.Path, state_dir: pathlib.Path) -> dict:
    start = time.perf_counter()
    for session in SESSIONS:
        session_state = state_dir / f"{session}.json"
        check(
            run(
                [
                    sys.executable, "bin/brain.py", "select", f"bench-{TARGET}", "--session", session,
                    "--state", str(session_state),
                ],
                target,
            ),
            "select for log",
        )
        for phase in ("start", "close"):
            check(
                run(
                    [
                        sys.executable, "bin/brain.py", "log", "--state", str(session_state),
                        "--phase", phase, "--result", f"Synthetic {phase} {session}",
                        "--evidence", "benchmarks/benchmark.py", "--timezone", "Etc/UTC",
                    ],
                    target,
                ),
                "brain.py log",
            )
    elapsed = time.perf_counter() - start
    log_files = sorted((target / "brain" / f"bench-{TARGET}" / "log").glob("*.md"))
    bodies = [path.read_text(encoding="utf-8") for path in log_files if path.name != "README.md"]
    success = len(bodies) == 2 and all(any(session in body for body in bodies) for session in SESSIONS)
    return {"elapsed_s": elapsed, "success": success, "log_files": len(bodies)}


def measure_logging_without(target: pathlib.Path) -> dict:
    start = time.perf_counter()
    log = target / "brain" / f"bench-{TARGET}" / "log" / "sessions.md"
    for session in SESSIONS:
        for phase in ("start", "close"):
            with log.open("a", encoding="utf-8") as handle:
                handle.write(f"## {session} {phase}\nSynthetic {phase} {session}\n")
    elapsed = time.perf_counter() - start
    body = log.read_text(encoding="utf-8")
    success = all(session in body for session in SESSIONS)
    return {"elapsed_s": elapsed, "success": success, "log_files": 1}


def measure_duplicate_cycle_with(target: pathlib.Path, base: pathlib.Path, rep: int) -> dict:
    config = base / f"runtime-config-{rep}.json"
    data = json.loads((target / "global/asistente/config.simulated.json").read_text(encoding="utf-8"))
    config.write_text(json.dumps(data), encoding="utf-8")
    state = base / f"runtime-state-{rep}"
    args = [sys.executable, "global/asistente/runtime.py", "morning", "--config", str(config),
            "--state", str(state), "--now", "2026-01-01T07:00:00+00:00"]
    start = time.perf_counter()
    first = run(args, target)
    second = run(args, target)
    elapsed = time.perf_counter() - start
    return {"elapsed_s": elapsed, "first_ok": first.returncode == 0,
            "duplicate_blocked": first.returncode == 0 and second.returncode != 0}


def measure_duplicate_cycle_without(target: pathlib.Path, base: pathlib.Path, rep: int) -> dict:
    """A manual workflow re-runs the same command; nothing blocks the duplicate."""
    marker = base / f"manual-run-{rep}.txt"
    command = [sys.executable, "-c", "import pathlib,sys; p=pathlib.Path(sys.argv[1]); "
               "p.write_text((p.read_text() if p.exists() else '') + 'run\\n'); print('done')", str(marker)]
    start = time.perf_counter()
    first = run(command)
    second = run(command)
    elapsed = time.perf_counter() - start
    runs = len(marker.read_text().splitlines()) if marker.exists() else 0
    return {"elapsed_s": elapsed, "first_ok": first.returncode == 0,
            "duplicate_blocked": False, "recorded_runs": runs}


def aggregate(samples: list[float]) -> dict:
    return {
        "runs": len(samples),
        "median": statistics.median(samples),
        "mean": statistics.mean(samples),
        "min": min(samples),
        "max": max(samples),
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--repetitions", type=int, default=5)
    parser.add_argument("--price-per-million", type=float, default=3.0,
                        help="Hypothetical USD per 1M input tokens for cost illustration only")
    parser.add_argument("--output", help="Write raw JSON results to this path")
    args = parser.parse_args()
    if args.repetitions < 1:
        parser.error("repetitions must be >= 1")
    with tempfile.TemporaryDirectory(prefix="agent-brain-bench-") as temporary:
        base = pathlib.Path(temporary)
        target = build_instance(base)
        state_dir = base / "state"
        state_dir.mkdir(mode=0o700)
        samples: dict[str, list[dict]] = {
            "with_project_recovery": [], "without_project_recovery": [],
            "with_session_resume": [], "without_session_resume": [],
            "with_logging": [], "without_logging": [],
            "with_duplicate_cycle": [], "without_duplicate_cycle": [],
        }
        def reset_logs() -> None:
            for folder in (target / "brain").glob("bench-*/log"):
                for extra in list(folder.glob("*.md")):
                    if extra.name != "README.md":
                        extra.unlink()

        for rep in range(args.repetitions):
            reset_logs()
            state = state_dir / f"state-{rep}.json"
            samples["with_project_recovery"].append(measure_with(target, state))
            samples["without_project_recovery"].append(measure_without(target))
            samples["with_session_resume"].append(measure_resume_with(target, state))
            samples["without_session_resume"].append(measure_resume_without(target))
            reset_logs()
            samples["with_logging"].append(measure_logging_with(target, state_dir))
            reset_logs()
            samples["without_logging"].append(measure_logging_without(target))
            samples["with_duplicate_cycle"].append(measure_duplicate_cycle_with(target, base, rep))
            samples["without_duplicate_cycle"].append(measure_duplicate_cycle_without(target, base, rep))

    def context_summary(key: str) -> dict:
        entries = samples[key]
        return {
            "success_rate": sum(1 for item in entries if item.get("success")) / len(entries),
            "bytes": aggregate([item["bytes"] for item in entries]),
            "elapsed_s": aggregate([item["elapsed_s"] for item in entries]),
        }

    summary = {}
    for name in ("project_recovery", "session_resume"):
        with_data = context_summary(f"with_{name}")
        without_data = context_summary(f"without_{name}")
        for label, data in (("with", with_data), ("without", without_data)):
            data["estimated_tokens_bytes_per_4"] = round(data["bytes"]["median"] / 4)
            data["estimated_cost_usd_at_price"] = round(
                data["estimated_tokens_bytes_per_4"] / 1_000_000 * args.price_per_million, 8
            )
        summary[name] = {"with_agent_brain": with_data, "without_agent_brain": without_data}
    summary["logging"] = {
        label: {
            "success_rate": sum(1 for item in samples[f"with_logging" if label == "with_agent_brain" else "without_logging"] if item["success"]) / args.repetitions,
            "median_elapsed_s": statistics.median(
                [item["elapsed_s"] for item in samples["with_logging" if label == "with_agent_brain" else "without_logging"]]
            ),
        }
        for label in ("with_agent_brain", "without_agent_brain")
    }
    summary["duplicate_cycle_guard"] = {
        "with_agent_brain": {
            "blocked_rate": sum(1 for item in samples["with_duplicate_cycle"] if item["duplicate_blocked"]) / args.repetitions,
            "first_run_ok": all(item["first_ok"] for item in samples["with_duplicate_cycle"]),
        },
        "without_agent_brain": {
            "blocked_rate": 0.0,
            "recorded_runs_per_rep": [item["recorded_runs"] for item in samples["without_duplicate_cycle"]],
        },
    }
    result = {
        "generated_at_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "repetitions": args.repetitions,
        "projects": PROJECTS,
        "target_project": f"bench-{TARGET}",
        "decision": DECISION,
        "price_per_million_assumption_usd": args.price_per_million,
        "summary": summary,
        "raw": samples,
    }
    text = json.dumps(result, indent=2, ensure_ascii=False)
    if args.output:
        path = pathlib.Path(args.output)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text + "\n", encoding="utf-8")
    print(text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
