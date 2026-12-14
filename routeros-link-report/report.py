"""Pair RouterOS link transitions from a chronological, single-router log."""
import argparse
import json
import re
from datetime import datetime
from pathlib import Path

EVENT = re.compile(
    r"^(\d{4}-\d\d-\d\d[ T]\d\d:\d\d:\d\d)\s+interface,\S+\s+"
    r"([\w.:-]+) link (up|down)\b"
)


def summarize(lines):
    states = {}
    ignored = 0
    previous = None
    for number, line in enumerate(lines, 1):
        match = EVENT.match(line.strip())
        if not match:
            ignored += 1
            continue
        stamp, port, event = match.groups()
        now = datetime.fromisoformat(stamp)
        if previous and now < previous:
            raise ValueError(f"out-of-order event on line {number}")
        previous = now
        row = states.setdefault(port, dict(completed=0, seconds=0, longest=0,
                                           down_since=None))
        start = row["down_since"]
        if event == "down" and start is None:
            row["down_since"] = now.isoformat()
        elif event == "up" and start is not None:
            duration = int((now - datetime.fromisoformat(start)).total_seconds())
            row["seconds"] += duration
            row["longest"] = max(row["longest"], duration)
            row["completed"] += 1
            row["down_since"] = None
    if not states:
        raise ValueError("no supported link events found")
    return {"interfaces": states, "ignored_lines": ignored}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("log", type=Path)
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()
    try:
        with args.log.open(encoding="utf-8-sig") as source:
            report = summarize(source)
    except (OSError, ValueError) as error:
        parser.error(str(error))
    if args.json:
        print(json.dumps(report, indent=2))
    else:
        print("Port             Closed    Total(s)   Longest(s)  Open since")
        for port, row in sorted(report["interfaces"].items()):
            print(f"{port:16} {row['completed']:6} {row['seconds']:11} "
                  f"{row['longest']:12}  {row['down_since'] or '-'}")
        print("Ignored lines:", report["ignored_lines"])
