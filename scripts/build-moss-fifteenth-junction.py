# SPDX-License-Identifier: Apache-2.0
"""Register the existing East 15th Avenue and Moss Street junction."""

import argparse
from importlib import import_module
from pathlib import Path

import numpy as np
from shapely import segmentize
from shapely.affinity import affine_transform
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import unary_union

moss = import_module("build-bean-moss-walk")
site = moss.site
PACKAGE = "moss-fifteenth-junction-review"
SPEC = site.root / "data/metadata/moss-fifteenth-junction.json"
PAVING = "moss-fifteenth-paving"
MARKINGS = "moss-fifteenth-drive-markings"
JOINTS = "moss-fifteenth-walk-joints"
PANEL = "moss-fifteenth-tactile"
KERB = "moss-fifteenth-curbs"
BEDS = "moss-fifteenth-planting-beds"
PLANTS = "moss-fifteenth-planting"
FIXTURES = "moss-fifteenth-street-fixtures"
CONCRETE = (171, 165, 148)
ROAD_CONCRETE = (160, 158, 144)
ASPHALT = (105, 102, 96)
EXISTING_ASPHALT = (95, 99, 98)
ROAD_LIFT = 0.067
WALK_LIFT = 0.085


def footprints(spec):
    prior = moss.route_coverage(site.read(moss.SPEC))
    axes = [LineString(row["points"]) for row in spec["paths"]]
    crossing_spurs = [moss.strip(axis.coords, 1.55) for axis in axes[:4]]
    asphalt = Polygon(spec["asphalt_outline"])
    approaches = unary_union([Polygon(row) for row in spec["concrete_approaches"]])
    ramps = [box(*row["bounds"]) for row in spec["ramps"]]
    sidewalks = unary_union(
        [moss.strip(row["axis"], row["width"]) for row in spec["sidewalks"]]
    )
    # Square-ended sidewalk strips can protrude past the curb ramp toe.
    # Fill that approach from road level so the toe meets the road at grade.
    extensions = []
    for ramp in spec["ramps"]:
        bounds = ramp["bounds"].copy()
        axis = ramp["axis"]
        if ramp["lift"][0] < ramp["lift"][1]:
            bounds[axis + 2] = bounds[axis] + 0.001
            bounds[axis] -= 0.99
        else:
            bounds[axis] = bounds[axis + 2] - 0.001
            bounds[axis + 2] += 0.99
        extensions.append(box(*bounds))
    sidewalks = sidewalks.difference(unary_union(extensions))
    links = unary_union(crossing_spurs).difference(prior.union(sidewalks))
    east_west_legs = links.difference(asphalt).intersection(box(335, -250, 374, -238.4))
    approach_surface = approaches.union(east_west_legs).difference(asphalt)
    asphalt_surface = asphalt.union(links.difference(approach_surface))
    reserved = sidewalks.union(unary_union(ramps)).union(prior)
    return (
        prior,
        sidewalks.difference(prior),
        asphalt_surface.difference(reserved),
        approach_surface.difference(reserved),
        ramps,
    )


def drape_road(parts, field, outline, color, *, asphalt):
    site.drape(parts, field, outline, color, ROAD_LIFT, 0.46)
    mesh = parts[-1]
    e, n = mesh.vertices[:, 0], -mesh.vertices[:, 2]
    if asphalt:
        distance = np.minimum(-228.25 - n, n + 257.9)
        blend = np.clip(distance / 3.3, 0, 1)[:, None]
        tones = np.asarray(EXISTING_ASPHALT) * (1 - blend) + np.asarray(color) * blend
    else:
        tones = np.broadcast_to(color, (len(e), 3))
    texture = (np.sin(e * 3.01 + n * 1.62) + np.cos(e * 1.71 - n * 2.39)) * 1.2
    colors = mesh.visual.vertex_colors.copy()
    colors[:, :3] = np.rint(tones + texture[:, None]).astype(np.uint8)
    mesh.visual.vertex_colors = colors


def sidewalk_joints(spec, field, walks, ramps):
    joints = []
    surface = walks.difference(ramps.buffer(0.13))
    for row in spec["sidewalks"]:
        for a, b in zip(row["axis"], row["axis"][1:]):
            vector = np.asarray(b) - a
            length = np.linalg.norm(vector)
            axis = vector / length
            edge = np.array([-axis[1], axis[0]]) * (row["width"] / 2)
            for at in np.arange(1.70, length - 0.61, 1.76):
                center = a + axis * at
                seam = site.landscape.rect_on(center - edge, center + edge, 0.018)
                seam = seam.intersection(surface)
                if not seam.is_empty:
                    site.drape(
                        joints, field, seam, (155, 151, 134), WALK_LIFT + 0.003, 0.39
                    )
    return joints


def route_coverage(spec):
    _, walks, asphalt, concrete, ramps = footprints(spec)
    routes = unary_union([moss.strip(row["points"], 1.08) for row in spec["paths"]])
    paving = unary_union([walks, asphalt, concrete, *ramps])
    return paving.intersection(routes).union(walks).union(unary_union(ramps))


def bike_arrow():
    """Make the faded road symbol as thin filled strokes on the road surface."""
    rims = []
    for x in (-0.41, 0.42):
        wheel = Point(x, -0.15)
        rims.append(
            wheel.buffer(0.212, quad_segs=11).difference(
                wheel.buffer(0.17, quad_segs=11)
            )
        )
    strokes = [
        [(-0.41, -0.15), (-0.24, 0.18), (0.20, 0.18), (-0.03, -0.15), (-0.41, -0.15)],
        [(-0.24, 0.18), (-0.03, -0.15), (0.42, -0.15), (0.26, 0.33), (0.38, 0.33)],
        [(-0.33, 0.20), (-0.16, 0.20)],
        [(0.62, -0.39), (0.86, 0), (0.62, 0.39)],
        [(0.83, -0.39), (1.07, 0), (0.83, 0.39)],
    ]
    return unary_union(
        rims
        + [
            LineString(stroke).buffer(0.028, join_style="mitre", cap_style="flat")
            for stroke in strokes
        ]
    )


def markings(spec, field, asphalt, concrete):
    parts = []

    def height(e, n):
        return site.ground_height(field, e, n) + ROAD_LIFT + 0.009

    for bounds in spec["drive_bars"]:
        stripe = box(*bounds)
        assert asphalt.covers(stripe), bounds
        site.landscape.top_surface(parts, stripe, height, (189, 184, 166), cell=0.29)
    for e, n, direction in spec["sharrows"]:
        stencil = affine_transform(bike_arrow(), [direction, 0, 0, direction, e, n])
        assert concrete.covers(stencil), (e, n)
        site.landscape.top_surface(parts, stencil, height, (177, 172, 154), cell=0.23)
    return parts


def ramp_elevation(field, ramp):
    dimension = ramp["axis"]
    limits = ramp["bounds"][dimension::2]
    lift = ramp["lift"]

    def height(e, n):
        at = (e, n)[dimension]
        return site.ground_height(field, e, n) + float(np.interp(at, limits, lift))

    return height


def tactile_panel(row, ramp, elevation):
    e, n, width, length = row
    shape = box(e - width / 2, n - length / 2, e + width / 2, n + length / 2)
    assert ramp.covers(shape)
    parts = []
    site.landscape.top_surface(
        parts, shape, lambda x, y: elevation(x, y) + 0.006, (190, 153, 76), cell=0.20
    )
    west, south, east, north = shape.bounds
    for x in np.arange(west + 0.063, east - 0.038, 0.102):
        for y in np.arange(south + 0.062, north - 0.038, 0.102):
            site.orb(
                parts,
                (x, y, elevation(x, y) + 0.010),
                (0.024, 0.024, 0.013),
                (217, 179, 92),
                subdivisions=0,
            )
    return parts


def plantings(spec, field, ground, road):
    curbs, beds, plants, obstacles = [], [], [], []
    planted = []
    for row in spec["beds"]:
        outline = Polygon(row["outline"]).difference(ground.buffer(0.025))
        assert outline.is_valid and outline.area > 2.0, row["id"]
        planted.append(outline)
        site.drape(beds, field, outline, tuple(row["color"]), 0.076, 0.48)
        # Curbs follow the planted side of the edge and leave both ramp ends clear.
        roadside = outline.boundary.intersection(road.buffer(0.80))
        curb = roadside.buffer(0.12).intersection(outline).difference(ground)
        if not curb.is_empty:
            for piece in site.landscape.geometry.sections(curb):
                mesh = site.landscape.cap(piece, 0.047, 0.143, (151, 144, 129))
                mesh.vertices[:, 1] += [
                    site.ground_height(field, east, -south)
                    for east, _, south in mesh.vertices
                ]
                curbs.append(mesh)
    soil = unary_union(planted)

    for i, (e, n, height, radius) in enumerate(spec["fixtures"]["trees"]):
        assert soil.covers(Point(e, n)), (e, n)
        z = site.ground_height(field, e, n) + 0.075
        stem = 0.11 + i * 0.024
        site.cylinder_between(
            plants,
            (e, n, z - 0.03),
            (e + 0.11, n + 0.05, z + height * 0.75),
            stem,
            (99, 87, 64),
        )
        obstacles.append(box(e - stem, n - stem, e + stem, n + stem))
        for j, (dx, dy) in enumerate(((0.54, 0.16), (-0.57, 0.32), (0, -0.60), (0, 0))):
            x, y = e + dx * radius, n + dy * radius
            crown = z + height * (0.68 + 0.07 * j)
            site.cylinder_between(
                plants,
                (e, n, z + height * 0.37),
                (x, y, crown),
                stem * 0.46,
                (101, 89, 63),
                sides=7,
            )
            site.orb(
                plants,
                (x, y, crown),
                (radius * 0.68, radius * 0.68, height * 0.25),
                [(94, 119, 59), (103, 128, 66), (81, 112, 57), (115, 131, 67)][j],
            )
    for e, n, height, radius in spec["fixtures"]["shrubs"]:
        assert soil.covers(Point(e, n)), (e, n)
        z = site.ground_height(field, e, n) + 0.075
        for j in (-1, 0, 1):
            site.orb(
                plants,
                (e + radius * j * 0.43, n, z + height * 0.53),
                (radius * 0.55, radius * 0.60, height * (0.52 - abs(j) * 0.1)),
                [(116, 129, 77), (130, 145, 91), (102, 122, 72)][j + 1],
            )
    return curbs, beds, plants, obstacles, soil


def fixtures(spec, field):
    parts, obstacles = [], []

    def at(point, radius):
        e, n = point
        obstacles.append(box(e - radius, n - radius, e + radius, n + radius))
        return e, n, site.ground_height(field, e, n) + 0.075

    e, n, z = at(spec["lamp"], 0.13)
    parts.extend(moss.commons.lamp_at(e, n, z))
    e, n, z = at(spec["sign"], 0.045)
    site.cylinder_between(
        parts, (e, n, z - 0.04), (e, n, z + 2.2), 0.039, (104, 112, 106)
    )
    site.solid(
        parts,
        box(e - 0.255, n - 0.058, e + 0.255, n - 0.010),
        z + 1.51,
        z + 2.25,
        (42, 64, 51),
    )
    for title, offset, size in (("B-EAST", 2.035, 0.059), ("PERMIT", 1.898, 0.047)):
        site.text_strokes(
            parts,
            title,
            lambda u, v: (e + u, n - 0.063, z + offset + v),
            size * 0.68,
            size,
            (222, 221, 201),
        )
    for point in spec["yellow_posts"]:
        e, n, z = at(point, 0.065)
        site.cylinder_between(
            parts, (e, n, z - 0.045), (e, n, z + 0.83), 0.060, (188, 161, 87)
        )
    return parts, obstacles


def walk_paths(spec, paving, obstacles, predecessors):
    taken = {tuple(point) for row in predecessors for point in row["points_enu_m"]}
    branches = []
    for row in spec["paths"]:
        line = LineString(row["points"])
        linked = row.get("end_link", False)
        assert tuple(line.coords[0]) in taken, row["id"]
        assert not linked or tuple(line.coords[-1]) in taken, row["id"]
        assert line.buffer(0.40, cap_style="flat").difference(paving).area < 1e-7, row[
            "id"
        ]
        assert min(line.distance(obstacle) for obstacle in obstacles) > 0.465, row["id"]
        coords = [list(point) for point in segmentize(line, 3.05).coords]
        branch = dict(
            anchor_enu_m=coords[0], points_enu_m=coords[1:-1] if linked else coords[1:]
        )
        if linked:
            branch["end_enu_m"] = coords[-1]
        taken.update(map(tuple, coords))
        branches.append(branch)
    return branches


def build(stage, audit):
    spec = site.read(SPEC)
    scene = site.scene
    config = site.read(scene / "presentation.json")
    manifest = site.read(scene / "manifest.json")
    dependencies = {
        "moss": scene / moss.PACKAGE / "site.json",
        "commons": scene / moss.commons.PACKAGE / "site.json",
        "stair": scene / moss.prior_stair.PACKAGE / "site.json",
        "starlin": scene / moss.starlin.PACKAGE / "site.json",
        "navigation": scene / "navigation.json",
        "heightfield": scene / manifest["heightfield_url"],
    }
    assert spec["pins"] == {key: site.pin(path) for key, path in dependencies.items()}
    field = site.read(dependencies["heightfield"])
    prior, walks, asphalt, concrete, ramps = footprints(spec)
    heights = [ramp_elevation(field, ramp) for ramp in spec["ramps"]]
    ramp_set = unary_union(ramps)
    paving = []
    drape_road(paving, field, asphalt, ASPHALT, asphalt=True)
    drape_road(paving, field, concrete, ROAD_CONCRETE, asphalt=False)
    site.drape(paving, field, walks.difference(ramp_set), CONCRETE, WALK_LIFT, 0.46)
    joints = sidewalk_joints(spec, field, walks, ramp_set)
    for shape, height in zip(ramps, heights, strict=True):
        site.landscape.top_surface(
            paving, shape.difference(prior), height, CONCRETE, cell=0.26
        )
    paint = markings(spec, field, asphalt, concrete)
    panel = tactile_panel(spec["tactile"], ramps[0], heights[0])
    full = unary_union([prior, walks, asphalt, concrete, ramp_set])
    curbs, beds, plants, obstacles, soil = plantings(
        spec, field, full, asphalt.union(concrete)
    )
    details, posts = fixtures(spec["fixtures"], field)
    obstacles.extend(posts)
    inherited = site.read(dependencies["moss"])["walkable_ground"]["paths"]
    branches = walk_paths(spec, full, obstacles, inherited)
    stage.mkdir(parents=True, exist_ok=True)
    glb, desc = stage / "site.glb", stage / "site.json"
    faces = site.export(
        glb,
        (PAVING, paving, "landscape-surface"),
        (MARKINGS, paint, "landscape-surface"),
        (JOINTS, joints, "landscape-surface"),
        (PANEL, panel, "landscape-surface"),
        (KERB, curbs, "landscape-surface"),
        (BEDS, beds, "landscape-surface"),
        (PLANTS, plants, "landscape-vegetation"),
        (FIXTURES, details, "landscape-detail"),
        surface_layer=PAVING,
    )
    site.fairmount.write_json(
        desc,
        dict(
            source_presentation_sha256=config["asset_sha256"],
            source_base_model_sha256=manifest["model"]["sha256"],
            source_heightfield_sha256=spec["pins"]["heightfield"],
            source_navigation_sha256=spec["pins"]["navigation"],
            prerequisite_site_sha256=spec["pins"]["moss"],
            url=f"{PACKAGE}/site.glb",
            sha256=site.pin(glb),
            ground_node=PAVING,
            buildings=[],
            closed_site_boxes_enu_m=[list(item.bounds) for item in obstacles],
            walkable_ground=dict(
                bounds_enu_m=[list(full.difference(prior).bounds)], paths=branches
            ),
        ),
        compact=True,
    )
    summary = dict(
        asphalt_m2=round(asphalt.area, 3),
        concrete_road_m2=round(concrete.area, 3),
        pedestrian_pavement_m2=round(walks.union(ramp_set).area, 3),
        planting_m2=round(soil.area, 3),
        ramp_pieces=len(ramps),
        route_edges=sum(len(b["points_enu_m"]) + ("end_enu_m" in b) for b in branches),
        route_arms=[row["id"] for row in spec["paths"]],
        stop_bars=len(spec["drive_bars"]),
        sharrows=len(spec["sharrows"]),
        collision_boxes=len(obstacles),
        faces=faces,
        asset_sha256=site.pin(glb),
        descriptor_sha256=site.pin(desc),
    )
    site.fairmount.write_json(audit, summary)
    print(summary)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--stage", type=Path, required=True)
    parser.add_argument("--audit", type=Path, required=True)
    args = parser.parse_args()
    build(args.stage, args.audit)
