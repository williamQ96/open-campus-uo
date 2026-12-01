# SPDX-License-Identifier: Apache-2.0
"""Register the dated campus cross-path and south Moss Street parking approaches."""

import argparse
from importlib import import_module
from pathlib import Path

from shapely import segmentize
from shapely.geometry import LineString, Polygon, box
from shapely.ops import unary_union

south = import_module("build-moss-south-walk")
site = south.site
PACKAGE = "moss-seventeenth-review"
SPEC = site.root / "data/metadata/moss-seventeenth.json"
PAVING = "moss-seventeenth-paving"
CROSSING = "moss-seventeenth-crosswalk"
MARKS = "moss-seventeenth-parking-markings"
CHEVRONS = "moss-seventeenth-hump-markings"
JOINTS = "moss-seventeenth-sidewalk-joints"
CURB = "moss-seventeenth-curbs"
SOIL = "moss-seventeenth-planting-beds"
TREES = "moss-seventeenth-planting"
POSTS = "moss-seventeenth-street-furniture"
ASPHALT = (101, 101, 97)
LOT = (120, 117, 106)
PAVEMENT = (170, 164, 148)
DRIVE = (163, 159, 146)
ROAD_LIFT = south.ROAD_LIFT
WALK_LIFT = south.WALK_LIFT


def plan(spec):
    previous = unary_union(south.footprints(site.read(south.SPEC))[:-1])
    road = Polygon(spec["road_outline"]).difference(previous)
    beds = unary_union([Polygon(row["outline"]) for row in spec["planting"]])
    beds = beds.difference(previous.union(road))
    ramps = [box(*row["bounds"]) for row in spec["ramps"]]
    ramp_union = unary_union(ramps)
    west, _, east, _ = unary_union(
        [*ramps, *[box(*limits) for limits in spec["crossing_bars"]]]
    ).bounds
    crossing_extents = box(west, ramps[1].bounds[3], east, ramps[0].bounds[1])
    paths = unary_union(
        [south.junction.moss.strip(w["points"], w["width"]) for w in spec["walks"]]
    )
    paths = paths.difference(previous.union(ramp_union).union(crossing_extents))
    beds = beds.difference(paths.union(ramp_union).union(crossing_extents))
    paths = paths.difference(road)
    free = previous.union(road).union(paths).union(ramp_union).union(beds)
    parking = unary_union([box(*b) for b in spec["surface_bays"]]).difference(free)
    lot = Polygon(spec["lot_outline"]).difference(free.union(parking))
    return previous, road, paths, ramps, parking, lot, beds


def route_coverage(spec):
    _, _, walks, ramps, _, lot, _ = plan(spec)
    lane = south.junction.moss.strip(spec["walks"][0]["points"], 1.54)
    return walks.union(unary_union(ramps)).union(lot.intersection(lane))


def paint_lot(spec, field, pave):
    stripes, parts = [], []
    paint = ROAD_LIFT + 0.009
    for span in spec["stalls"]:
        w, s, e, n = span["bounds"]
        if span["axis"] == 0:
            stripes.extend(box(x - 0.042, s, x + 0.042, n) for x in span["stripes"])
        else:
            stripes.extend(box(w, y - 0.042, e, y + 0.042) for y in span["stripes"])
    stripes.extend(south.hatches(b) for b in spec["aisles"])
    site.drape(
        parts, field, unary_union(stripes).intersection(pave), south.WHITE, paint, 0.53
    )
    for x, y in spec["access"]:
        surface = box(x - 0.48, y - 0.44, x + 0.48, y + 0.44)
        assert pave.covers(surface), (x, y)
        site.drape(parts, field, surface, (111, 139, 161), paint, 0.24)
        site.drape(
            parts,
            field,
            south.accessible_symbol(x, y),
            south.WHITE,
            paint + 0.004,
            0.19,
        )
    return parts


def route_paths(spec, paving, obstacles, graph, parent):
    a, b, c, d = [walk["points"] for walk in spec["walks"]]
    points = {tuple(v) for v in graph["nodes_enu_m"]}
    points.update(tuple(v) for p in parent for v in p["points_enu_m"])
    out = []
    for coords, link in ((a, False), (b, False), (c, False), (d, True)):
        assert tuple(coords[0]) in points and (
            not link or tuple(coords[-1]) in points
        ), coords
        line = LineString(coords)
        assert line.buffer(0.405, cap_style="flat").difference(paving).area < 1e-7, (
            coords
        )
        assert min(line.distance(piece) for piece in obstacles) > 0.465, coords
        nodes = [list(v) for v in segmentize(line, 3.32).coords]
        entry = dict(
            anchor_enu_m=nodes[0], points_enu_m=nodes[1:-1] if link else nodes[1:]
        )
        if link:
            entry["end_enu_m"] = nodes[-1]
        out.append(entry)
        points.update(map(tuple, nodes))
    return out


def build(stage, audit):
    spec = site.read(SPEC)
    scene = site.scene
    manifest = site.read(scene / "manifest.json")
    config = site.read(scene / "presentation.json")
    files = {
        key: scene / f"{key}-review/site.json"
        for key in spec["pins"]
        if key not in ("heightfield", "navigation")
    }
    files.update(
        heightfield=scene / manifest["heightfield_url"],
        navigation=scene / "navigation.json",
    )
    assert spec["pins"] == {k: site.pin(v) for k, v in files.items()}
    field = site.read(files["heightfield"])
    before, road, walks, ramps, parking, lot, beds = plan(spec)
    pavement = unary_union([road, walks, parking, lot, *ramps])
    for label in ("kalapuya", "global-scholars", "moss-street"):
        (record,) = [
            x for x in site.read(files[label])["buildings"] if x["footprint_enu_m"]
        ]
        facade = Polygon(
            record["footprint_enu_m"], record.get("footprint_holes_enu_m", [])
        )
        assert facade.distance(pavement) > 0.16, label
    parts = []
    road_height = south.road_grade(field, spec)
    site.landscape.top_surface(parts, road, road_height, ASPHALT, cell=0.52)
    for shape, color, lift, cell in (
        (walks, PAVEMENT, WALK_LIFT, 0.43),
        (parking, DRIVE, ROAD_LIFT, 0.61),
        (lot, LOT, ROAD_LIFT, 0.79),
    ):
        site.drape(parts, field, shape, color, lift, cell)
    for row, shape in zip(spec["ramps"], ramps, strict=True):
        elevation = south.junction.ramp_elevation(field, row | {"axis": 1})
        site.landscape.top_surface(parts, shape, elevation, PAVEMENT, cell=0.31)

    crossing = []
    for limits in spec["crossing_bars"]:
        outline = box(*limits)
        assert lot.covers(outline), limits
        site.drape(crossing, field, outline, (204, 200, 182), ROAD_LIFT + 0.008, 0.30)
    paint = paint_lot(spec, field, lot.union(parking))
    arrows = south.road_paint(spec, road, road_height)
    joints = south.junction.sidewalk_joints(
        dict(
            sidewalks=[dict(axis=w["points"], width=w["width"]) for w in spec["walks"]]
        ),
        field,
        walks,
        unary_union(ramps),
    )
    curb, soil, trees, obstacles = south.vegetation(
        dict(beds=spec["planting"]), field, beds, pavement
    )
    fixtures, poles = south.furniture(spec, field)
    obstacles.extend(poles)
    previous = site.read(files["moss-south-walk"])["walkable_ground"]["paths"]
    paths = route_paths(
        spec,
        pavement.union(before),
        obstacles,
        site.read(files["navigation"]),
        previous,
    )
    min_e, min_n, max_e, max_n = pavement.bounds
    x = (min_e + max_e) / 2
    ground_bounds = [[min_e, min_n, x, max_n], [x, min_n, max_e, max_n]]
    stage.mkdir(exist_ok=True, parents=True)
    glb, desc = stage / "site.glb", stage / "site.json"
    faces = site.export(
        glb,
        (PAVING, parts, "landscape-surface"),
        (CROSSING, crossing, "landscape-surface"),
        (MARKS, paint, "landscape-surface"),
        (CHEVRONS, arrows, "landscape-surface"),
        (JOINTS, joints, "landscape-surface"),
        (CURB, curb, "landscape-surface"),
        (SOIL, soil, "landscape-surface"),
        (TREES, trees, "landscape-vegetation"),
        (POSTS, fixtures, "landscape-detail"),
        surface_layer=PAVING,
    )
    site.fairmount.write_json(
        desc,
        dict(
            source_presentation_sha256=config["asset_sha256"],
            source_base_model_sha256=manifest["model"]["sha256"],
            source_heightfield_sha256=spec["pins"]["heightfield"],
            source_navigation_sha256=spec["pins"]["navigation"],
            prerequisite_site_sha256=spec["pins"]["moss-south-walk"],
            url=f"{PACKAGE}/site.glb",
            sha256=site.pin(glb),
            ground_node=PAVING,
            buildings=[],
            closed_site_boxes_enu_m=[list(piece.bounds) for piece in obstacles],
            walkable_ground=dict(bounds_enu_m=ground_bounds, paths=paths),
        ),
        compact=True,
    )
    stats = dict(
        road_m2=round(road.area, 3),
        parking_lot_m2=round(lot.area + parking.area, 3),
        sidewalk_m2=round(walks.union(unary_union(ramps)).area, 3),
        planted_m2=round(beds.area, 3),
        west_walk_m=round(LineString(spec["walks"][0]["points"]).length, 3),
        crossing_bars=len(spec["crossing_bars"]),
        ramp_mouths=len(ramps),
        beds=len(spec["planting"]),
        parking_stripes=sum(len(w["stripes"]) for w in spec["stalls"]),
        hump_arrows=len(spec["chevrons"]),
        collision_boxes=len(obstacles),
        route_edges=sum(len(p["points_enu_m"]) + int("end_enu_m" in p) for p in paths),
        faces=faces,
        asset_sha256=site.pin(glb),
        descriptor_sha256=site.pin(desc),
    )
    site.fairmount.write_json(audit, stats)
    print(stats)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--stage", type=Path, required=True)
    parser.add_argument("--audit", type=Path, required=True)
    args = parser.parse_args()
    build(args.stage, args.audit)
