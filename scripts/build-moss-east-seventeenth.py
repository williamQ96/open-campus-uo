# SPDX-License-Identifier: Apache-2.0
"""Build the dated public Moss Street approaches to East 17th Avenue."""

import argparse
from importlib import import_module
from pathlib import Path

import numpy as np
from shapely import segmentize
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import unary_union

crosspath = import_module("build-moss-seventeenth")
moss = crosspath.south
junction = moss.junction
site = moss.site
PACKAGE = "moss-east-seventeenth-review"
SPEC = site.root / "data/metadata/moss-east-seventeenth.json"
PAVING = "moss-east-seventeenth-paving"
PAINT = "moss-east-seventeenth-crosswalk-markings"
LOADING = "moss-east-seventeenth-loading-and-parking"
CHEVRONS = "moss-east-seventeenth-hump-markings"
CURB = "moss-east-seventeenth-curbs"
JOINTS = "moss-east-seventeenth-walk-joints"
BEDS = "moss-east-seventeenth-planting-beds"
PLANTS = "moss-east-seventeenth-planting"
FURNITURE = "moss-east-seventeenth-street-furniture"
ROAD_LIFT = moss.ROAD_LIFT
WALK_LIFT = moss.WALK_LIFT
ASPHALT = (104, 103, 98)
CONCRETE = (158, 153, 142)
WALK = (171, 165, 148)
WHITE = (208, 203, 186)
GOLD = (190, 166, 105)


def footprints(spec):
    old, road, walks, ramps, parking, lot, _ = crosspath.plan(site.read(crosspath.SPEC))
    prior = unary_union([old, road, walks, *ramps, parking, lot])
    road = Polygon(spec["moss_road"]).union(Polygon(spec["cross_road"]))
    roadway = road.difference(prior)
    platforms = [box(*row["bounds"]).difference(prior) for row in spec["ramps"]]
    ramp_union = unary_union(platforms)
    all_walks = unary_union(
        [junction.moss.strip(row["points"], row["width"]) for row in spec["walks"]]
    )
    # Bridge the short gaps between the curb mouths and roadway using road level.
    links = unary_union(
        [junction.moss.strip(row["points"], 1.13) for row in spec["walks"]]
    )
    toes = []
    for ramp in spec["ramps"]:
        bounds = ramp["bounds"].copy()
        axis = ramp["axis"]
        if ramp["lift"][0] < ramp["lift"][1]:
            bounds[axis + 2] = bounds[axis]
            bounds[axis] -= 0.65
        else:
            bounds[axis] = bounds[axis + 2]
            bounds[axis + 2] += 0.65
        toes.append(box(*bounds))
    roadway = roadway.union(links.intersection(unary_union(toes))).difference(prior)
    walks = all_walks.difference(prior.union(ramp_union).union(roadway))
    concrete = (
        Polygon(spec["concrete_node"]).intersection(roadway).difference(ramp_union)
    )
    asphalt = roadway.difference(concrete.union(ramp_union))
    parking = unary_union(
        [box(*row["bounds"]) for row in spec["bays"]] + [box(*spec["loading_zone"])]
    )
    parking = parking.difference(prior.union(roadway).union(walks).union(ramp_union))
    plants = unary_union([Polygon(row["outline"]) for row in spec["beds"]])
    beds = plants.difference(
        prior.union(roadway).union(walks).union(parking).union(ramp_union)
    )
    return prior, asphalt, concrete, walks, platforms, parking, beds


def route_coverage(spec):
    _, asphalt, concrete, walks, ramps, parking, _ = footprints(spec)
    axis = unary_union(
        [junction.moss.strip(row["points"], 1.12) for row in spec["walks"]]
    )
    return walks.union(unary_union(ramps)).union(
        asphalt.union(concrete).union(parking).intersection(axis)
    )


def asphalt_height(field, spec):
    west, east = spec["east_hump"]

    def height(e, n):
        rise = np.clip(min(e - west + 0.55, east + 0.55 - e) / 0.55, 0, 1)
        return site.ground_height(field, e, n) + ROAD_LIFT + 0.054 * rise

    return height


def crossings(spec, field, pavement):
    parts = []
    north = spec["north_marking"]
    for outlines in (north["bars"], spec["east_marking"]):
        for limits in outlines:
            mark = box(*limits)
            retained = mark.intersection(pavement)
            assert retained.area > mark.area * 0.93, limits
            site.drape(parts, field, retained, WHITE, ROAD_LIFT + 0.008, 0.30)
    for e, n, radius in north["disks"]:
        mark = Point(e, n).buffer(radius, quad_segs=18)
        assert pavement.covers(mark), (e, n)
        site.drape(parts, field, mark, GOLD, ROAD_LIFT + 0.009, 0.28)
    return parts


def yellow_and_white(spec, field, paving):
    parts = []
    spans = []
    for row in spec["bays"]:
        w, _, e, _ = row["bounds"]
        spans.extend(
            box(w + 0.076, n - 0.042, e - 0.076, n + 0.042) for n in row["lines"]
        )
    site.drape(
        parts,
        field,
        unary_union(spans).intersection(paving),
        WHITE,
        ROAD_LIFT + 0.008,
        0.39,
    )
    w, s, e, n = spec["loading_zone"]
    hatch = []
    for at in np.arange(s - 0.7, n, 0.84):
        line = LineString([(w, at), (e, at + 0.88)])
        hatch.append(line.buffer(0.037, cap_style="flat"))
    outlines = unary_union(hatch).union(
        box(*spec["loading_zone"]).boundary.buffer(0.041)
    )
    zone = outlines.intersection(box(*spec["loading_zone"]).intersection(paving))
    site.drape(parts, field, zone, GOLD, ROAD_LIFT + 0.009, 0.34)
    return parts


def hump_marking(spec, asphalt, height):
    parts = []
    for e, n, bearing in spec["east_chevrons"]:
        stroke = LineString(
            [(e - 0.62 * bearing, n - 0.78), (e, n), (e - 0.62 * bearing, n + 0.78)]
        )
        line = stroke.buffer(0.085, cap_style="flat", join_style="mitre")
        assert asphalt.covers(line), (e, n)
        site.landscape.top_surface(
            parts, line, lambda e, n: height(e, n) + 0.008, WHITE, cell=0.33
        )
    return parts


def yellow_kerbs(spec, field, ramp_union, full):
    parts = []
    for line in spec["curb_lines"]:
        rim = (
            LineString(line)
            .buffer(0.075, cap_style="flat")
            .difference(ramp_union.buffer(0.05))
        )
        rim = rim.difference(full.buffer(-0.115))
        site.drape(parts, field, rim, GOLD, 0.134, 0.47)
    return parts


def walk_paths(spec, full, obstacles, base_graph, earlier):
    taken = {tuple(point) for point in base_graph["nodes_enu_m"]}
    taken.update(tuple(point) for row in earlier for point in row["points_enu_m"])
    paths = []
    for walk in spec["walks"]:
        axis = LineString(walk["points"])
        end = walk.get("link", False)
        assert tuple(axis.coords[0]) in taken and (
            not end or tuple(axis.coords[-1]) in taken
        ), walk["id"]
        assert axis.buffer(0.405, cap_style="flat").difference(full).area < 1e-7, walk[
            "id"
        ]
        assert min(axis.distance(p) for p in obstacles) > 0.465, walk["id"]
        nodes = [list(p) for p in segmentize(axis, 3.30).coords]
        branch = dict(
            anchor_enu_m=nodes[0], points_enu_m=nodes[1:-1] if end else nodes[1:]
        )
        if end:
            branch["end_enu_m"] = nodes[-1]
        taken.update(map(tuple, nodes))
        paths.append(branch)
    return paths


def build(stage, audit):
    spec = site.read(SPEC)
    scene = site.scene
    manifest = site.read(scene / "manifest.json")
    config = site.read(scene / "presentation.json")
    deps = {
        name: scene / f"{name}-review/site.json"
        for name in spec["pins"]
        if name not in ("heightfield", "navigation")
    }
    deps.update(
        heightfield=scene / manifest["heightfield_url"],
        navigation=scene / "navigation.json",
    )
    assert spec["pins"] == {k: site.pin(f) for k, f in deps.items()}
    field = site.read(deps["heightfield"])
    before, asphalt, concrete, walks, ramps, parking, beds = footprints(spec)
    ramp_union = unary_union(ramps)
    surface = unary_union([asphalt, concrete, walks, ramp_union, parking])
    for label in ("kalapuya", "moss-street"):
        (building,) = site.read(deps[label])["buildings"]
        outline = Polygon(
            building["footprint_enu_m"], building.get("footprint_holes_enu_m", [])
        )
        assert surface.distance(outline) > 0.12, label
    parts = []
    asphalt_z = asphalt_height(field, spec)
    site.landscape.top_surface(parts, asphalt, asphalt_z, ASPHALT, cell=0.54)
    for region, color, lift in (
        (concrete, CONCRETE, ROAD_LIFT),
        (parking, (163, 158, 145), ROAD_LIFT),
        (walks, WALK, WALK_LIFT),
    ):
        site.drape(parts, field, region, color, lift, 0.46)
    for patch, row in zip(ramps, spec["ramps"], strict=True):
        site.landscape.top_surface(
            parts, patch, junction.ramp_elevation(field, row), WALK, cell=0.28
        )
    paint = crossings(spec, field, asphalt.union(concrete))
    curb, soil, plants, obstacles = moss.vegetation(spec, field, beds, surface)
    curb.extend(yellow_kerbs(spec, field, ramp_union, surface))
    fixtures, blockers = moss.furniture(spec, field)
    obstacles.extend(blockers)
    earlier = site.read(deps["moss-seventeenth"])["walkable_ground"]["paths"]
    routes = walk_paths(
        spec, surface.union(before), obstacles, site.read(deps["navigation"]), earlier
    )
    joints = junction.sidewalk_joints(
        dict(
            sidewalks=[
                {"axis": r["points"], "width": r["width"]} for r in spec["walks"]
            ]
        ),
        field,
        walks,
        ramp_union,
    )
    stage.mkdir(exist_ok=True, parents=True)
    mesh, desc = stage / "site.glb", stage / "site.json"
    faces = site.export(
        mesh,
        (PAVING, parts, "landscape-surface"),
        (PAINT, paint, "landscape-surface"),
        (
            LOADING,
            yellow_and_white(spec, field, parking.union(asphalt)),
            "landscape-surface",
        ),
        (CHEVRONS, hump_marking(spec, asphalt, asphalt_z), "landscape-surface"),
        (CURB, curb, "landscape-surface"),
        (JOINTS, joints, "landscape-surface"),
        (BEDS, soil, "landscape-surface"),
        (PLANTS, plants, "landscape-vegetation"),
        (FURNITURE, fixtures, "landscape-detail"),
        surface_layer=PAVING,
    )
    site.fairmount.write_json(
        desc,
        dict(
            source_presentation_sha256=config["asset_sha256"],
            source_base_model_sha256=manifest["model"]["sha256"],
            source_heightfield_sha256=spec["pins"]["heightfield"],
            source_navigation_sha256=spec["pins"]["navigation"],
            prerequisite_site_sha256=spec["pins"]["moss-seventeenth"],
            url=f"{PACKAGE}/site.glb",
            sha256=site.pin(mesh),
            ground_node=PAVING,
            buildings=[],
            closed_site_boxes_enu_m=[list(p.bounds) for p in obstacles],
            walkable_ground=dict(bounds_enu_m=[list(surface.bounds)], paths=routes),
        ),
        compact=True,
    )
    report = dict(
        road_m2=round(asphalt.area + concrete.area, 3),
        sidewalk_m2=round(walks.area + ramp_union.area, 3),
        parking_m2=round(parking.area, 3),
        bed_m2=round(beds.area, 3),
        ramps=len(ramps),
        marked_ids=[435, 3144],
        north_stripes=len(spec["north_marking"]["bars"]),
        north_disks=len(spec["north_marking"]["disks"]),
        east_stripes=len(spec["east_marking"]),
        chevrons=len(spec["east_chevrons"]),
        route_edges=sum(len(p["points_enu_m"]) + int("end_enu_m" in p) for p in routes),
        collision_boxes=len(obstacles),
        faces=faces,
        asset_sha256=site.pin(mesh),
        descriptor_sha256=site.pin(desc),
    )
    site.fairmount.write_json(audit, report)
    print(report)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--stage", type=Path, required=True)
    parser.add_argument("--audit", type=Path, required=True)
    args = parser.parse_args()
    build(args.stage, args.audit)
