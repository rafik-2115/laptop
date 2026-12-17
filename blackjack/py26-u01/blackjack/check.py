#!/usr/bin/env python3
"""Self-check for the project "Blackjack" (u01).

Run it in the project directory:

    python3 check.py

The script reads only the files your program produced. It never runs
your program, so generate the files first, then check them. Each
[fail] line names one requirement; fix it and run the script again.
"""

import csv
import os
import re
import sys


class Fail(Exception):
    pass


CHECKS = []
WARNINGS = []


def check(name):
    def register(function):
        CHECKS.append((name, function))
        return function
    return register


def warn(message):
    WARNINGS.append(message)


def read_text(path):
    if not os.path.exists(path):
        raise Fail("%s is missing" % path)
    with open(path, encoding="utf-8") as handle:
        return handle.read()


def read_csv(path):
    if not os.path.exists(path):
        raise Fail("%s is missing" % path)
    with open(path, newline="", encoding="utf-8") as handle:
        rows = list(csv.reader(handle))
    if not rows:
        raise Fail("%s is empty" % path)
    return rows


def require_files(*names):
    missing = [name for name in names if not os.path.exists(name)]
    if missing:
        raise Fail("missing: %s" % ", ".join(missing))


def require_notes(*headings):
    text = read_text("notes.md")
    missing = [heading for heading in headings if heading not in text]
    if missing:
        raise Fail("notes.md has no section: %s" % " | ".join(missing))


def read_pnm(path):
    text = read_text(path)
    lines = [line.split("#")[0] for line in text.splitlines()]
    tokens = " ".join(lines).split()
    if not tokens:
        raise Fail("%s is empty" % path)
    magic = tokens[0]
    if magic not in ("P1", "P2", "P3"):
        raise Fail("%s starts with %r; use the text formats P1, P2 or P3" % (path, magic))
    try:
        width = int(tokens[1])
        height = int(tokens[2])
    except (IndexError, ValueError):
        raise Fail("%s: the width and the height are missing from the header" % path)
    index = 3
    maxval = 1
    if magic in ("P2", "P3"):
        try:
            maxval = int(tokens[3])
        except (IndexError, ValueError):
            raise Fail("%s: the maximum value is missing from the header" % path)
        index = 4
    channels = 3 if magic == "P3" else 1
    needed = width * height * channels
    values = tokens[index:]
    if len(values) != needed:
        raise Fail("%s: the header says %dx%d, which needs %d values, but the file has %d"
                   % (path, width, height, needed, len(values)))
    try:
        numbers = [int(value) for value in values]
    except ValueError:
        raise Fail("%s contains a value that is not an integer" % path)
    for number in numbers:
        if number < 0 or number > maxval:
            raise Fail("%s has the value %d, outside 0..%d" % (path, number, maxval))
    return {"magic": magic, "width": width, "height": height,
            "maxval": maxval, "values": numbers, "path": path}


def numbers_in(text):
    return [float(value) for value in re.findall(r"-?\d+(?:\.\d+)?", text)]


def scan_sources(forbidden):
    for name in sorted(os.listdir(".")):
        if not name.endswith(".py") or name == "check.py":
            continue
        with open(name, encoding="utf-8") as handle:
            for number, line in enumerate(handle, start=1):
                code = line.split("#")[0]
                for token in forbidden:
                    if token in code:
                        warn("%s:%d uses %s; the brief asks for a different tool."
                             % (name, number, token))


# ---------------------------------------------------------------- project

HEADER = ["round", "hand", "player_total", "dealer_total", "outcome",
          "stake", "delta", "bankroll_before", "bankroll_after"]
OUTCOMES = ("win", "loss", "bust", "push", "blackjack")


def rounds_data():
    rows = read_csv("rounds.csv")
    header = [cell.strip().lower() for cell in rows[0]]
    if header != HEADER:
        raise Fail("rounds.csv header is %s; expected %s"
                   % (",".join(header), ",".join(HEADER)))
    data = []
    for number, row in enumerate(rows[1:], start=2):
        if len(row) != len(HEADER):
            raise Fail("line %d of rounds.csv has %d cells, %d expected"
                       % (number, len(row), len(HEADER)))
        try:
            record = {
                "line": number,
                "round": int(row[0]),
                "hand": int(row[1]),
                "player_total": int(row[2]),
                "dealer_total": int(row[3]),
                "outcome": row[4].strip().lower(),
                "stake": float(row[5]),
                "delta": float(row[6]),
                "before": float(row[7]),
                "after": float(row[8]),
            }
        except ValueError:
            raise Fail("line %d of rounds.csv has a value that is not a number" % number)
        data.append(record)
    return data


@check("the files named in the brief exist")
def files():
    require_files("deck_lab.py", "blackjack.py", "rounds.csv",
                  "outcomes.pbm", "stats.txt", "notes.md")


@check("blackjack.py defines at least three functions")
def functions():
    text = read_text("blackjack.py")
    count = 0
    for line in text.splitlines():
        if re.match(r"^\s*def\s+\w+\s*\(", line):
            count += 1
    if count < 3:
        raise Fail("blackjack.py defines %d functions; the brief asks for at least "
                   "three (a card value, a hand value and the dealer turn)" % count)


@check("rounds.csv has the nine columns and at least five hundred hands")
def rows():
    data = rounds_data()
    if len(data) < 500:
        raise Fail("only %d hands in rounds.csv; five hundred rounds produce at least "
                   "five hundred hands" % len(data))
    if len(data) > 2000:
        raise Fail("%d hands in rounds.csv; that is more than a simulation of five "
                   "hundred rounds" % len(data))


@check("every outcome is one of win, loss, bust, push, blackjack")
def outcomes():
    for record in rounds_data():
        if record["outcome"] not in OUTCOMES:
            raise Fail("line %d has outcome %r; expected one of %s"
                       % (record["line"], record["outcome"], ", ".join(OUTCOMES)))


@check("player_total agrees with the outcome")
def totals():
    for record in rounds_data():
        total = record["player_total"]
        if record["outcome"] == "bust" and total <= 21:
            raise Fail("line %d: a bust with a total of %d" % (record["line"], total))
        if record["outcome"] != "bust" and (total < 4 or total > 21):
            raise Fail("line %d: a standing hand with a total of %d" % (record["line"], total))
        if record["outcome"] == "blackjack" and total != 21:
            raise Fail("line %d: a blackjack with a total of %d" % (record["line"], total))
        if record["dealer_total"] < 2 or record["dealer_total"] > 31:
            raise Fail("line %d: the dealer total %d is not possible"
                       % (record["line"], record["dealer_total"]))


@check("the stake is a positive multiple of ten")
def stakes():
    for record in rounds_data():
        if record["stake"] <= 0:
            raise Fail("line %d has a stake of %g" % (record["line"], record["stake"]))
        if abs(record["stake"] % 10) > 0.001:
            raise Fail("line %d has a stake of %g; stakes are multiples of ten"
                       % (record["line"], record["stake"]))


@check("delta matches the outcome and the stake")
def deltas():
    for record in rounds_data():
        stake = record["stake"]
        expected = {"win": stake, "loss": -stake, "bust": -stake,
                    "push": 0.0, "blackjack": 1.5 * stake}[record["outcome"]]
        if abs(record["delta"] - expected) > 0.011:
            raise Fail("line %d: %s with a stake of %g gives %g, not %g"
                       % (record["line"], record["outcome"], stake,
                          expected, record["delta"]))


@check("bankroll_after is bankroll_before plus delta, in every row")
def bankroll_rows():
    for record in rounds_data():
        expected = record["before"] + record["delta"]
        if abs(record["after"] - expected) > 0.011:
            raise Fail("line %d: %g + %g is not %g"
                       % (record["line"], record["before"], record["delta"],
                          record["after"]))


@check("the bankroll of one row starts where the previous row ended")
def bankroll_chain():
    data = rounds_data()
    for previous, current in zip(data, data[1:]):
        if abs(current["before"] - previous["after"]) > 0.011:
            raise Fail("line %d starts at %g, but line %d ended at %g"
                       % (current["line"], current["before"],
                          previous["line"], previous["after"]))


@check("hands inside a round are numbered from one without gaps")
def hand_numbers():
    data = rounds_data()
    previous_round = 0
    expected_hand = 1
    for record in data:
        if record["round"] < previous_round:
            raise Fail("line %d goes back to round %d after round %d"
                       % (record["line"], record["round"], previous_round))
        if record["round"] != previous_round:
            previous_round = record["round"]
            expected_hand = 1
        if record["hand"] != expected_hand:
            raise Fail("line %d is hand %d in round %d; expected %d"
                       % (record["line"], record["hand"], record["round"], expected_hand))
        expected_hand += 1


@check("at least one round was split into two hands")
def splits():
    data = rounds_data()
    for record in data:
        if record["hand"] == 2:
            return
    raise Fail("no round has a second hand; the simulated strategy splits eights "
               "and aces, so at least one split should appear in five hundred rounds")


@check("stats.txt counts the same hands as rounds.csv")
def stats():
    data = rounds_data()
    text = read_text("stats.txt")
    if str(len(data)) not in text:
        raise Fail("stats.txt does not show %d hands" % len(data))
    counts = {}
    for record in data:
        counts[record["outcome"]] = counts.get(record["outcome"], 0) + 1
    missing = []
    for outcome in OUTCOMES:
        number = counts.get(outcome, 0)
        if str(number) not in text:
            missing.append("%s %d" % (outcome, number))
    if missing:
        raise Fail("stats.txt does not show the counts: %s" % ", ".join(missing))


@check("outcomes.pbm has five eight-row bars")
def chart():
    image = read_pnm("outcomes.pbm")
    if image["magic"] != "P1":
        raise Fail("outcomes.pbm is %s; the chart uses the text PBM format P1"
                   % image["magic"])
    if image["height"] != 8 * len(OUTCOMES):
        raise Fail("height %d, but five outcomes at eight rows per bar need %d"
                   % (image["height"], 8 * len(OUTCOMES)))
    if image["width"] > 300:
        raise Fail("width %d is wider than 300 pixels" % image["width"])


@check("notes.md has the four notes from the brief")
def notes():
    require_notes("## The New Thing – random",
                  "## Milestone 2 – the value of a hand with an ace",
                  "## Milestone 4 – double before and after the card",
                  "## Milestone 5 – what changes after a split")


scan_sources(["global "])


def main():
    print("")
    print("Checking the project in %s" % os.getcwd())
    print("")
    passed = 0
    failed = 0
    for name, function in CHECKS:
        try:
            function()
        except Fail as error:
            failed += 1
            print("[fail] %s" % name)
            print("       %s" % error)
        except Exception as error:
            failed += 1
            print("[fail] %s" % name)
            print("       the check itself stopped: %s: %s" % (type(error).__name__, error))
        else:
            passed += 1
            print("[ok]   %s" % name)
    print("")
    for message in WARNINGS:
        print("[warn] %s" % message)
    if WARNINGS:
        print("")
    print("%d passed, %d failed" % (passed, failed))
    if failed:
        print("NOT READY YET - fix the [fail] lines above and run the script again.")
        return 1
    print("PROJECT READY - every automatic check passed. Show the program and notes.md.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
