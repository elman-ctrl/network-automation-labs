"""Allocate IPv4 LANs in descending order of size."""
import argparse
import csv
import json
import re
from ipaddress import IPv4Network
from pathlib import Path


def allocate(pool, rows):
    network = IPv4Network(pool)
    requests = {}
    for vlan, name, count in rows:
        vid, clients = int(vlan), int(count)
        if vid in requests or not 1 <= vid <= 4094:
            raise ValueError(f"invalid or repeated VLAN {vid}")
        if clients < 1 or not re.fullmatch(r"[A-Za-z][A-Za-z0-9_-]{0,31}", name):
            raise ValueError(f"check name and client count for VLAN {vid}")
        # Reserve network, broadcast and a gateway in addition to clients.
        requests[vid] = ((clients + 2).bit_length(), name, clients)
    if not requests:
        raise ValueError("empty inventory")
    cursor = int(network.network_address)
    result = []
    for vid in sorted(requests, key=lambda v: (-requests[v][0], v)):
        bits, name, clients = requests[vid]
        if bits > 32 or cursor + (1 << bits) > int(network.broadcast_address) + 1:
            raise ValueError(f"insufficient space for VLAN {vid}")
        lan = IPv4Network((cursor, 32 - bits))
        result.append(dict(vlan=vid, name=name, subnet=str(lan), gateway=str(lan[1]),
                           dhcp=f"{lan[2]}-{lan[-2]}", spare=lan.num_addresses-3-clients))
        cursor += lan.num_addresses
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pool")
    parser.add_argument("inventory", type=Path)
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()
    try:
        with args.inventory.open(encoding="utf-8-sig", newline="") as source:
            rows = csv.reader(source, strict=True)
            if next(rows, []) != ["vlan", "name", "clients"]:
                raise ValueError("expected vlan,name,clients")
            plan = allocate(args.pool, rows)
    except (OSError, ValueError, csv.Error) as error:
        parser.error(str(error))
    if args.json:
        print(json.dumps(plan, indent=2))
    else:
        print("| VLAN | Team | Subnet | Gateway | DHCP pool | Spare |")
        print("|---:|---|---|---|---|---:|")
        for item in plan:
            print("| " + " | ".join(map(str, item.values())) + " |")
