#!/usr/bin/env python3
"""Removes duplicate converted EVRPTW instances from data/EVRPTW.

Dropping time windows and service times (see README.txt) makes several converted instances identical: same
coordinates, demands, stations, vehicles, capacity, energy capacity and consumption. Two .evrp files are
duplicates when they are equal after ignoring the NAME and COMMENT lines. In each group of duplicates the first
file in sorted order is kept (c101, c201, c207, r101, rc101), which is the choice used for the 113 distinct
instances in the paper; the others are removed and their rows dropped from instance_summary.csv. The original
.txt instances in evrptw_instances/ are not touched. duplicates.tsv records which file replaced which.

Usage (from anywhere):
    python3 data/EVRPTW/deduplicate.py            # dry run: list the groups, change nothing
    python3 data/EVRPTW/deduplicate.py --apply    # remove the duplicates (92 -> 72 .evrp files)
"""
import csv
import hashlib
import sys
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
IGNORED = ("NAME", "COMMENT")


def signature(path):
    lines = (line.strip() for line in path.read_text().splitlines())
    body = "\n".join(line for line in lines if line and not line.upper().startswith(IGNORED))
    return hashlib.sha256(body.encode()).hexdigest()


def groups(directory=HERE):
    by_signature = defaultdict(list)
    for path in sorted(directory.glob("*.evrp")):
        by_signature[signature(path)].append(path)
    return [files for files in by_signature.values() if len(files) > 1], len(by_signature)


def main(argv):
    apply = "--apply" in argv
    duplicate_groups, distinct = groups()
    total = len(list(HERE.glob("*.evrp")))
    removed = [(dup, files[0]) for files in duplicate_groups for dup in files[1:]]
    for files in duplicate_groups:
        print(f"keep {files[0].stem:6s} remove {' '.join(f.stem for f in files[1:])}")
    print(f"{total} .evrp files, {distinct} distinct, {len(removed)} duplicates")
    if not removed:
        return 0
    if not apply:
        print("Dry run: nothing changed. Re-run with --apply to remove the duplicates.")
        return 0

    log = HERE / "duplicates.tsv"
    previous = log.read_text().splitlines()[1:] if log.exists() else []
    rows = previous + [f"{dup.stem}\t{kept.stem}" for dup, kept in removed]
    log.write_text("removed\tidentical_to\n" + "\n".join(rows) + "\n")

    summary = HERE / "instance_summary.csv"
    if summary.exists():
        names = {dup.stem for dup, _ in removed}
        with summary.open(newline="") as stream:
            table = list(csv.reader(stream))
        kept_rows = [table[0]] + [row for row in table[1:] if row and row[0] not in names]
        with summary.open("w", newline="") as stream:
            csv.writer(stream, lineterminator="\n").writerows(kept_rows)

    for dup, _ in removed:
        dup.unlink()
    print(f"Removed {len(removed)} files; {len(list(HERE.glob('*.evrp')))} .evrp files remain. See duplicates.tsv.")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
