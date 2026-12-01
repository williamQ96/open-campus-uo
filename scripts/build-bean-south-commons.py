# SPDX-License-Identifier: Apache-2.0
"""Build the Bean south commons stair, diagonal and planted entry walks."""

import argparse
from importlib import import_module
from pathlib import Path

import numpy as np
from shapely import segmentize
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import unary_union

stair = import_module("build-bean-south-stair")
site, museum, starlin = stair.site, stair.museum, stair.starlin
PACKAGE = "bean-south-commons-review"
SPEC = site.root / "data/metadata/bean-south-commons.json"
PAVING = "bean-south-commons-paving"
TERRAIN = "bean-south-commons-terrain"
RAILS = "bean-south-commons-handrails"
WALLS = "bean-south-commons-retaining"
BEDS = "bean-south-commons-beds"
PLANTS = "bean-south-commons-shrubs"
LIGHT = "bean-south-commons-lamp"
CONCRETE = (171, 165, 148)
TERRAIN_BLEND_M = 1.40


def areas(spec):
    stairs = spec["stairs"]
    west, east = stairs["east_m"]
    lower = stairs["street_noses_north_m"]
    upper = stairs["entry_noses_north_m"]
    northwalk = Polygon(spec["sidewalk_outline"])
    diagonal = LineString(spec["diagonal_axis"]).buffer(
        spec["diagonal_width_m"] / 2, cap_style="flat", join_style="mitre"
    )
    middle = LineString(spec["middle_axis"]).buffer(
        spec["middle_width_m"] / 2, cap_style="flat", join_style="mitre"
    )
    apron = box(west, stairs["street_apron_south_north_m"][0], east, lower[0])
    mid_apron = box(west, lower[-1], east, upper[0])
    entry = Polygon(stairs["entry_outline"])
    flights = [box(west, n[0], east, n[-1]) for n in (lower, upper)]
    return northwalk, diagonal, middle, apron, mid_apron, entry, flights


def route_coverage(spec):
    street, diag, middle, apron, landing, entry, flights = areas(spec)
    return unary_union([street, diag, middle, apron, landing, entry, *flights])


def profile(knots):
    east, heights = np.asarray(knots).T

    def height(e, n):
        return float(np.interp(e, east, heights))

    return height


def descending(paving, west, east, noses, top, bottom):
    levels = np.linspace(top, bottom, len(noses) + 1)
    assert 0.12 <= levels[0] - levels[1] <= 0.18
    for a, b, y in zip(noses[:-1], noses[1:], levels[1:-1], strict=True):
        site.solid(paving, box(west, a, east, b), bottom - 0.24, y, CONCRETE)

    def below(e, n):
        return float(np.interp(n + 0.16, [noses[0] - 0.36, *noses], levels))

    return below


def guarded_flight(rails, walls, spec, noses, high, low):
    west, east = spec["east_m"]
    south, north = noses[0], noses[-1]
    before, after = south - 0.12, north + 0.16
    bounds = [
        stair.cheek_wall(
            walls,
            (west - 0.20, west, before, after, high + 0.13, low + 0.27),
            low - 0.25,
        ),
        stair.cheek_wall(
            walls,
            (east, east + 0.20, before, after, high + 0.12, low + 0.24),
            low - 0.25,
        ),
    ]
    for e in spec["rails_east_m"]:
        positions = [
            (e, before, high + 0.86),
            (e, south, high + 0.86),
            (e, north, low + 0.86),
            (e, after, low + 0.86),
        ]
        for a, b in zip(positions[:-1], positions[1:], strict=True):
            site.cylinder_between(rails, a, b, 0.026, stair.RAIL_COLOR)
        for n, y in (
            (before, high),
            ((south + north) / 2, (high + low) / 2),
            (after, low),
        ):
            rail_y = float(
                np.interp(n, [p[1] for p in positions], [p[2] for p in positions])
            )
            site.cylinder_between(
                rails, (e, n, y - 0.10), (e, n, rail_y), 0.021, stair.RAIL_COLOR
            )
    center = spec["rails_east_m"][1]
    bounds.append(box(center - 0.035, before, center + 0.035, after))
    return bounds


def bed_height(shape, south_edge, north_edge, field):
    _, south, _, north = shape.bounds

    def height(e, n):
        u = float(np.clip((n - south) / (north - south), 0, 1))
        z = (1 - u) * south_edge(e, south) + u * north_edge(e, north) + 0.035
        return min(z, site.ground_height(field, e, n) + 0.052)

    return height


def planting(spec, coverage, street_height, middle_height, entry_height, field):
    soils, shrubs, profiles = [], [], []
    for index, (outline, plants) in enumerate(spec["bed_specs"]):
        shape = Polygon(outline).difference(coverage.buffer(0.075))
        assert shape.is_valid and shape.area > 0.25
        south, north = (
            (street_height, middle_height)
            if index < 2
            else (middle_height, entry_height)
        )
        height = bed_height(shape, south, north, field)
        profiles.append((shape, height))
        site.landscape.top_surface(soils, shape, height, (113, 104, 78), cell=0.31)
        for i, (e, n, rad, h) in enumerate(plants):
            assert shape.covers(Point(e, n).buffer(rad * 0.42)), (e, n)
            y = height(e, n)
            for side in (-1, 0, 1):
                color = [(103, 128, 75), (115, 140, 84), (123, 141, 90)][
                    (index + i + side) % 3
                ]
                site.orb(
                    shrubs,
                    (e + rad * 0.30 * side, n, y + h * 0.46),
                    (rad * 0.53, rad * 0.54, h * 0.55),
                    color,
                )
    return soils, shrubs, profiles


def lamp_at(e, n, z):
    lamp = []
    for low, high, radius in (
        (-0.06, 0.13, 0.121),
        (0.13, 0.31, 0.084),
        (0.31, 2.63, 0.047),
        (2.63, 2.79, 0.083),
    ):
        site.cylinder_between(
            lamp, (e, n, z + low), (e, n, z + high), radius, (51, 79, 63)
        )
    site.orb(
        lamp, (e, n, z + 2.88), (0.163, 0.164, 0.235), (216, 218, 205), subdivisions=2
    )
    site.orb(lamp, (e, n, z + 3.092), (0.079, 0.078, 0.050), (203, 207, 195))
    return lamp


def paths(spec, walkable, obstacles, existing):
    mid = [265.47, -230.0]
    middle = [list(row) for row in spec["middle_axis"]]
    middle.insert(4, mid)
    entries = [
        (spec["diagonal_axis"], False),
        (spec["stair_tie_axis"], True),
        (spec["entry_axis"], False),
        (middle, False),
        (spec["sidewalk_axis"], False),
        (spec["stair_axis"][:6], True),
        ([*spec["stair_axis"][5:], spec["entry_axis"][1]], True),
    ]
    active = {tuple(p) for p in existing}
    out = []
    for rows, join in entries:
        axis = LineString(rows)
        assert tuple(rows[0]) in active, rows[0]
        assert not join or tuple(rows[-1]) in active, rows[-1]
        core = axis.buffer(0.41, cap_style="flat")
        assert core.difference(walkable).area < 1e-7, (rows[0], rows[-1])
        assert all(axis.distance(h) > 0.47 for h in obstacles), axis
        nodes = [list(p) for p in segmentize(axis, 3.3).coords]
        record = dict(
            anchor_enu_m=nodes[0], points_enu_m=nodes[1:-1] if join else nodes[1:]
        )
        if join:
            record["end_enu_m"] = nodes[-1]
        active.update(map(tuple, nodes))
        out.append(record)
    return out


def build(stage, audit, residence_stage=None):
    row = site.read(SPEC)
    scene = site.scene
    conf = site.read(scene / "presentation.json")
    manifest = site.read(scene / "manifest.json")
    field_file = scene / manifest["heightfield_url"]
    nav = scene / "navigation.json"
    foundation = scene / conf["landcover_l2"]["url"]
    residence = residence_stage or scene / "bean-unthank-review/site.json"
    earlier = scene / stair.PACKAGE / "site.json"
    northwalk = scene / starlin.PACKAGE / "site.json"
    assert row["pins"] == dict(
        residence=site.pin(residence),
        bean_stair=site.pin(earlier),
        northwalk=site.pin(northwalk),
        foundation=site.pin(foundation),
        navigation=site.pin(nav),
        heightfield=site.pin(field_file),
    )
    (model,) = [m for m in site.read(residence)["buildings"] if m["campus_id"] == "068"]
    (gate,) = [g for g in model["entrances"] if g["gate"] == "south-commons"]
    s = row["stairs"]
    assert gate["threshold_z_m"] == s["entry_z_m"]
    field = site.read(field_file)
    walker = starlin.north_sidewalk(site.read(starlin.SPEC)).union(
        stair.route_coverage(site.read(stair.SPEC))
    )
    base_site = site.read(site.root / "data/metadata/bean-unthank-site-review.json")
    (gate_source,) = [
        x for x in base_site["models"][0]["entries"] if x["gate"] == "south-commons"
    ]
    retained_landing = Polygon(gate_source["exterior_landing"]["outline_enu_m"])
    facade = Polygon(model["footprint_enu_m"])
    west, east = s["east_m"]
    low_n, high_n = (s[key] for key in ("street_noses_north_m", "entry_noses_north_m"))
    top, middle_z, low = (s[key] for key in ("street_z_m", "middle_z_m", "entry_z_m"))
    sidewalk, diagonal, middle, apron, mid_apron, entry, flights = areas(row)
    coverage = route_coverage(row)
    route_bounds = coverage.union(walker).union(retained_landing)
    assert coverage.intersection(facade).area < 0.005
    paving, ground, rails, walls = [], [], [], []
    lower = descending(paving, west, east, low_n, top, middle_z)
    upper = descending(paving, west, east, high_n, middle_z, low)

    def sidewalk_height(e, n):
        return site.ground_height(field, e, n) + 0.071

    def street_apron(e, n):
        south = s["street_apron_south_north_m"][0]
        return float(np.interp(n, [south, low_n[0]], [sidewalk_height(e, south), top]))

    diag_height, mid_height = (
        profile(row["diagonal_grade_east_z"]),
        profile(row["middle_grade_east_z"]),
    )
    meshes = [
        (entry.difference(retained_landing), lambda e, n: low),
        (mid_apron, lambda e, n: middle_z),
        (apron, street_apron),
        (middle.difference(unary_union([entry, mid_apron, *flights])), mid_height),
        (
            diagonal.difference(unary_union([entry, middle, mid_apron, *flights])),
            diag_height,
        ),
        (
            sidewalk.difference(unary_union([apron, *flights, mid_apron])),
            sidewalk_height,
        ),
    ]
    for shape, height in meshes:
        site.landscape.top_surface(
            paving, shape.difference(walker), height, CONCRETE, cell=0.36
        )

    coats = [
        *guarded_flight(rails, walls, s, low_n, top, middle_z),
        *guarded_flight(rails, walls, s, high_n, middle_z, low),
    ]
    lamp_e, lamp_n = row["lamp_enu_m"]
    lamp = lamp_at(lamp_e, lamp_n, sidewalk_height(lamp_e, lamp_n))
    coats.append(box(lamp_e - 0.13, lamp_n - 0.13, lamp_e + 0.13, lamp_n + 0.13))
    soils, shrubs, bed_profiles = planting(
        row, route_bounds, sidewalk_height, mid_height, diag_height, field
    )
    beds = [outline for outline, _ in bed_profiles]
    control = [
        *meshes,
        (flights[0], lower),
        (flights[1], upper),
        (retained_landing, lambda e, n: low),
    ]
    control.extend(bed_profiles)

    grade_tie = row.get("east_walk_grade_tie")
    transition = Polygon()
    if grade_tie:
        handoff = LineString(grade_tie["axis_enu_m"])
        transition = handoff.buffer(grade_tie["half_width_m"], cap_style="flat")
        transition_height = profile(grade_tie["grade_east_z_m"])
        control.append((transition, transition_height))

    entry_support = entry.union(retained_landing)

    def substrate(e, n):
        pos = Point(e, n)
        # The retained door apron belongs to the building ground node. The
        # replacement terrain therefore also supports feet under this pad.
        if entry_support.covers(pos):
            return low + 0.101
        near, height = min(control, key=lambda pair: pos.distance(pair[0]))
        return height(e, n)

    cells = row["terrain_cells_enu_m"]
    seen = {
        tuple(c)
        for f in (earlier, northwalk)
        for c in site.read(f)["terrain_grid_cut"]["cells_enu_m"]
    }
    assert not seen.intersection(map(tuple, cells))
    count, lawn = stair.retained_lawn_faces(conf, cells)
    assert 0 < count < 2000
    exposed = (
        coverage.union(retained_landing)
        .union(unary_union(beds))
        .union(transition)
        .difference(walker)
    )
    museum.grade_cells(
        ground,
        field,
        foundation,
        cells,
        exposed,
        substrate,
        cell=0.24,
        blend_width=TERRAIN_BLEND_M,
    )
    for mesh in ground:
        colors = mesh.visual.vertex_colors.copy()
        rgb = colors[:, :3] / 255.0
        colors[:, :3] = np.rint(
            255
            * np.where(rgb <= 0.0031308, 12.92 * rgb, 1.055 * rgb ** (1 / 2.4) - 0.055)
        ).astype(np.uint8)
        points = [Point(e, -z) for e, _, z in mesh.vertices]
        on_lawn = np.array([lawn.covers(p) for p in points])
        colors[on_lawn] = (*row["lawn_rgb"], 255)
        mesh.vertices[on_lawn, 1] += [
            0.022 * min(1, p.distance(exposed) / TERRAIN_BLEND_M)
            for p, on in zip(points, on_lawn, strict=True)
            if on
        ]
        mesh.visual.vertex_colors = colors

    nodes = [
        xy
        for package in (earlier, northwalk)
        for entry in site.read(package)["walkable_ground"]["paths"]
        for xy in entry["points_enu_m"]
    ]
    desc_paths = paths(row, route_bounds, coats, nodes)
    stage.mkdir(parents=True, exist_ok=True)
    glb, desc = stage / "site.glb", stage / "site.json"
    counts = site.export(
        glb,
        (PAVING, paving, "landscape-surface"),
        (TERRAIN, ground, "landscape-surface"),
        (WALLS, walls, "landscape-detail"),
        (RAILS, rails, "landscape-detail"),
        (BEDS, soils, "landscape-surface"),
        (PLANTS, shrubs, "landscape-vegetation"),
        (LIGHT, lamp, "landscape-detail"),
        surface_layer=PAVING,
    )
    site.fairmount.write_json(
        desc,
        dict(
            source_presentation_sha256=conf["asset_sha256"],
            source_base_model_sha256=manifest["model"]["sha256"],
            source_heightfield_sha256=row["pins"]["heightfield"],
            source_navigation_sha256=row["pins"]["navigation"],
            prerequisite_site_sha256=row["pins"]["bean_stair"],
            url=f"{PACKAGE}/site.glb",
            sha256=site.pin(glb),
            ground_node=TERRAIN,
            terrain_grid_cut=dict(
                cells_enu_m=cells,
                source_foundation_sha256=row["pins"]["foundation"],
                cut_lawn_extension=True,
                lawn_face_count=count,
            ),
            buildings=[],
            closed_site_boxes_enu_m=[list(p.bounds) for p in coats],
            walkable_ground=dict(
                bounds_enu_m=[list(coverage.bounds)], paths=desc_paths
            ),
        ),
        compact=True,
    )
    stats = dict(
        street_risers=len(low_n),
        entry_risers=len(high_n),
        drops_m=[round(top - middle_z, 3), round(middle_z - low, 3)],
        new_paving_m2=round(
            coverage.difference(walker.union(retained_landing)).area, 3
        ),
        planting_m2=round(sum(p.area for p in beds), 3),
        shrubs=sum(len(p[1]) for p in row["bed_specs"]),
        terrain_cells=len(cells),
        lawn_source_faces=count,
        route_edges=sum(
            len(r["points_enu_m"]) + int("end_enu_m" in r) for r in desc_paths
        ),
        diagonal_m=round(LineString(row["diagonal_axis"]).length, 3),
        gate_threshold_m=gate["threshold_z_m"],
        triangles=counts,
        asset_sha256=site.pin(glb),
        descriptor_sha256=site.pin(desc),
    )
    site.fairmount.write_json(audit, stats)
    print(stats)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--stage", type=Path, required=True)
    parser.add_argument("--audit", type=Path, required=True)
    parser.add_argument("--residence-stage", type=Path)
    args = parser.parse_args()
    build(args.stage, args.audit, args.residence_stage)
