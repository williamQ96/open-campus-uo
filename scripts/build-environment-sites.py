# SPDX-License-Identifier: Apache-2.0
"""Prepare ENU lighting and wildflower anchors. Requires Shapely 2 and NumPy."""

from pathlib import Path
import json
import math
import random
import shapely as sh
import numpy as np
from shapely import Point, Polygon, LineString, box

ROOT = Path(__file__).resolve().parents[1]
A = ROOT / "apps/web-preview"
S = A / "public/scene"
M = ROOT / "data/metadata"


def read(p):
    return json.loads(p.read_bytes())


def build():
    rng = random.Random(1644)
    current = read(S / "campus-overview.json")
    boundary = Polygon(current["context_fog"]["polygon_enu_m"]).buffer(-20)
    # Leave the river, stadium infield, training pitches and cemetery open.
    protected = [
        box(-174, -479, 164, -274),
        box(-500, -850, -225, -431),
        box(-207, -598, 192, -412),
        box(-227, -410, -132, -326),
        box(20, -301, 221, -232),
    ]
    buildings = [
        Polygon(r[3]).buffer(0) for r in current["buildings"] if len(r[3]) >= 3
    ]
    walks = []
    roads = []
    gates = []
    for f in sorted(S.glob("*/site.json")):
        d = read(f)
        for b in d.get("buildings") or [d.get("building")]:
            if not b or "footprint_enu_m" not in b:
                continue
            buildings.append(Polygon(b["footprint_enu_m"]).buffer(0))
            gates.extend(
                Point(w["position_enu_m"])
                for w in b.get("entrances", [])
                if "position_enu_m" in w
            )
        ground = d.get("walkable_ground") or {}
        for seg in ground.get("paths", [ground]):
            if "anchor_enu_m" in seg and seg.get("points_enu_m"):
                line = [seg["anchor_enu_m"], *seg["points_enu_m"]]
                if seg.get("end_enu_m"):
                    line.append(seg["end_enu_m"])
                walks.extend(LineString([u, v]) for u, v in zip(line, line[1:]))
    for sector in read(A / "data/campus-groves.json"):
        for path in sector["lines"]:
            walks.extend(LineString([u, v]) for u, v in zip(path, path[1:]))
    graph = read(S / "navigation.json")
    nodes = graph["nodes_enu_m"]
    for a, b, _, kind in graph["edges"]:
        (roads if kind == "road" else walks).append(LineString([nodes[a], nodes[b]]))
    occupied = sh.STRtree(buildings + gates + protected)
    street = sh.STRtree(roads)
    path = sh.STRtree(walks)

    def near(index, pt, d):
        return bool(len(index.query(pt, predicate="dwithin", distance=d)))

    def usable(p):
        return p.y < 280 and boundary.contains(p) and not near(occupied, p, 3.5)

    existing = []

    def lamp(x, y, h):
        if all(math.dist((x, y), pt[:2]) > 1.5 for pt in existing):
            existing.append([round(x, 2), round(y, 2), h])

    for row in read(M / "pilot-furnishings-l2.json")["models"]:
        if row["kind"] == "lamp":
            lamp(*row["position_enu_m"], 3.23)
    # Match the installed head centres measured above each local walkway.
    # Skip the retired pilot/Anstett props and the uninstalled heritage lamps.
    centers = {
        "bean-moss-walk": 2.96,
        "bean-south-commons": 2.94,
        "east-fifteenth-hayward": 3.96,
        "glenn-starlin-courtyard": 2.76,
        "great-lawn-landscape-review": 3.06,
        "hedco-courtyard-landscape": 3.69,
        "kendall-plaza-landscape": 3.26,
        "kincaid-education-landscape": 3.24,
        "moss-east-seventeenth": 3.01,
        "moss-seventeenth": 3.01,
        "moss-south-walk": 2.98,
        "southwest-campus-green": 3.28,
        "university-south-axis": 4.14,
    }
    for site, height in centers.items():
        d = read(M / (site + ".json"))
        for name in ("lamp", "lamps", "lamp_enu_m", "lamps_enu_m", "lights"):
            locations = d.get(name, [])
            if not isinstance(locations, list):
                continue
            if locations and type(locations[0]) in (int, float):
                locations = [locations]
            for loc in locations:
                if isinstance(loc, dict):
                    if loc.get("kind") != "lamp":
                        continue
                    loc = loc["position"]
                if isinstance(loc, list) and len(loc) == 2:
                    lamp(*loc, height)
    # The two newest courts load independently; attach their globes only if
    # the corresponding walk and furniture passed pin validation.
    court = []
    for sector in read(M / "quad-carson-grounds.json")["sites"].values():
        court += sector["lights"]
    reserved = [p[:2] for p in existing] + court
    posts = []
    flowers = []

    def spaced(p, anchors, r):
        return all(math.dist(p, a[:2]) >= r for a in anchors)

    for group, verge in [(walks, 2.7), (roads, 6.9)]:
        for line in sorted(group, key=lambda edge: -edge.length):
            if line.length < 1.2:
                continue
            (x, n), (e, y) = line.coords
            dx = (y - n) / line.length
            dn = (x - e) / line.length
            for t in np.arange(0.5 * min(line.length, 25), line.length, 25):
                spot = line.interpolate(t)
                if not boundary.contains(spot) or spot.y > 278:
                    continue
                order = [1, -1] if rng.random() < 0.5 else [-1, 1]
                for sign in order:
                    p = (
                        round(spot.x + dx * verge * sign, 2),
                        round(spot.y + dn * verge * sign, 2),
                    )
                    if not spaced(p, reserved, 24):
                        continue
                    pt = Point(p)
                    if not usable(pt) or near(street, pt, 5.5) or near(path, pt, 1.96):
                        continue
                    posts.append(p)
                    reserved.append(p)
                    break
    for i in range(12000):
        if len(flowers) >= 465:
            break
        line = rng.choice(walks)
        if line.length < 1:
            continue
        p = line.interpolate(rng.random(), normalized=True)
        angle = rng.random() * math.tau
        d = rng.uniform(4, 14)
        loc = (round(p.x + d * math.sin(angle), 2), round(p.y + d * math.cos(angle), 2))
        pt = Point(loc)
        if (
            not usable(pt)
            or near(street, pt, 8.25)
            or near(path, pt, 3.6)
            or not spaced(loc, reserved, 3.6)
            or not spaced(loc, flowers, 9)
        ):
            continue
        flowers.append(loc)
    data = {
        "courts": {
            k: v["lights"]
            for k, v in read(M / "quad-carson-grounds.json")["sites"].items()
        },
        "fixtures": existing,
        "posts": posts,
        "meadows": flowers,
    }
    print({k: len(v) for k, v in data.items()})
    (A / "data/environment-sites.json").write_bytes(
        (json.dumps(data, indent=2) + "\n").encode()
    )


if __name__ == "__main__":
    build()
