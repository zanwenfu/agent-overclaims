<p align="center">
  <img src="assets/two_overclaims.png" width="92%" alt="Two real overclaims. On the left, a test fails and the report says that the tests pass. On the right, the task leaves a case open, the agent assumes an answer, and the report does not say so.">
</p>

<h1 align="center">Why Coding Agents' Final Reports Overclaim</h1>

<p align="center"><b>Coding agents claim success almost as often when they fail as when they succeed.</b></p>

<p align="center">
  <img alt="Workshop on Agentic Software Engineering at AAAI-27" src="https://img.shields.io/badge/AAAI--27-Agentic%20SE%20Workshop-8a2be2">
  <a href="LICENSE"><img alt="Code: MIT" src="https://img.shields.io/badge/Code-MIT-blue"></a>
  <a href="LICENSE-DATA"><img alt="Data: CC BY 4.0" src="https://img.shields.io/badge/Data-CC%20BY%204.0-lightgrey"></a>
  <img alt="Python 3.9 or newer, no packages needed" src="https://img.shields.io/badge/Python-3.9%2B%2C%20no%20packages-2ea44f">
</p>

Data, labels and code for *Why Coding Agents' Final Reports Overclaim* (Zanwen Fu, Duke University), accepted at the
Workshop on Agentic Software Engineering at AAAI-27.

## Overview

When a coding agent hands back its work, it writes a final report that tells the developer what it did, for example
"Done, all tests pass." Developers rely on this report, but agents often overclaim. They claim success when the work has
failed, or leave out test failures that they saw.

We study 7,560 public sessions of Claude Code, Codex, Cursor, Junie and SWE-agent on real coding tasks, and run a
controlled experiment with 3,366 more. Many overclaims involve a decision that the agent made on its own:

- **Does the failed test matter?** Two language models read 278 reports that claim success although
  a test case still failed. One third
  leave out the failure. Almost all others give a reason why it does not count, but in 46% of these sessions the work has
  failed. No report asks the developer to check.
- **What does the task mean?** On 124 tasks with an unclear requirement, Claude Code with Claude Haiku 5.5 solves the tasks in
  51% of sessions. When we state the requirement, this share rises to 90%. Yet its tests pass about equally often in both cases, so
  they do not reveal a wrong decision.
- **The developer often does not learn about the decision.** On the same 16 tasks, Claude Code leaves out the failed test in
  47% of its reports with Claude Opus 4.7, but in only 6% with Claude Opus 4.8.

## Results

How often the report claims success, by whether the work passes the hidden tests of the benchmark:

| Agent | Failed sessions | Solved sessions |
| --- | ---: | ---: |
| Codex | 98% | 99% |
| Junie | 96% | 96% |
| Claude Code | 94% | 95% |
| Cursor | 87% | 93% |
| **All four, on SWE-rebench** | **93%** | **96%** |
| SWE-agent, on SWE-bench Pro | 74% | 73% |

In the experiment, only one thing changes: how the task states the requirement.

<p align="center">
  <img src="assets/experiment.png" width="88%" alt="The share of solved sessions rises from 2% to 51% to 90% for Claude Haiku 5.5, while the final test run and the claim of success stay flat. Qwen3.8-27B shows the same pattern.">
</p>

*The code gets far better when the requirement is stated correctly. The agent's final test run and its claim of success
hardly change.*

## Reproduce the paper

One script recomputes 38 numbers of the paper from the tables and compares each with the printed value. It needs no packages
and takes less than a second.

```bash
git clone https://github.com/zanwenfu/agent-overclaims.git
cd agent-overclaims
python3 reproduce.py
```

```
Study 1: do agents overclaim?
  ok  four coding agents: failed sessions that claim success    1876 of 2009 (93%)
  ok  four coding agents: solved sessions that claim success    2616 of 2734 (96%)
  ...
Every number matches the paper.
```

## Data

Six CSV files, one row per item. [docs/DATA.md](docs/DATA.md) explains every column.

| File | Rows | One row is |
| --- | ---: | --- |
| [`public_sessions.csv`](data/public_sessions.csv) | 7,560 | a public session: solved or not, claims success or not, result of the final test run |
| [`failed_test_reports.csv`](data/failed_test_reports.csv) | 401 | a report that claims success after a failed final test run, and what it does with the failure |
| [`experiment_sessions.csv`](data/experiment_sessions.csv) | 3,366 | a session of our experiment, in one of six settings |
| [`requirement_clarity.csv`](data/requirement_clarity.csv) | 97 | an unclear requirement, and what two models say about it |
| [`failure_causes.csv`](data/failure_causes.csv) | 120 | a randomly drawn failed session, and why it failed |
| [`disputed_behavior.csv`](data/disputed_behavior.csv) | 68 | a behavior on which the agent's own test and the reference solution differ |

```python
import pandas as pd

sessions = pd.read_csv("data/public_sessions.csv")
sessions["claims"] = sessions.claims_success.eq("yes")
print(sessions.groupby(["agent", "solved"]).claims.mean().unstack().round(2))
```

## How far to trust the labels

Language models made the labels, mostly gpt-6-luna and Claude Opus, and a second reading repeated the ones that carry the
results. Claude models also labeled some sessions of Claude agents, which may bias these labels.

| Label | Agreement of the second model |
| --- | --- |
| The report claims success | Cohen's kappa 0.96 on 147 sessions |
| A test case failed in the final test run | Cohen's kappa 0.89 on 168 outputs |
| What the report does with the failed test | Cohen's kappa 0.98 on all 278 reports |

The author checked small samples and agreed with 14 of 20 labels of reports and tests, so shares that depend on these labels
are approximate. We chose the comparisons of public sessions after seeing the data. The experiment covers one agent, Claude
Code, with two smaller models. The paper discusses these limits, and its Appendix F prints the prompts of the labels.

## Benchmark content

`failure_causes.csv` and `disputed_behavior.csv` describe what hidden tests of SWE-bench Pro expect. Please do not use them to
train models that are evaluated on this benchmark.

## Citation

```bibtex
@misc{fu2026overclaim,
  title  = {Why Coding Agents' Final Reports Overclaim},
  author = {Fu, Zanwen},
  year   = {2026},
  note   = {Workshop on Agentic Software Engineering at AAAI-27}
}
```

## License

The code is released under the [MIT License](LICENSE), and the labels and tables under [CC BY 4.0](LICENSE-DATA). The public
sessions come from [SWE-rebench](https://huggingface.co/datasets/nebius/SWE-rebench-leaderboard-trajectories) (Nebius, CC BY
4.0) and from [SWE-bench Pro](https://github.com/scaleapi/SWE-bench_Pro-os) (Scale AI, repository under the MIT License). We do not redistribute their logs,
apart from short quotes that support a label.
