#!/usr/bin/env python3
"""Independent feasibility check and cost recomputation of E-CVRP solutions (standard library only).

Usage: verify_solution.py <instance.evrp> <solution.txt> [<instance.evrp> <solution.txt> ...] [--tsv out.tsv]

Solution file: first line the reported objective, then the routes as comma-separated 0-based node indices
(node k in the instance file has index k - 1), one route per line, each starting and ending at the depot (0),
e.g. "0,118,54,...,109,0,". A single line holding all routes back to back is also accepted. A solution is feasible if
  * every customer is visited exactly once and only customers, charging stations and the depot occur;
  * the demand served between two depot visits does not exceed CAPACITY;
  * the battery, full when leaving the depot or a charging station, never falls below zero, where travelling
    an edge consumes ENERGY_CONSUMPTION x its Euclidean length (the depot also recharges);
and its cost is the total Euclidean length of the sequence (no rounding), as in the WCCI-2020 E-CVRP benchmark.
"""
import math
import sys
from pathlib import Path

EPS = 1e-9


def read_instance(path):
    header, coords, demand, stations, depot = {}, {}, {}, [], None
    section = None
    for raw in Path(path).read_text().splitlines():
        line = raw.strip()
        if not line or line == "EOF":
            continue
        key = line.split(":")[0].strip().upper()
        if line.upper().endswith("SECTION"):
            section = line.split()[0].upper()
            continue
        if ":" in line and section is None:
            header[key] = line.split(":", 1)[1].strip()
            continue
        parts = line.split()
        if section == "NODE_COORD_SECTION":
            coords[int(parts[0])] = (float(parts[1]), float(parts[2]))
        elif section == "DEMAND_SECTION":
            demand[int(parts[0])] = float(parts[1])
        elif section == "STATIONS_COORD_SECTION":
            stations.append(int(parts[0]))
        elif section == "DEPOT_SECTION":
            if int(parts[0]) != -1:
                depot = int(parts[0])
    return {
        "name": Path(path).stem,
        "vehicles": int(float(header["VEHICLES"])),
        "capacity": float(header["CAPACITY"]),
        "energy_capacity": float(header["ENERGY_CAPACITY"]),
        "consumption": float(header["ENERGY_CONSUMPTION"]),
        "coords": coords, "demand": demand, "stations": set(stations), "depot": depot,
    }


def verify(instance_path, solution_path):
    inst = read_instance(instance_path)
    lines = [l.strip() for l in Path(solution_path).read_text().splitlines() if l.strip()]
    reported = float(lines[0].split()[0])
    sequence = []                                                          # 1-based node ids
    for line in lines[1:]:                                                 # one route per line or a single line
        for value in line.replace(",", " ").split():
            node = int(value) + 1
            if not (sequence and node == sequence[-1] == 1):                # merge "...,0" and "0,..." at line ends
                sequence.append(node)
    depot, coords, stations = inst["depot"], inst["coords"], inst["stations"]
    customers = {i for i, d in inst["demand"].items() if i != depot and i not in stations}
    errors = []

    def dist(a, b):
        (xa, ya), (xb, yb) = coords[a], coords[b]
        return math.hypot(xa - xb, ya - yb)

    if sequence[0] != depot or sequence[-1] != depot:
        errors.append("sequence must start and end at the depot")
    unknown = [n for n in sequence if n not in coords]
    if unknown:
        errors.append(f"unknown nodes {unknown[:5]}")
        return {"instance": inst["name"], "feasible": False, "errors": errors}
    visits = {}
    for n in sequence:
        if n in customers:
            visits[n] = visits.get(n, 0) + 1
    missing = sorted(customers - set(visits))
    repeated = sorted(n for n, k in visits.items() if k > 1)
    if missing:
        errors.append(f"{len(missing)} customers not visited, e.g. {missing[:5]}")
    if repeated:
        errors.append(f"{len(repeated)} customers visited more than once, e.g. {repeated[:5]}")

    cost, load, battery, routes, station_visits = 0.0, 0.0, inst["energy_capacity"], 0, 0
    max_load, min_battery = 0.0, inst["energy_capacity"]
    for a, b in zip(sequence, sequence[1:]):
        d = dist(a, b)
        cost += d
        battery -= inst["consumption"] * d
        min_battery = min(min_battery, battery)
        if battery < -EPS:
            errors.append(f"battery below zero ({battery:.6f}) on arriving at node {b}")
        if b == depot:
            routes += 1
            max_load = max(max_load, load)
            if load > inst["capacity"] + EPS:
                errors.append(f"route {routes} load {load:g} exceeds capacity {inst['capacity']:g}")
            load, battery = 0.0, inst["energy_capacity"]
        elif b in stations:
            station_visits += 1
            battery = inst["energy_capacity"]
        else:
            load += inst["demand"][b]
    return {
        "instance": inst["name"], "feasible": not errors, "errors": errors,
        "reported": reported, "recomputed": cost, "difference": cost - reported,
        "routes": routes, "vehicles_in_file": inst["vehicles"], "station_visits": station_visits,
        "customers": len(customers), "max_route_load": max_load, "capacity": inst["capacity"],
        "min_battery": min_battery, "energy_capacity": inst["energy_capacity"],
    }


def main(argv):
    out = None
    if "--tsv" in argv:
        i = argv.index("--tsv")
        out = argv[i + 1]
        argv = argv[:i] + argv[i + 2:]
    if len(argv) < 2 or len(argv) % 2:
        sys.exit(__doc__)
    results = [verify(argv[i], argv[i + 1]) | {"solution_file": argv[i + 1]} for i in range(0, len(argv), 2)]
    columns = ["instance", "feasible", "reported", "recomputed", "difference", "routes", "vehicles_in_file",
               "station_visits", "customers", "max_route_load", "capacity", "min_battery", "energy_capacity"]
    rows = ["\t".join(columns + ["errors"])]
    for r in results:
        rows.append("\t".join(
            (f"{r.get(c):.5f}" if isinstance(r.get(c), float) else str(r.get(c, ""))) for c in columns)
            + "\t" + ("; ".join(r["errors"]) or "-"))
        status = "OK " if r["feasible"] and abs(r.get("difference", 1)) < 1e-4 else "FAIL"
        print(f"{status} {r['instance']}: reported {r.get('reported')}, recomputed {r.get('recomputed', float('nan')):.5f}, "
              f"routes {r.get('routes')}, station visits {r.get('station_visits')} {'; '.join(r['errors'])}")
    if out:
        Path(out).write_text("\n".join(rows) + "\n")
    return 0 if all(r["feasible"] and abs(r.get("difference", 1)) < 1e-4 for r in results) else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
