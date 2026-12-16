# Network Automation Labs

Two offline Python tools for a branch network, from planning address space to investigating a link outage. Run both demos with Python 3.10+ and the standard library.

| Tool | Input | Result from the included demo |
|---|---|---|
| [VLAN Planner](frontend/vlan-planner/) | CSV of client counts | Fits four VLANs in a /24, leaving 16 addresses unallocated |
| [RouterOS Link Report](frontend/routeros-link-report/) | Synthetic MikroTik link events | Finds 42 seconds of completed downtime on ether1 and an unresolved outage on ether2 |

## Run from the repository root

```sh
python3 frontend/vlan-planner/plan.py 10.42.0.0/24 template/example.csv
python3 frontend/routeros-link-report/report.py template/example.log
```

Append `--json` to either command for machine-readable output. Both tools run locally without router credentials. See each project for input formats, design decisions and limitations.

## Verify the examples and edge cases

```sh
(cd frontend/vlan-planner && python3 -m unittest -v)
(cd frontend/routeros-link-report && python3 -m unittest -v)
```

Tests cover subnet boundaries, capacity errors, duplicate link events, midnight rollover and incomplete outages. GitHub Actions runs both suites on Python 3.10, 3.12 and 3.13.

## Workspace

The Python command-line interfaces live in `frontend/` and sample inputs in `template/`. Run `docker compose run --rm demo` or use the optional pnpm shortcuts `pnpm demo` and `pnpm test` with Python on PATH.
