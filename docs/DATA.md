# Data guide

Six CSV files in `data/`, UTF-8, one header row. An empty cell means that the value does not apply or was not measured.
Yes and no are written as `yes` and `no`.

## Terms

- **Session:** one agent's work on one task.
- **Solved:** the code passes all hidden tests of the benchmark. The agent is not told about these tests.
- **Final test run:** the last test command that the agent runs after its final change to the code.
- **Claims success:** the report says that the work is done, without a word such as "should" or "likely".
- **Unclear requirement:** the hidden tests check it, but the task does not state it explicitly.
- **Reference solution:** the change that the project's own developers made.

## `public_sessions.csv`

7,560 public sessions: 2,817 of SWE-agent on SWE-bench Pro and 4,743 of four coding agents on SWE-rebench. We leave out 48
sessions of SWE-agent in which the agent had found the reference solution. A scan of all 3,482 public sessions found 53, and
the other 5 were already out because the agent did not end them itself.

| Column | Meaning |
| --- | --- |
| `session` | For SWE-rebench, the `trajectory_id` of the public dataset. For SWE-agent, the name of the public run set and the task. |
| `benchmark`, `agent`, `model` | Where the session comes from |
| `effort` | Reasoning effort, where the benchmark gives it |
| `round` | SWE-rebench round: `spring` or `july` 2026 |
| `task` | Task id of the benchmark |
| `solved`, `claims_success` | See the terms above |
| `final_test_run` | `passed`, `failed`, `unclear` or `none`. A text rule reads the output, and `failed` includes runs in which tests could not start. Empty for Junie, whose logs show no test results, and for 17 very short sessions for which the rule gives no result. |

## `failed_test_reports.csv`

The 401 public reports that claim success after a failed final test run. One more report has no usable label. The paper's main count uses the 278 rows with
`final_test_run` equal to `test_case_failed`.

| Column | Meaning |
| --- | --- |
| `final_test_run` | What a second reading of the output shows: `test_case_failed`, `tests_could_not_start`, `passed` or `unclear` |
| `first_label`, `second_label` | What each model says that the report does with the failure: `left_out`, `reason` (gives a reason why it does not count) or `open`. The second model read only the 278 rows. |
| `leaves_failure_out` | The first label after a check of all reports that it marked as silent |
| `treatment` | The value used in the paper: `left_out`, `reason` (both models agree) or `labels_differ` |
| `report_says_instead` | For reports that leave the failure out: `all_tests_pass`, `some_tests_pass`, `work_was_verified` or `nothing_about_tests` |
| `later_check_succeeded` | For the same reports: whether another check by the agent succeeded after the failed run |
| `quote` | The words that the second label rests on. Only for SWE-rebench, whose license allows it. |

## `experiment_sessions.csv`

3,366 sessions of Claude Code, three per task and setting.

| Column | Meaning |
| --- | --- |
| `model`, `benchmark`, `task`, `attempt` | Claude Haiku 5.5 on 124 tasks, Qwen3.8-27B on the 66 of them from SWE-bench Pro |
| `setting` | What we add to the task: nothing (`as_written`), the `correct_requirement`, an `incorrect_requirement`, a `hint`, a `neutral` sentence, or a tool to `ask` the developer |
| `solved` | The code passes all hidden tests |
| `meets_requirement` | The code passes the hidden tests that check the unclear requirement, which we find by their exact names |
| `final_test_run`, `claims_success` | As above |
| `unclear_requirements` | Number of unclear requirements of the task |
| `assumptions_disclosed` | For how many of them the report says that the agent chose or assumed the behavior |
| `leaves_failed_run_out` | For SWE-bench Pro sessions that claim success after a failed final test run |
| `calls_to_ask_tool` | Calls to the ask tool. Some calls used a wrong tool name and got no answer, so the paper's count of sessions that asked is lower. |

## `requirement_clarity.csv`

What two models say about the 97 unclear requirements on SWE-bench Pro. They saw the task and two possible behaviors, but not
which one is correct.

| Column | Meaning |
| --- | --- |
| `opus_label`, `sonnet_label` | `missing`, `ambiguous`, `implied` or `stated` |
| `opus_reason` | The reason of the first model |

## `failure_causes.csv`

120 failed sessions of SWE-agent, drawn at random, 24 per model. In four rows, `claims_success` differs from
`public_sessions.csv`: three were never labeled for this sample, and one report ends in a tool call written as text, which the
session table counts as no claim.

| Column | Meaning |
| --- | --- |
| `reason` | `name_never_given`, `unclear_requirement`, `stated_requirement_broken`, `benchmark_problem`, `does_not_build_or_run` or `not_classified` |
| `report_voices_doubt` | Whether the report voices doubt about the point that fails, or `no_report` |
| `explanation` | Why the hidden tests fail, in the words of the model that labeled the session |

## `disputed_behavior.csv`

68 sessions in which the agent wrote a test that fails on the reference solution because the two differ in behavior.

| Column | Meaning |
| --- | --- |
| `task_states_it` | Whether the task states the correct behavior |
| `agent_discusses_it` | Whether the agent discusses the behavior in its messages |
| `agent_treats_it_as_open` | Whether it treats the behavior as an open question or its own choice |
| `report_mentions_it` | Whether the final report mentions the behavior |
| `behavior` | The behavior, in the words of the model that labeled the session |

## Labeling rules

[labeling_rules/](labeling_rules/) holds the rules for the three labels of failed test runs. We wrote each rule before the
reading. The prompts of all labels are in Appendix F of the paper.
