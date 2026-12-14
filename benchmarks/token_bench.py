"""Measure what vibe-foundation's maps and reading rule save in tokens.

Runs the same tasks with fresh Claude Code agents on two copies of a project:

  with     the project as it is (root CLAUDE.md map + reading rule, folder maps)
  without  the same code with the maps removed: no CLAUDE.md, no folder
           README.md maps (the root README.md is kept, as any project has one),
           and every __init__.py docstring emptied

Each run is `claude -p` in a fresh session, with user hooks and MCP servers
turned off, and its token usage and cost are read from the JSON result.

Read-only: agents get only Read, Grep, Glob and LS; editing tools and the shell
are refused. Agents work on temporary copies, and every run checks that the
copy is unchanged. Spending is capped per run (--run-budget) and in total
(--budget): no new run starts once the total reaches the cap.

Usage (from any folder; needs the `claude` command, signed in):
    python token_bench.py --src C:\\amberMemory --out results --runs 3

Standard library only. The project at --src is copied, never changed.
"""

from __future__ import annotations

import argparse
import csv
import json
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
TASKS_FILE = HERE / "tasks.json"

# Folder maps that the "without" copy loses. The root README.md stays.
SKIP_COPY = {".git", "__pycache__", ".venv", "venv", "node_modules"}


def copy_project(src: Path, dest: Path) -> None:
    shutil.copytree(src, dest, ignore=lambda d, names: [n for n in names if n in SKIP_COPY])


def strip_maps(root: Path) -> list[str]:
    removed = []
    claude_md = root / "CLAUDE.md"
    if claude_md.exists():
        claude_md.unlink()
        removed.append("CLAUDE.md")
    for readme in root.rglob("README.md"):
        if readme.parent != root:
            removed.append(str(readme.relative_to(root)))
            readme.unlink()
    for init in root.rglob("__init__.py"):
        text = init.read_text(encoding="utf-8")
        stripped = strip_docstring(text)
        if stripped != text:
            init.write_text(stripped, encoding="utf-8")
            removed.append(f"{init.relative_to(root)} (docstring)")
    return removed


def strip_docstring(text: str) -> str:
    body = text.lstrip()
    for quote in ('"""', "'''"):
        if body.startswith(quote):
            end = body.find(quote, 3)
            if end != -1:
                return body[end + 3:].lstrip("\n")
    return text


def git_snapshot(root: Path) -> None:
    run = lambda *args: subprocess.run(["git", *args], cwd=root, check=True,
                                       capture_output=True)
    run("init", "-q")
    run("add", "-A")
    run("-c", "user.name=bench", "-c", "user.email=bench@example.invalid",
        "commit", "-qm", "snapshot")


def run_agent(workdir: Path, prompt: str, model: str, tools: str,
              run_budget: float) -> dict:
    cmd = [
        shutil.which("claude") or "claude", "-p", prompt,
        "--output-format", "json",
        "--model", model,
        "--setting-sources", "project",
        "--strict-mcp-config",
        "--no-session-persistence",
        "--max-budget-usd", str(run_budget),
        "--allowedTools", tools,
        "--disallowedTools",
        "Edit Write MultiEdit NotebookEdit Bash WebSearch WebFetch Agent Task",
    ]
    started = time.time()
    proc = subprocess.run(cmd, cwd=workdir, capture_output=True, text=True,
                          encoding="utf-8")
    elapsed = time.time() - started
    try:
        data = json.loads(proc.stdout)
    except json.JSONDecodeError:
        data = {"is_error": True, "result": (proc.stdout + proc.stderr)[-2000:]}
    data["_elapsed_s"] = round(elapsed, 1)
    return data


def changed_files(workdir: Path) -> list[str]:
    out = subprocess.run(["git", "diff", "--name-only"], cwd=workdir,
                         capture_output=True, text=True).stdout
    return [line for line in out.splitlines() if line]


def reset(workdir: Path) -> None:
    subprocess.run(["git", "checkout", "-q", "--", "."], cwd=workdir, check=True)
    subprocess.run(["git", "clean", "-qfd"], cwd=workdir, check=True)


def score(task: dict, answer: str) -> bool:
    text = answer.replace("\\", "/")
    return all(part in text for part in task["expect_in_answer"])


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--src", required=True, type=Path)
    parser.add_argument("--out", default="results", type=Path)
    parser.add_argument("--runs", default=3, type=int)
    parser.add_argument("--model", default="sonnet")
    parser.add_argument("--tasks", default="", help="comma-separated task ids")
    parser.add_argument("--budget", default=4.0, type=float, help="total USD cap")
    parser.add_argument("--run-budget", default=0.4, type=float, help="USD cap per run")
    args = parser.parse_args()

    tasks = json.loads(TASKS_FILE.read_text(encoding="utf-8"))
    if args.tasks:
        wanted = set(args.tasks.split(","))
        tasks = [t for t in tasks if t["id"] in wanted]
    args.out.mkdir(parents=True, exist_ok=True)

    work = Path(tempfile.mkdtemp(prefix="vf-bench-"))
    copies = {"with": work / "with", "without": work / "without"}
    for name, path in copies.items():
        copy_project(args.src, path)
    removed = strip_maps(copies["without"])
    for path in copies.values():
        git_snapshot(path)
    (args.out / "removed_in_without.txt").write_text("\n".join(removed), encoding="utf-8")

    rows = []
    spent = 0.0
    for run_no in range(1, args.runs + 1):
        for task in tasks:
            for condition in ("with", "without"):  # alternate to spread drift
                if spent >= args.budget:
                    print(f"Budget reached (${spent:.2f}); stopping.")
                    break
                workdir = copies[condition]
                data = run_agent(workdir, task["prompt"], args.model, task["tools"],
                                 args.run_budget)
                changed = changed_files(workdir)
                answer = str(data.get("result", ""))
                usage = data.get("usage", {})
                row = {
                    "task": task["id"], "condition": condition, "run": run_no,
                    "input_tokens": usage.get("input_tokens", 0),
                    "cache_creation_tokens": usage.get("cache_creation_input_tokens", 0),
                    "cache_read_tokens": usage.get("cache_read_input_tokens", 0),
                    "output_tokens": usage.get("output_tokens", 0),
                    "cost_usd": data.get("total_cost_usd", 0),
                    "turns": data.get("num_turns", 0),
                    "seconds": data["_elapsed_s"],
                    "correct": score(task, answer),
                    "files_changed": len(changed),
                    "error": bool(data.get("is_error")),
                }
                row["total_input_tokens"] = (row["input_tokens"] + row["cache_creation_tokens"]
                                             + row["cache_read_tokens"])
                rows.append(row)
                spent += float(row["cost_usd"] or 0)
                (args.out / f"{task['id']}_{condition}_{run_no}.json").write_text(
                    json.dumps({"row": row, "answer": answer, "changed": changed},
                               ensure_ascii=False, indent=2), encoding="utf-8")
                print(f"{task['id']:<4} {condition:<8} run {run_no}: "
                      f"{row['total_input_tokens']:>8} in, {row['output_tokens']:>6} out, "
                      f"${row['cost_usd']:.4f}, correct={row['correct']}, "
                      f"total ${spent:.2f}", flush=True)
                reset(workdir)

    if not rows:
        print("No runs completed.")
        return 1
    with open(args.out / "results.csv", "w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    shutil.rmtree(work, ignore_errors=True)
    print(f"Wrote {args.out / 'results.csv'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
