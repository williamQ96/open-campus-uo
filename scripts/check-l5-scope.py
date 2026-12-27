# SPDX-License-Identifier: Apache-2.0
"""Compare the ledger with an actual viewer snapshot. Never export room data."""
import argparse
import csv
import json
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def require(condition, message):
    if not condition:
        raise ValueError(message)


def unique(values, label):
    counts = Counter(values)
    require(all(counts) and counts, f"Missing {label}")
    repeated = [key for key, count in counts.items() if count > 1]
    require(not repeated, f"Duplicate {label}: {repeated}")
    return set(counts)


def audit(snapshot, scope, rows):
    runtime = unique((b["id"] for b in snapshot["names"]), "runtime IDs")
    require(snapshot["marks"] == len(runtime), "Incomplete runtime inventory")
    tracked = unique(snapshot["selectable"], "tracked IDs")
    background = set(scope["backgroundOnly"])
    require(not tracked & background, "Background asset in tracked IDs")
    require(runtime == tracked | background, "Runtime/scope mismatch")
    unique((row["asset_id"] for row in rows), "ledger IDs")
    index = {row["asset_id"]: row for row in rows}
    exterior = {key[4:] for key in index if key.startswith("EXT:")}
    require(not runtime - exterior, f"Missing exteriors: {runtime - exterior}")
    interiors = {key[4:] for key in index if key.startswith("INT:")}
    require(not tracked - interiors, f"Missing interiors: {tracked - interiors}")
    for key in tracked:
        require(index["EXT:" + key]["status"] == "existing", f"Missing model: {key}")
        entry = index["INT:" + key]
        require(entry["status"] != "planned" or not entry["level"],
                f"Planned interior with a grade: {key}")
    return {
        "runtime": len(runtime), "tracked": len(tracked), "background": len(background),
        "other_exteriors": len(exterior - runtime), "rows": len(rows),
        "status": Counter(row["status"] for row in rows),
        "exterior_levels": Counter(index["EXT:" + i]["level"] for i in tracked),
        "interior_levels": Counter(index["INT:" + i]["level"] or "ungraded" for i in tracked),
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("snapshot", type=Path, help="Viewer JSON with names, selectable, marks")
    args = parser.parse_args()
    snapshot = json.loads(args.snapshot.read_text(encoding="utf-8-sig"))
    scope = json.loads((ROOT / "apps/web-preview/data/building-scope.json").read_text(encoding="utf-8"))
    with (ROOT / "docs/asset-refinement-inventory.csv").open(encoding="utf-8-sig", newline="") as f:
        print(json.dumps(audit(snapshot, scope, list(csv.DictReader(f))), indent=2))
