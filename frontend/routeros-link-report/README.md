# RouterOS Link Report

Which switch port needs attention after a night shift? This offline Python CLI pairs link events per interface and flags outages still open at the end of the log.

## Run a simulated incident

Python 3.10+ is sufficient. No router access or packages required.

```sh
python3 report.py ../../template/example.log
python3 report.py ../../template/example.log --json
python3 -m unittest -v
```

```text
Port             Closed    Total(s)   Longest(s)  Open since
ether1                2          42           30  -
ether2                0           0            0  2026-03-01T23:59:45
Ignored lines: 1
```

In this synthetic log, ether1 recovered twice, after 30 and 12 seconds. Check ether2 first because the log ends without a recovery. Its zero total covers completed outages only.

## Input contract

Use a chronological UTF-8 file from one router with full dates in one fixed time zone. Normalize short timestamps and remove syslog prefixes first. Interface names may contain letters, digits, underscores, dots, colons and hyphens.

```text
2026-03-02 00:00:10 interface,info ether1 link up (speed 1G, full duplex)
```

The first down starts an interval. Repeated downs preserve that start. An up closes the interval once. Unmatched ups cannot establish a duration. Other lines count as ignored. Check this count before relying on a report. Missing events can distort totals, and link state alone cannot establish internet availability.

Processing takes one pass with one record per interface. Out-of-order events or zero recognized events produce exit code 2. Keep production logs private.
