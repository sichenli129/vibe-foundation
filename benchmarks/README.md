# benchmarks

Measures what vibe-foundation's maps and reading rule change in token spend and
correctness, by giving the same read-only tasks to fresh Claude Code agents on
two copies of one project: as it is ("with"), and with its maps removed
("without").

| File | What |
| --- | --- |
| `token_bench.py` | The runner. Copies the project twice, strips the maps from one copy, runs each task with `claude -p`, and writes one JSON file per run plus `results.csv` |
| `tasks.json` | The tasks (written for amberMemory), each with strings its correct answer must contain |
| `results/2026-12-14_amberMemory_sonnet/` | The first measurement: `results.csv`, one JSON file per run with the agent's full answer, and the list of what was removed for "without". Summarized in the main README |

## Run it

Needs Python 3.10+ and the `claude` command, signed in.

```bash
python token_bench.py --src <path to project> --out results/my-run --runs 3 --budget 3.5
```

- **Read only.** Agents get only Read, Grep, Glob and LS; editing tools and the
  shell are refused. They work on temporary copies, and each run records how
  many files changed (always 0 so far). The project at `--src` is never touched.
- **Capped spend.** `--run-budget` caps each run, and no new run starts once
  `--budget` (total, in USD) is reached.
- User hooks and MCP servers are turned off for the agents (`--setting-sources
  project`, `--strict-mcp-config`), so each run sees only the project.

To test another project, write new tasks with known answers in `tasks.json`.
