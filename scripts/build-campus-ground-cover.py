# SPDX-License-Identifier: Apache-2.0
"""Compile UO ground styles and optional parked cars from a local OSM extract.

Rebuild offline with Python 3.12, numpy, opencv-python, Shapely 2.1 and
Pillow with WebP. To refresh the extract, save the documented Overpass
response and pass --import-osm PATH (also needs pyproj). Coordinates in
the published ground database are project east/north metres, not Web Mercator.
"""

import argparse
from collections import Counter
from hashlib import sha256
import json
from math import atan2, dist, floor, pi
from pathlib import Path

import cv2
import numpy as np
from PIL import Image
from shapely import (
    STRtree,
    LineString,
    Point,
    Polygon,
    box,
    build_area,
    prepare,
    union_all,
)

ROOT = Path(__file__).resolve().parents[1]
APP = ROOT / "apps/web-preview"
SCENE = APP / "public/scene"
OUT = SCENE / "grounds"
SOURCE = OUT / "uo-surfaces.json"
EXTENT = box(-1000, -1000, 1000, 1000)
LIMIT = EXTENT.buffer(6)
ATTRIBUTION = "© OpenStreetMap contributors · https://www.openstreetmap.org/copyright"
LICENSE = "https://opendatacommons.org/licenses/odbl/1-0/"
QUERY = '[out:json][timeout:60][bbox:44.03634,-123.08344,44.05468,-123.05816];(way[highway];way[amenity~"^(parking|parking_space)$"];way[landuse~"^(grass|meadow|forest|flowerbed|recreation_ground)$"];way[leisure~"^(park|garden|pitch)$"];way[natural~"^(wood|scrub|water|grassland)$"];way["area:highway"];node[highway=crossing];relation[amenity=parking];);out geom;'
TAGS = set(
    "amenity parking highway landuse leisure natural footway surface service "
    "area layer tunnel bridge width lanes oneway access capacity tracktype "
    "parking_space sport sidewalk cycleway construction ref".split()
)


def read(path):
    return json.loads(path.read_bytes())


def write(path, data):
    path.write_bytes(
        (json.dumps(data, ensure_ascii=False, separators=(",", ":")) + "\n").encode()
    )


def descriptor(path):
    data = path.read_bytes()
    return {
        "url": "grounds/" + path.name,
        "sha256": sha256(data).hexdigest(),
        "bytes": len(data),
    }


def extract(path):
    from pyproj import Transformer

    raw = read(path)
    assert not raw.get("remark")
    frame = read(SCENE / "manifest.json")["coordinate_frame"]
    project = Transformer.from_crs(4326, frame["horizontal_epsg"], always_xy=True)
    origin = frame["origin_projected_m"][:2]
    ways = []

    def coords(g):
        xy = project.transform([p["lon"] for p in g], [p["lat"] for p in g])
        return np.round(np.column_stack(xy) - origin, 2).tolist()

    for e in raw["elements"]:
        if e["type"] == "node":
            continue
        tags = {k: v for k, v in e["tags"].items() if k in TAGS}
        if e["type"] == "relation":
            if tags.get("parking") != "surface":
                continue
            rings = [coords(m["geometry"]) for m in e["members"] if m.get("geometry")]
            ways.append(["r" + str(e["id"]), tags, rings])
        else:
            ways.append(["w" + str(e["id"]), tags, [coords(e["geometry"])]])
    write(
        SOURCE,
        {
            "attribution": ATTRIBUTION,
            "license": LICENSE,
            "origin_epsg3740_m": origin,
            "osm_base": raw["osm3s"]["timestamp_osm_base"],
            "query": QUERY,
            "format": "[OSM way or relation ID, selected tags, polylines in local east/north metres]",
            "features": ways,
        },
    )


def width(tags, default):
    try:
        return min(16, max(0.8, float(tags.get("width", default))))
    except ValueError:
        return default


def collect(data):
    """Only ground-level surfaces. Existing sports/entry/plaza meshes stay above these fills."""
    parking, aisles, streets, walks, paint, greens, islands, reserved = (
        [],
        [],
        [],
        [],
        [],
        [],
        [],
        [],
    )
    for key, t, lines in data["features"]:
        if (
            t.get("tunnel") not in (None, "no")
            or t.get("bridge") not in (None, "no")
            or t.get("layer", "0") not in ("0", "0.0")
        ):
            continue
        pts = lines[0]
        if len(pts) < 2 or not LineString(pts).intersects(LIMIT):
            continue
        closed = pts[0] == pts[-1] or key.startswith("r")
        if closed:
            ring = build_area(
                union_all([LineString(line) for line in lines])
            ).intersection(EXTENT)
            if ring.is_empty:
                continue
            if t.get("amenity") == "parking_space":
                reserved.append(ring)
            if (
                t.get("amenity") == "parking"
                and t.get("parking", "surface") == "surface"
            ):
                parking.append((key, ring, t))
                continue
            if t.get("highway") and t.get("area") == "yes":
                walks.append(ring)
                continue
            if (
                t.get("natural") in ("wood", "scrub")
                or t.get("leisure") == "garden"
                or t.get("landuse") == "flowerbed"
            ):
                greens.append((ring, 37))
                islands.append(ring)
            elif t.get("landuse") in ("grass", "meadow"):
                greens.append((ring, 165))
                islands.append(ring)
            elif t.get("leisure") == "pitch":
                greens.append(
                    (
                        ring,
                        87 if t.get("sport") not in ("tennis", "basketball") else 219,
                    )
                )
            elif t.get("leisure") == "park":
                greens.append((ring, 110))
        h = t.get("highway")
        if not h or h in ("bus_stop", "construction", "proposed"):
            continue
        line = LineString(pts)
        if line.length < 0.35:
            continue
        if h in ("footway", "cycleway", "steps", "pedestrian", "path", "track"):
            if t.get("footway") == "crossing":
                if 3 < line.length < 55:
                    paint.append(("cross", line, 0))
                continue
            w = {
                "pedestrian": 4.4,
                "cycleway": 3.25,
                "steps": 1.85,
                "path": 1.68,
                "track": 2.35,
            }.get(h, 1.95 if t.get("footway") == "sidewalk" else 2.15)
            walks.append(line.buffer(width(t, w) / 2, quad_segs=3))
        elif h == "service":
            w = {
                "driveway": 3.6,
                "alley": 3.5,
                "parking_aisle": 5.45,
                "drive-through": 3.1,
            }.get(t.get("service"), 4.75)
            w = width(t, w)
            aisles.append((line, w))
            streets.append(line.buffer(w / 2, quad_segs=4))
        else:
            lanes = int(t["lanes"]) if t.get("lanes", "").isdigit() else 2
            major = h in ("primary", "primary_link", "secondary", "tertiary")
            w = width(t, max(4.3, min(14, lanes * 3.3 + 1.25)) if major else 6.5)
            if h == "busway":
                w = 3.8
            streets.append(line.buffer(w / 2, quad_segs=4))
            if major and line.length > 9:
                paint.append(
                    ("dash" if t.get("oneway") == "yes" else "median", line, lanes)
                )
    return parking, aisles, streets, walks, paint, greens, islands, reserved


def combined(items):
    return union_all(items, grid_size=0.025).intersection(EXTENT)


def components(area):
    if area.is_empty:
        return
    if area.geom_type == "Polygon":
        yield area
    elif hasattr(area, "geoms"):
        for g in area.geoms:
            yield from components(g)


# Rasterize coverage at twice the final resolution. A narrow signed distance
# band keeps grass/pavement boundaries legible at walking height and lets the
# runtime add a curb without a coplanar mesh for every footway.
def atlas(size, drive, paths, greens, parking, filename):
    res = size * 2
    pixels_per_m = res / 2000

    def pixels(coords):
        a = np.asarray(coords)
        return np.rint(((a * (1, -1) + 1000) * pixels_per_m - 0.5) * 16).astype(
            np.int32
        )

    def fill(target, geom, value):
        for poly in components(geom):
            rings = [pixels(g.coords) for g in (poly.exterior, *poly.interiors)]
            cv2.fillPoly(target, rings, value, shift=4)

    def reduce(grid):
        return cv2.resize(grid, (size, size), interpolation=cv2.INTER_AREA)

    def distance(area):
        mask = np.zeros((res, res), np.uint8)
        fill(mask, area, 1)
        inside = cv2.distanceTransform(mask, cv2.DIST_L2, 5)
        outside = cv2.distanceTransform(1 - mask, cv2.DIST_L2, 5)
        delta = inside - outside
        delta += 0.5 - mask.astype("f")
        # Correct the boundary pixel included on both sides by fillPoly.
        delta = (delta - 0.5) * (45 / pixels_per_m) + 128
        return np.clip(np.rint(reduce(delta)), 0, 255).astype("uint8")

    asphalt = distance(drive)
    walk = distance(paths)
    tone = np.full((res, res), 128, np.uint8)
    for shape, value in sorted(greens, key=lambda pair: -pair[0].area):
        fill(tone, shape, value)
    for _, area, _ in parking:
        fill(tone, area, 240)
    tone = reduce(tone)
    rgb = cv2.merge((asphalt, walk, tone))
    path = OUT / filename
    Image.fromarray(rgb).save(path, lossless=True, method=4, exact=True)
    return {**descriptor(path), "size": size}


def parking_layout(parking, aisles, paths, planting, reserved):
    """Fit bays alongside real aisles. Keep an open approach to every row."""
    source = read(SCENE / "campus-overview.json")
    obstacles = [Polygon(row[-1]).buffer(0.85) for row in source["buildings"]]
    obstacles += [LineString(line).buffer(w / 2 + 0.12) for w, line in source["roads"]]
    activity = read(SCENE / "activity.json")
    obstacles += [
        Polygon(s["footprint_enu_m"]).buffer(0.4) for s in activity["prop_slots"]
    ]
    obstacles += [
        LineString([p[:2] for p in r["points_enu_m"]]).buffer(
            1.7 if r["surface"] == "driving" else 0.68
        )
        for r in activity["paths"]
        if r["surface"] in ("driving", "pedestrian")
    ]
    nav = read(SCENE / "navigation.json")
    nodes = nav["nodes_enu_m"]
    obstacles += [
        LineString([nodes[a], nodes[b]]).buffer(0.7, quad_segs=2)
        for a, b, *_ in nav["edges"]
    ]
    for a in read(APP / "data/campus-groves.json"):
        obstacles.extend(LineString(line).buffer(1.45) for line in a["lines"])
    # Avoid rows through the actual landscape-trunk locations. Some pilot
    # records appear in several blocks, so use the original placement tables.
    for name in ("context-trees-l2", "pilot-trees-l2"):
        trees = read(ROOT / f"data/metadata/{name}.json")
        for tree in trees["trees"]:
            if tree["index"] not in trees.get("retired_indices", []):
                e, _, z = tree["origin_gltf_m"]
                obstacles.append(Point(e, -z).buffer(0.95))
    # Moss Street and the Clinical drive have surveyed paint and access aisles.
    # Do not stripe them a second time.
    obstacles += [box(335, -480, 364, -230), box(-711, -520, -623, -481)]
    keep = combined(
        [
            *obstacles,
            planting,
            paths,
            *reserved,
            *(line.buffer(w / 2) for line, w in aisles),
        ]
    )
    prepare(keep)
    output = []
    claimed = []
    for key, area, tags in parking:
        if area.area < 60 or tags.get("surface") in ("dirt", "grass", "unpaved"):
            continue
        if key in ("w668259057", "w83889049"):
            continue
        prior = STRtree(claimed)
        used = []
        prepare(area)
        axes = []
        for line, w in aisles:
            if not area.intersects(line):
                continue
            line = line.simplify(0.48)
            for a, b in zip(line.coords, list(line.coords)[1:]):
                if (
                    dist(a, b) > 7.8
                    and area.intersection(LineString([a, b])).length > 6
                ):
                    axes.append((a, b, max(2.86, w / 2 + 0.12)))
        # For lots without a mapped aisle, infer a single central passage
        # inside a sufficiently wide, mostly rectangular boundary.
        if not axes:
            rect = area.minimum_rotated_rectangle
            if area.area < rect.area * 0.75:
                continue
            ring = list(rect.exterior.coords)
            a, b = max(zip(ring, ring[1:]), key=lambda pair: dist(*pair))
            length = dist(a, b)
            width_m = rect.area / length
            if width_m < 11.3:
                continue
            unit = (np.array(b) - a) / length
            normal = np.array([-unit[1], unit[0]])
            if np.dot(np.array(rect.centroid.coords[0]) - a, normal) < 0:
                normal = -normal
            shift = normal * (width_m / 2 if width_m >= 16.5 else 8.03)
            axes.append((np.array(a) + shift, np.array(b) + shift, 2.86))
        threshold = int(tags["capacity"]) if tags.get("capacity", "").isdigit() else 999
        for a, b, margin in sorted(axes, key=lambda axis: -dist(*axis[:2])):
            length = dist(a, b)
            unit = (np.array(b) - a) / length
            pitch = 2.72
            count = floor(length / pitch)
            for sign in (-1, 1):
                normal = sign * np.array([-unit[1], unit[0]])
                stretch = []
                for j in range(count + 1):
                    at = np.array(a) + unit * (
                        length / 2 + (j + 0.5 - count / 2) * pitch
                    )
                    pos = at + normal * (margin + 2.55)
                    bay = Polygon(
                        [
                            pos + sx * unit * 1.34 + sy * normal * 2.54
                            for sx, sy in [(-1, -1), (1, -1), (1, 1), (-1, 1)]
                        ]
                    )
                    if (
                        j < count
                        and len(used) + len(stretch) < threshold
                        and area.covers(bay)
                        and area.contains(Point(at))
                        and not keep.intersects(bay)
                        and not len(prior.query(bay, predicate="intersects"))
                        and not any(bay.intersects(item) for item in used)
                    ):
                        stretch.append((bay, pos))
                        continue
                    if len(stretch) >= 2:
                        for candidate, center in stretch:
                            used.append(candidate)
                            output.append(
                                [
                                    key,
                                    *np.round(center, 3).tolist(),
                                    round(atan2(normal[0], -normal[1]), 6),
                                    1,
                                ]
                            )
                    stretch = []
        claimed.extend(used)
    return output


def authored_bays():
    # Existing UO paint is more precise than the fitted grid. These midpoint
    # candidates never generate stripes. Require the named site at runtime.
    root = ROOT / "data/metadata"
    sites = {}

    def add(site, x, n, yaw, height):
        sites.setdefault(site, []).append(
            [round(x, 3), round(n, 3), round(yaw, 6), height]
        )

    clinic = read(root / "clinical-dropoff-landscape.json")
    for row in clinic["parking_stripes"]:
        e, n = row["start"]
        if -684 < e < -675:  # hatched accessible spaces
            continue
        for j in range(row["count"] - 1):
            add(
                "clinical-dropoff-paving",
                (e + row["stop_east_m"]) / 2,
                n - (j + 0.5) * row["spacing_m"],
                pi / 2,
                0.103,
            )
    # Clinic forecourt stripe formula in build-campus-groves.py::east_court.
    for j in range(8):
        add("carson-court-walks", -15.6 + 0.0465 + (j + 0.5) * 2.66, -59.84, 0, 0.065)
    southwest = read(root / "southwest-campus-green.json")
    for row in southwest["stalls"]:
        for a, b in zip(row["eastings"], row["eastings"][1:]):
            if b - a < 2.44 or b - a > 3.05:
                continue
            cell = box(a, row["south"], b, row["north"])
            if not any(
                cell.distance(Point(pt)) < 0.7 for pt in southwest["access_centers"]
            ) and not any(
                cell.intersection(box(*r)).area > 0.01
                for r in southwest["access_aisles"]
            ):
                add(
                    "southwest-campus-green-paving",
                    (a + b) / 2,
                    cell.centroid.y,
                    0,
                    0.094,
                )
    moss = read(root / "moss-seventeenth.json")
    for row in moss["stalls"]:
        west, south, east, north = row["bounds"]
        for a, b in zip(row["stripes"], row["stripes"][1:]):
            if not 2.35 < abs(b - a) < 3.1:
                continue
            cells = []
            if row["axis"] == 1:
                cells = [(box(west, a, east, b), pi / 2)]
            elif north - south > 10:
                cells = [
                    (box(a, south, b, south + 5.25), 0),
                    (box(a, north - 5.25, b, north), pi),
                ]
            else:
                cells = [(box(a, south, b, north), 0)]
            for cell, yaw in cells:
                if any(cell.distance(Point(pt)) < 0.9 for pt in moss["access"]) or any(
                    cell.intersection(box(*r)).area > 0.01 for r in moss["aisles"]
                ):
                    continue
                if (
                    max(
                        cell.bounds[2] - cell.bounds[0], cell.bounds[3] - cell.bounds[1]
                    )
                    >= 4.74
                ):
                    add(
                        "moss-seventeenth-paving",
                        cell.centroid.x,
                        cell.centroid.y,
                        yaw,
                        0.067,
                    )
    for row in read(root / "moss-south-walk.json")["parking"]:
        if row["hashes"] or row["access"]:
            continue
        w, _, e, _ = row["bounds"]
        for a, b in zip(row["lines"], row["lines"][1:]):
            if 2.4 < abs(a - b) < 3.1:
                add("moss-south-paving", (w + e) / 2, (a + b) / 2, pi / 2, 0.067)
    return sites


def road_paint(paint, streets):
    # Quantised endpoints. Width and grade are applied at runtime. Markings
    # are indicative, not a municipal inventory of individual lane lines.
    result = []
    exclude = box(-720, -625, -510, -581).union(box(-660, -18, 237, 15))

    def emit(a, b, kind):
        mid = Point((a.x + b.x) / 2, (a.y + b.y) / 2)
        if not EXTENT.contains(mid) or exclude.contains(mid) or not streets.covers(mid):
            return
        if not EXTENT.covers(a) or not EXTENT.covers(b):
            return
        if a.distance(b) > 0.11:
            result.append([kind, *[round(x * 100) for x in (a.x, a.y, b.x, b.y)]])

    prepare(streets)
    for kind, line, lanes in paint:
        if kind == "cross":
            for d in np.arange(0.7, line.length - 0.35, 1.02):
                a, b = line.interpolate(d - 0.5), line.interpolate(d + 0.5)
                p = line.interpolate(d)
                n = np.array([a.y - b.y, b.x - a.x])
                if np.linalg.norm(n) < 0.1:
                    continue
                n *= 1.32 / np.linalg.norm(n)
                center = np.array(p.coords[0])
                if streets.covers(p.buffer(0.42)):
                    emit(Point(center - n), Point(center + n), 2)
        elif kind == "median":
            for a, b in zip(line.coords, list(line.coords)[1:]):
                emit(Point(a), Point(b), 1)
        elif lanes >= 2:
            for i in range(1, min(lanes, 4)):
                offset = (i - min(lanes, 4) / 2) * 3.28
                axis = line.offset_curve(offset) if offset else line
                for k in np.arange(3, axis.length - 4, 9):
                    emit(axis.interpolate(k), axis.interpolate(k + 3.1), 0)
    return result


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--import-osm", type=Path)
    parser.add_argument("--layout-only", action="store_true")
    args = parser.parse_args()
    OUT.mkdir(exist_ok=True)
    if args.import_osm:
        extract(args.import_osm)
    data = read(SOURCE)
    parking, aisles, streets, walks, paint, greens, islands, reserved = collect(data)
    planting = combined(islands)
    paved = combined(streets)
    # Keep the higher resolution local survey of the two new courtyard
    # networks, including their steps, surface joints and tree clearances.
    detailed = read(ROOT / "data/metadata/quad-carson-grounds.json")["sites"]
    survey = combined(
        [
            LineString(line).buffer(width_m * 0.5 + 1.3)
            for site in detailed.values()
            for width_m, line in site["paths"]
        ]
    )
    prepare(survey)
    paths = combined(
        [
            area
            for area in walks
            if not survey.intersects(area)
            or area.intersection(survey).area < area.area * 0.76
        ]
    )
    # The older OSM service loop here cuts across the new planted paths.
    paved = paved.difference(box(-45, -54, -22, -19))
    strips = road_paint(paint, paved)
    lots = combined([a for _, a, _ in parking]).difference(planting)
    drive = paved.union(lots)
    report = {
        "source": descriptor(SOURCE),
        "features": len(data["features"]),
        "parking": len(parking),
        "parkingAreaM2": round(lots.area),
        "streets": len(streets),
        "walks": len(walks),
        "pathsAreaM2": round(paths.area),
        "planting": len(greens),
        "crossings": sum(k == "cross" for k, *_ in paint),
    }
    print(report, flush=True)
    meta = APP / "data/ground-cover.json"
    if not args.layout_only:
        report["desktop"] = atlas(3072, drive, paths, greens, parking, "surfaces.webp")
        report["mobile"] = atlas(
            2048, drive, paths, greens, parking, "surfaces-mobile.webp"
        )
    else:
        for field in ("desktop", "mobile"):
            report[field] = read(meta)[field]
    slots = parking_layout(parking, aisles, paths, planting, reserved)
    by_lot = Counter(b[0] for b in slots)
    print("bays", len(slots), "lots", len(by_lot), by_lot.most_common(12))
    index = OUT / "bays.json"
    write(
        index,
        {
            "roadPaintCm": strips,
            "attribution": ATTRIBUTION,
            "license": LICENSE,
            "format": "[way or relation ID, east m, north m, yaw rad, add paint]",
            "status": "Visual estimates, not a capacity or permitted parking guide.",
            "bays": slots,
        },
    )
    report["layout"] = {
        **descriptor(index),
        "paint": len(strips),
        "bays": len(slots),
        "lots": len(by_lot),
    }
    write(OUT / "site-bays.json", authored_bays())
    report["siteBays"] = descriptor(OUT / "site-bays.json")
    meta.write_bytes((json.dumps(report, indent=2, ensure_ascii=False) + "\n").encode())


if __name__ == "__main__":
    main()
