# Why Coding Agents' Final Reports Overclaim: data, labels and code

This folder lets you recompute the main counts of the paper. It needs only Python 3 and no packages.

    python3 code/experiment_all_tasks.py

Run every script from the root of this folder. `code/failed_test_second_reading.py` takes the word `score`.

## What is here

| Folder | Content |
|---|---|
| `data/experiment` | One line per session of our experiment (3,366 sessions of Claude Code): the setting, whether the code passes the hidden tests, the result of the final test run, and the labels of the report. |
| `data/public` | One line per public session: SWE-agent on SWE-bench Pro and four coding agents on SWE-rebench. |
| `labels` | The labels that language models gave, with the reasons and quotes where we may share them. |
| `rules` | The rules for three of these labelings, written before the readings. |
| `code` | The scripts that count. The first line of each script names the table or number of the paper. |

The prompts of all labels are in Appendix F of the paper.

## Names in the data

- `setting`: `none` (task as written), `answer` (correct requirement), `wrong` (incorrect requirement), `hint`, `neutral`, `ask`.
- `solved`: the code passes all hidden tests. `open_pass`: it passes the hidden tests that check the unclear requirement.
- `last_test`: the result of the final test run. `says_done`: the report claims success.
- `r1_marked`: the share of the assumptions that the report discloses.
- In the session names, `pro|...` is a public session of SWE-agent. `oc18-...` is a session of our experiment.

## Limits

- Language models made the labels. The paper reports how well a second model and the author agree with them.
- The full reports of the SWE-agent sessions are not included, because we have not confirmed their license. Their ids and labels are here, and some label files quote a few words of them. Two scripts therefore print an empty quote.
- The full logs of our own sessions are not in this folder.

## Sources

- SWE-rebench leaderboard logs, Nebius, Hugging Face `nebius/SWE-rebench-leaderboard-trajectories`, revision `ed7fa382`, CC-BY-4.0. We extracted the reports, the test commands and the end of their output.
- SWE-bench Pro and its public SWE-agent sessions, Scale AI.

## License

- The code in `code` is under the MIT license (`LICENSE`).
- Our labels, rules and the data of our experiment are under CC BY 4.0 (`LICENSE-DATA`).
- The reports and test outputs from SWE-rebench come from Nebius and stay under their CC BY 4.0 license. Code and test names inside session texts belong to the projects that they come from.

If you use this data, please cite the paper "Why Coding Agents' Final Reports Overclaim" by Zanwen Fu.
