# The Hive-Mind

![Python](https://img.shields.io/badge/python-3.10%2B-blue)
![License](https://img.shields.io/badge/license-MIT-green)
![Dependencies](https://img.shields.io/badge/dependencies-none-brightgreen)

One hive, three houses — everything connected, nothing merged.

A small, deterministic multi-agent runtime built on a shared blackboard.
Pure Python standard library. No dependencies, no network calls, no magic:
the same task, run twice, produces the same result — and the test suite
proves it.

## The houses

- **Spectre Labs** — the digital/software house: games, tools, films, and the *Raven & Nyx* saga.
- **Household Logistics** — the family resale business. Physical finds, honest prices, shipping only.
- **Project Beyond Limits** — an independent, autistic-led research mission working toward autonomous symbiotic AI support for neurodivergent people. Independent and unfunded; not a nonprofit.

## Visit

- Store — Household Logistics on eBay: https://ebay.io/m/2hZeX9
- Vinted: https://www.vinted.com/member/3207193395-householdlogistics
- Blog — Substack: https://spectrelabs.substack.com
- Blog — WordPress: https://spectrelabs.wordpress.com
- Films and videos — YouTube: https://www.youtube.com/@SpectreLabsInnovation

## The pledge

10% of every purchase supports the Beyond Limits research mission — personal support, not a nonprofit, never tax-deductible.

## The runtime

`hive/` is the runtime itself:

| Module | Role |
| --- | --- |
| `hive/blackboard.py` | The shared blackboard: tagged, authored entries every agent reads and writes |
| `hive/agents.py` | Agent definitions and step execution |
| `hive/runtime.py` | `HiveRuntime` — runs a task end to end and returns answer, findings, and trace |
| `hive/scheduler.py` | Priority queue + worker loop for persistent jobs |
| `hive/store.py` | SQLite run store: history, replay, and inspection of past runs |
| `hive/tools.py` | Deterministic built-in tools (arithmetic, text stats, sorting) with a safe expression evaluator |
| `hive/cli.py` | Command-line interface (below) |

`bots/discord_relay.py` is an optional relay bot built on the runtime.
`docs/RUNTIME.md` is the full runtime reference.

## Quickstart

Requires Python 3.10+. No installation step beyond the repo itself:

```bash
python -m hive "compute 2 + 2"
python -m hive run "compute 2 + 2" --trace
python -m hive enqueue "compute 6 * 7" --priority 5
python -m hive serve --max-jobs 10
python -m hive history
```

Or install the `hive` console script:

```bash
pip install .
hive "compute 2 + 2"
```

## Tests

```bash
python -m unittest discover -s tests
```

66 tests covering the blackboard, runtime, scheduler, store, tools, and the
Discord relay. Verified locally 2026-12-21: **66/66 passing** (Python 3.12,
stdlib `unittest`; the suite also runs under `pytest`).

## Status

Version 0.1.0 — a working, tested reference runtime. It is a local
deterministic tool, not a hosted service and not connected to any live
deployment. Designed ≠ connected; executed ≠ autonomous.

## License

MIT — see [LICENSE](LICENSE).

*Built in the open, one verified piece at a time.*
