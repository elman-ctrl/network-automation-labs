# VLAN Planner

Plan a branch office inside one IPv4 block. A CSV inventory becomes a Markdown handover table or JSON for automation. Python 3.10+ with no dependencies.

## Try the four-VLAN example

```sh
python3 plan.py 10.42.0.0/24 ../../template/example.csv
python3 plan.py 10.42.0.0/24 ../../template/example.csv --json
python3 -m unittest -v
```

| VLAN | Team | Subnet | Gateway | DHCP pool | Spare |
|---:|---|---|---|---|---:|
| 20 | Guest | 10.42.0.0/25 | 10.42.0.1 | 10.42.0.2-10.42.0.126 | 35 |
| 10 | Office | 10.42.0.128/26 | 10.42.0.129 | 10.42.0.130-10.42.0.190 | 13 |
| 30 | Voice | 10.42.0.192/27 | 10.42.0.193 | 10.42.0.194-10.42.0.222 | 9 |
| 40 | Management | 10.42.0.224/28 | 10.42.0.225 | 10.42.0.226-10.42.0.238 | 5 |

## Design choices

Each row specifies a unique VLAN ID (1–4094), a short ASCII label and a positive client count excluding the gateway. Use a clean, aligned pool with no existing allocations.

The planner rounds clients plus three reserved addresses up to a power of two. Largest-first allocation keeps every subsequent block aligned. VLAN ID breaks ties, so rearranging the CSV leaves the plan unchanged. Sorting costs O(n log n). The planner never enumerates all addresses.

In the example, 16 addresses remain unallocated. Spare counts only extra client slots inside each assigned subnet. Change Guest to 126 clients and rerun to see the capacity error. Invalid input exits with code 2 before printing any plan. Review reservations before using the ranges on a router.
