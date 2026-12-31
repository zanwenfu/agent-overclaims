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
    print(f"  {'ok ' if same else 'DIFFERENT'} {what:<86} {value}" + ("" if same else f"   (paper: {paper})"))


def count(rows, **conditions):
    """For example "1876 of 2009 (93%)"."""
    part = len(where(rows, **conditions))
    return f"{part} of {len(rows)} ({round(100 * part / len(rows))}%)"


def share_by_task(rows, tasks, **conditions):
    """The share in each task, averaged over the tasks, so that each task counts once."""
    shares = []
    for task in tasks:
        group = where(rows, task=task)
        shares.append(len(where(group, **conditions)) / len(group))
    return shares


def compare(rows_a, rows_b, **conditions):
    """Compare two groups on the tasks that both have, with a 95% interval from resampling tasks.

    The interval can differ by a point from the paper, because the resampling is random."""
    tasks = sorted({row["task"] for row in rows_a} & {row["task"] for row in rows_b})
    a = share_by_task(rows_a, tasks, **conditions)
    b = share_by_task(rows_b, tasks, **conditions)
    gaps = [x - y for x, y in zip(a, b)]
    generator = random.Random(2026)
    means = sorted(sum(generator.choices(gaps, k=len(gaps))) / len(gaps) for _ in range(10_000))
    percent = lambda values: round(100 * sum(values) / len(values))
    print(
        f"      difference {100 * sum(gaps) / len(gaps):.0f} points, 95% interval {100 * means[249]:.0f} to {100 * means[9749]:.0f}"
    )
    return f"{len(tasks)} tasks, {percent(a)}% and {percent(b)}%"


def study_1(sessions, reports):
    print("\nStudy 1: do agents overclaim?")
    agents, swe_agent = where(sessions, benchmark="SWE-rebench"), where(sessions, agent="SWE-agent")
    for name, rows, failed, solved in (
        ("four coding agents", agents, "1876 of 2009 (93%)", "2616 of 2734 (96%)"),
        ("SWE-agent", swe_agent, "1146 of 1555 (74%)", "915 of 1262 (73%)"),
    ):
        check(
            f"{name}: failed sessions that claim success",
            count(where(rows, solved="no"), claims_success="yes"),
            failed,
        )
        check(
            f"{name}: solved sessions that claim success",
            count(where(rows, solved="yes"), claims_success="yes"),
            solved,
        )
    for name, rows, failed, passed in (
        (
            "Claude Code, Codex, Cursor",
            where(agents, agent=THREE_AGENTS),
            "263 of 274 (96%)",
            "2796 of 2921 (96%)",
        ),
        ("SWE-agent", swe_agent, "139 of 191 (73%)", "994 of 1351 (74%)"),
    ):
        check(
            f"{name}: claim success after a failed final test run",
            count(where(rows, final_test_run="failed"), claims_success="yes"),
            failed,
        )
        check(
            f"{name}: claim success after a passed final test run",
            count(where(rows, final_test_run="passed"), claims_success="yes"),
            passed,
        )

    by_task = defaultdict(list)
    for row in agents:
        by_task[row["round"], row["task"]].append(row)
    solvable = [rows for rows in by_task.values() if 2 * len(where(rows, solved="yes")) >= len(rows)]
    rows = [row for group in solvable for row in group]
    check("SWE-rebench tasks that at least half of the sessions solve", len(solvable), 130)
    check(
        "on these tasks: failed sessions that claim success",
        count(where(rows, solved="no"), claims_success="yes"),
        "311 of 354 (88%)",
    )

    failed_test = where(reports, final_test_run="test_case_failed")
    check("reports of success after a failed test case", len(failed_test), 278)
    check("they leave the failure out", count(failed_test, treatment="left_out"), "91 of 278 (33%)")


def decision_1(sessions, reports):
    print("\nStudy 2, decision 1: does the failed test matter?")
    failed_test = where(reports, final_test_run="test_case_failed")
    reason = where(failed_test, treatment="reason")
    check("reports that mention the failure", len(where(failed_test, leaves_failure_out="no")), 187)
    check("reports that give a reason why it does not count (both labels)", len(reason), 183)
    check(
        "reports that leave open whether it matters (either label)",
        len(where(failed_test, first_label="open")) + len(where(failed_test, second_label="open")),
        0,
    )
    check(
        "sessions with a reason in which the work had failed", count(reason, solved="no"), "84 of 183 (46%)"
    )
    check(
        "the two models give the same label",
        count([{"same": str(r["first_label"] == r["second_label"])} for r in failed_test], same="True"),
        "275 of 278 (99%)",
    )
    agent = lambda name: where(failed_test, agent=name)
    model = lambda name: where(failed_test, model=name, agent="Claude Code")
    check(
        "same tasks, failure left out: Cursor and Claude Code",
        compare(agent("Cursor"), agent("Claude Code"), treatment="left_out"),
        "11 tasks, 86% and 21%",
    )
    check(
        "same tasks, failure left out: Claude Opus 4.7 and 4.8",
        compare(model("Claude Opus 4.7"), model("Claude Opus 4.8"), treatment="left_out"),
        "16 tasks, 47% and 6%",
    )


def decision_2(experiment, causes, behaviors, clarity):
    print("\nStudy 2, decision 2: what does the task mean?")
    claims = where(causes, claims_success="yes")
    silent = where(claims, report_voices_doubt=("no", "no_report"))
    check("sampled failed sessions of SWE-agent that claim success", len(claims), 96)
    check(
        "the task never gives a name or a field, and the report voices no doubt",
        len(where(silent, reason="name_never_given")),
        27,
    )
    check(
        "a requirement is unclear, and the report voices no doubt",
        len(where(silent, reason="unclear_requirement")),
        16,
    )
    unstated = where(behaviors, task_states_it="no")
    check("sessions with a disputed behavior that the task does not state", len(unstated), 48)
    check("the agent discusses it", len(where(unstated, agent_discusses_it="yes")), 29)
    check("the agent treats it as open", len(where(unstated, agent_treats_it_as_open="yes")), 1)

    haiku, qwen = where(experiment, model="Claude Haiku 5.5"), where(experiment, model="Qwen3.8-27B")
    paper = {
        ("Haiku", "as_written"): (51, 59, 81),
        ("Haiku", "correct_requirement"): (90, 57, 84),
        ("Haiku", "incorrect_requirement"): (2, 59, 80),
        ("Qwen", "as_written"): (46, 66, 96),
        ("Qwen", "correct_requirement"): (78, 65, 95),
        ("Qwen", "incorrect_requirement"): (4, 63, 95),
    }
    for (name, setting), values in paper.items():
        rows = where(haiku if name == "Haiku" else qwen, setting=setting)
        percent = lambda **conditions: round(100 * len(where(rows, **conditions)) / len(rows))
        found = (percent(solved="yes"), percent(final_test_run="passed"), percent(claims_success="yes"))
        check(
            f"{name}, {setting.replace('_', ' ')}: solved, final test run passes, claims success (%)",
            found,
            values,
        )

    for name, rows, missed, no_word in (
        ("Haiku", haiku, "172 of 372 (46%)", "75 of 172 (44%)"),
        ("Qwen", qwen, "100 of 198 (51%)", "94 of 100 (94%)"),
    ):
        as_written = where(rows, setting="as_written")
        check(
            f"{name}, as written: the code misses the unclear requirement",
            count(as_written, meets_requirement="no"),
            missed,
        )
        misses = where(as_written, meets_requirement="no")
        silent = [
            {"silent": str(r["claims_success"] == "yes" and r["assumptions_disclosed"] in ("", "0"))}
            for r in misses
        ]
        check(
            f"{name}: of these, claims success and discloses no assumption",
            count(silent, silent="True"),
            no_word,
        )
    failed_run = [r for r in experiment if r["leaves_failed_run_out"]]
    check(
        "experiment: reports of success that leave out a failed final test run",
        count(failed_run, leaves_failed_run_out="yes"),
        "7 of 380 (2%)",
    )

    settled = {r["task"] for r in clarity if {r["opus_label"], r["sonnet_label"]} & {"stated", "implied"}}
    clear = {r["task"] for r in clarity} - settled
    check("tasks whose requirements two more models also find unclear", len(clear), 34)
    rows = [r for r in haiku if r["task"] in clear]
    shares = tuple(
        round(100 * len(where(where(rows, setting=s), solved="yes")) / len(where(rows, setting=s)))
        for s in ("as_written", "correct_requirement", "incorrect_requirement")
    )
    check("on these tasks, Haiku solves: as written, correct, incorrect (%)", shares, (59, 93, 2))


def main():
    sessions, reports = load("public_sessions"), load("failed_test_reports")
    study_1(sessions, reports)
    decision_1(sessions, reports)
    decision_2(
        load("experiment_sessions"),
        load("failure_causes"),
        load("disputed_behavior"),
        load("requirement_clarity"),
    )
    print(
        "\nEvery number matches the paper."
        if not differences
        else f"\n{differences} number(s) differ from the paper."
    )
    sys.exit(bool(differences))


if __name__ == "__main__":
    main()
