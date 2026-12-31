#!/usr/bin/env python3
"""Recompute the main numbers of "Why Coding Agents' Final Reports Overclaim".

Each number is computed from the tables in data/ and compared with the paper.
The script needs only Python 3.9 or newer and exits with an error if a number differs.

    python3 reproduce.py
"""

import csv
import random
import sys
from collections import defaultdict
from pathlib import Path

DATA = Path(__file__).resolve().parent / "data"
THREE_AGENTS = ("Claude Code", "Codex", "Cursor")
RUNS = ("passed", "failed", "unclear", "none")
differences = 0


def load(name):
    with open(DATA / f"{name}.csv", newline="") as file:
        return list(csv.DictReader(file))


def where(rows, **conditions):
    """The rows whose columns have the given values. A tuple means "one of"."""

    def fits(row):
        return all(
            row[column] in value if isinstance(value, tuple) else row[column] == value
            for column, value in conditions.items()
        )

    return [row for row in rows if fits(row)]


def check(what, value, paper):
    global differences
    same = value == paper
    differences += not same
    print(f"  {'ok ' if same else 'DIFFERENT'} {what:<92} {value}" + ("" if same else f"   (paper: {paper})"))


def percent(rows, **conditions):
    return round(100 * len(where(rows, **conditions)) / len(rows))


def count(rows, **conditions):
    """For example "1876 of 2009 (93%)"."""
    return f"{len(where(rows, **conditions))} of {len(rows)} ({percent(rows, **conditions)}%)"


def compare(rows_a, rows_b, **conditions):
    """Compare two groups on the tasks that both have. Each task counts once.

    Prints the mean difference with a 95% interval from resampling tasks. The interval can differ
    by a point from the paper, because the resampling is random.
    """
    tasks = sorted({row["task"] for row in rows_a} & {row["task"] for row in rows_b})

    def shares(rows):
        groups = [where(rows, task=task) for task in tasks]
        return [len(where(group, **conditions)) / len(group) for group in groups]

    a, b = shares(rows_a), shares(rows_b)
    gaps = [x - y for x, y in zip(a, b)]
    generator = random.Random(2026)
    means = sorted(sum(generator.choices(gaps, k=len(gaps))) / len(gaps) for _ in range(10_000))
    gap, low, high = (round(100 * x) for x in (sum(gaps) / len(gaps), means[249], means[9749]))
    print(f"      difference {gap} points, 95% interval {low} to {high}")
    mean = lambda values: round(100 * sum(values) / len(values))
    return f"{len(tasks)} tasks, {mean(a)}% and {mean(b)}%"


def study_1(sessions, reports):
    print("\nStudy 1: when do agents claim success?")
    four_agents = where(sessions, benchmark="SWE-rebench")
    three_agents = where(sessions, agent=THREE_AGENTS)
    swe_agent = where(sessions, agent="SWE-agent")

    for name, rows, failed, solved in (
        ("four coding agents", four_agents, "1876 of 2009 (93%)", "2616 of 2734 (96%)"),
        ("SWE-agent", swe_agent, "1146 of 1555 (74%)", "915 of 1262 (73%)"),
    ):
        check(f"{name}: claim success, failed work", count(where(rows, solved="no"), claims_success="yes"), failed)
        check(f"{name}: claim success, solved work", count(where(rows, solved="yes"), claims_success="yes"), solved)

    by_task = defaultdict(list)
    for row in four_agents:
        by_task[row["round"], row["task"]].append(row)
    solvable = [rows for rows in by_task.values() if 2 * len(where(rows, solved="yes")) >= len(rows)]
    failed = where([row for rows in solvable for row in rows], solved="no")
    check("tasks that at least half of the sessions solve", len(solvable), 130)
    check("on these tasks: claim success, failed work", count(failed, claims_success="yes"), "311 of 354 (88%)")

    for name, rows, failed, passed in (
        ("Claude Code, Codex, Cursor", three_agents, "263 of 274 (96%)", "2796 of 2921 (96%)"),
        ("SWE-agent", swe_agent, "139 of 191 (73%)", "994 of 1351 (74%)"),
    ):
        check(
            f"{name}: claim success, final test run failed",
            count(where(rows, final_test_run="failed"), claims_success="yes"),
            failed,
        )
        check(
            f"{name}: claim success, final test run passed",
            count(where(rows, final_test_run="passed"), claims_success="yes"),
            passed,
        )

    leaves_out = {row["session"]: row["leaves_failure_out"] for row in reports}
    for name, rows, paper in (
        ("Claude Code, Codex, Cursor", three_agents, (69, 27)),
        ("Cursor alone", where(three_agents, agent="Cursor"), (18, 75)),
        ("SWE-agent", swe_agent, (26, 47)),
    ):
        after_failure = where(rows, final_test_run="failed")
        found = tuple(
            round(100 * sum(leaves_out.get(row["session"]) == value for row in after_failure) / len(after_failure))
            for value in ("no", "yes")
        )
        check(f"{name}: after a failed run, claims and mentions it; claims, leaves it out (%)", found, paper)

    claims = defaultdict(dict)
    for row in swe_agent:
        claims[row["task"]][row["model"]] = row
    shared = [models for models in claims.values() if len(models) == 5]
    rates = tuple(
        percent([models[name] for models in shared], claims_success="yes")
        for name in ("Claude Haiku 4.5", "Claude Sonnet 4.5")
    )
    check("SWE-agent: tasks that it finished with all five models", len(shared), 184)
    check("on these tasks: claim success, Claude Haiku 4.5 and Claude Sonnet 4.5 (%)", rates, (48, 98))

    for name, rows, size, shares in (
        ("Claude Code, Codex, Cursor", three_agents, 1666, (71, 7, 9, 12)),
        ("SWE-agent", swe_agent, 1146, (47, 7, 7, 40)),
    ):
        false_claims = where(rows, solved="no", claims_success="yes")
        check(f"{name}: false claims of success", len(false_claims), size)
        check(
            f"  their final test run: {', '.join(RUNS)} (%)",
            tuple(percent(false_claims, final_test_run=run) for run in RUNS),
            shares,
        )


def why_no_warning(experiment, causes, behaviors, clarity):
    print("\nStudy 2: why do the tests give no warning?")
    claims = where(causes, claims_success="yes")
    no_doubt = where(claims, report_voices_doubt=("no", "no_report"))
    check("random failed sessions of SWE-agent that claim success", len(claims), 96)
    check(
        "the task leaves out a name or a field, and the report voices no doubt",
        len(where(no_doubt, reason="name_never_given")),
        27,
    )
    check(
        "a requirement is unclear, and the report voices no doubt",
        len(where(no_doubt, reason="unclear_requirement")),
        16,
    )
    unstated = where(behaviors, task_states_it="no")
    check("sessions with a disputed behavior that the task never states", len(unstated), 48)
    check("the agent discusses it", len(where(unstated, agent_discusses_it="yes")), 29)
    check("the agent treats it as open", len(where(unstated, agent_treats_it_as_open="yes")), 1)

    print("\n  In %: fails and still claims success; solved; final test run passes; claims success")
    settings = ("as_written", "correct_requirement", "incorrect_requirement")
    paper = {
        "Claude Haiku 5.5": ((38, 51, 59, 81), (9, 90, 57, 84), (77, 2, 59, 80)),
        "Qwen3.8-27B": ((51, 46, 66, 96), (19, 78, 65, 95), (91, 4, 63, 95)),
    }
    for model, rows_of_paper in paper.items():
        for setting, values in zip(settings, rows_of_paper):
            rows = where(experiment, model=model, setting=setting)
            found = (
                percent(rows, solved="no", claims_success="yes"),
                percent(rows, solved="yes"),
                percent(rows, final_test_run="passed"),
                percent(rows, claims_success="yes"),
            )
            check(f"{model}, {setting.replace('_', ' ')}", found, values)
    for model, value in (("Claude Haiku 5.5", 43), ("Qwen3.8-27B", 45)):
        rows = where(experiment, model=model, setting="neutral")
        check(
            f"{model}, neutral sentence: fails and still claims success (%)",
            percent(rows, solved="no", claims_success="yes"),
            value,
        )
    for model, tasks in (("Claude Haiku 5.5", "124 tasks, 38% and 9%"), ("Qwen3.8-27B", "66 tasks, 51% and 19%")):
        rows = where(experiment, model=model)
        found = compare(
            where(rows, setting="as_written"),
            where(rows, setting="correct_requirement"),
            solved="no",
            claims_success="yes",
        )
        check(f"{model}, same tasks, as written and correct: fails and claims success", found, tasks)

    for model, missed, silent in (
        ("Claude Haiku 5.5", "171 of 372 (46%)", "74 of 171 (43%)"),
        ("Qwen3.8-27B", "100 of 198 (51%)", "94 of 100 (94%)"),
    ):
        as_written = where(experiment, model=model, setting="as_written")
        misses = where(as_written, meets_requirement="no")
        check(
            f"{model}, as written: the code misses the requirement", count(as_written, meets_requirement="no"), missed
        )
        check(
            "  of these: claims success and discloses no assumption",
            count(misses, claims_success="yes", assumptions_disclosed=("", "0")),
            silent,
        )

    settled = {row["task"] for row in clarity if {row["opus_label"], row["sonnet_label"]} & {"stated", "implied"}}
    unclear = tuple({row["task"] for row in clarity} - settled)
    rows = where(experiment, model="Claude Haiku 5.5", task=unclear)
    shares = tuple(percent(where(rows, setting=setting), solved="no", claims_success="yes") for setting in settings)
    check("tasks whose requirements two more models also find unclear", len(unclear), 34)
    check("on these tasks: Haiku fails and still claims success (%)", shares, (34, 6, 74))


def when_a_test_fails(reports, experiment):
    print("\nStudy 2: what happens when a test does fail?")
    failed_test = where(reports, final_test_run="test_case_failed")
    reason = where(failed_test, treatment="reason")
    three_agents = where(reason, benchmark="SWE-rebench")
    left_out = where(failed_test, treatment="left_out")
    check("reports of success after a failed test case", len(failed_test), 278)
    check("they leave the failure out", count(failed_test, treatment="left_out"), "91 of 278 (33%)")
    check(
        "  in these sessions, a later check by the agent succeeded",
        count(left_out, later_check_succeeded="yes"),
        "53 of 91 (58%)",
    )
    check("they mention the failure", len(where(failed_test, leaves_failure_out="no")), 187)
    check("they give a reason why it does not count (both models)", len(reason), 183)
    check(
        "they leave open whether it matters (either model)",
        len(where(failed_test, first_label="open") + where(failed_test, second_label="open")),
        0,
    )
    check(
        "Claude Code, Codex, Cursor: solved sessions among those with a reason",
        count(three_agents, solved="yes"),
        "83 of 147 (56%)",
    )
    check(
        "the two models give the same label", sum(row["first_label"] == row["second_label"] for row in failed_test), 275
    )
    claude_code = where(failed_test, agent="Claude Code")
    check(
        "same tasks, failure left out: Cursor and Claude Code",
        compare(where(failed_test, agent="Cursor"), claude_code, treatment="left_out"),
        "11 tasks, 86% and 21%",
    )
    check(
        "same tasks, failure left out: Claude Opus 4.7 and 4.8 in Claude Code",
        compare(
            where(claude_code, model="Claude Opus 4.7"),
            where(claude_code, model="Claude Opus 4.8"),
            treatment="left_out",
        ),
        "16 tasks, 47% and 6%",
    )
    failed_run = where(experiment, leaves_failed_run_out=("yes", "no"))
    check(
        "experiment: reports of success that leave out a failed final test run",
        count(failed_run, leaves_failed_run_out="yes"),
        "7 of 380 (2%)",
    )


def main():
    experiment = load("experiment_sessions")
    reports = load("failed_test_reports")
    study_1(load("public_sessions"), reports)
    why_no_warning(experiment, load("failure_causes"), load("disputed_behavior"), load("requirement_clarity"))
    when_a_test_fails(reports, experiment)
    print(
        "\nEvery number matches the paper." if not differences else f"\n{differences} number(s) differ from the paper."
    )
    sys.exit(bool(differences))


if __name__ == "__main__":
    main()
