# SPDX-License-Identifier: Apache-2.0
"""Fit the Glenn Starlin courtyard walks, gateways and plantings."""

import argparse
from importlib import import_module
from pathlib import Path

import numpy as np
from shapely import get_parts, segmentize, voronoi_polygons
from shapely.geometry import LineString, MultiPoint, Point, Polygon, box
from shapely.ops import unary_union
import trimesh

site = import_module("build-pioneer-cemetery-landscape-review")
PACKAGE = "glenn-starlin-courtyard-review"
GROUND = "glenn-starlin-walks"
GREEN = "glenn-starlin-planted-ground"
FRAME = "glenn-starlin-timber-gateways"
DETAIL = "glenn-starlin-courtyard-fixtures"
PLANT = "glenn-starlin-trees-and-understory"
GEOLOGY = "glenn-starlin-geology-exhibits"
FLAGSTONES = "glenn-starlin-meteorite-flagstones"
ERRATIC = "glenn-starlin-granite-erratic"
PETRIFIED_WOOD = "glenn-starlin-petrified-wood"
SPECIMEN_SIGNS = "glenn-starlin-geology-specimen-signs"
SPEC = site.root / "data/metadata/glenn-starlin-courtyard.json"


def walkway(spec):
    strips = [
        LineString(row["axis"]).buffer(row["width_m"] / 2, quad_segs=8)
        for row in spec["walks"]
    ]
    return unary_union([*strips, *(Polygon(row) for row in spec["landings"])])


def gateway(parts, field, entry):
    e, n = entry["center"]
    hw, hd = np.asarray(entry["roof_width_depth_m"]) / 2
    clear, ridge = entry["east_eave_rise_m"], entry["ridge_rise_m"]
    base = site.ground_height(field, e, n)
    oak, underside = (118, 83, 56), (101, 72, 50)
    supports = []
    post_e = (e - hw + 0.44, e + hw - 0.44)
    for y in (n - hd + 0.40, n + hd - 0.40):
        for x in post_e:
            foot = box(x - 0.23, y - 0.23, x + 0.23, y + 0.23)
            z = site.ground_height(field, x, y)
            site.solid(parts, foot, z - 0.12, z + 0.11, (119, 112, 93))
            site.flat_box(parts, x, y, 0.32, 0.35, z + 0.085, base + clear, oak)
            inward = 0.49 if x < e else -0.49
            site.cylinder_between(
                parts,
                (x, y, base + clear - 0.63),
                (x + inward, y, base + clear - 0.19),
                0.09,
                underside,
                sides=4,
            )
            supports.append(foot)
        site.flat_box(
            parts,
            e,
            y,
            post_e[1] - post_e[0] + 0.57,
            0.28,
            base + clear - 0.26,
            base + clear,
            oak,
        )
    for x in post_e:
        site.flat_box(
            parts,
            x,
            n,
            0.23,
            2 * hd - 0.22,
            base + clear - 0.17,
            base + clear + 0.05,
            oak,
        )

    def level(x):
        return base + ridge - abs(x - e) * (ridge - clear) / hw

    for x0, x1, color in ((e - hw, e, (117, 111, 98)), (e, e + hw, (128, 120, 105))):
        panel = box(x0, n - hd, x1, n + hd)
        site.landscape.top_surface(parts, panel, lambda x, _: level(x), color, cell=1.5)
        lining = []
        site.landscape.top_surface(
            lining, panel, lambda x, _: level(x) - 0.055, underside, cell=1.5
        )
        for slab in lining:
            slab.invert()
        parts.extend(lining)
        for y in np.linspace(n - hd + 0.035, n + hd - 0.035, 13):
            site.cylinder_between(
                parts,
                (x0, y, level(x0) - 0.06),
                (x1, y, level(x1) - 0.06),
                0.064,
                underside,
                sides=4,
            )
    for y in (n - hd, n + hd):
        for x in (e - hw, e + hw):
            site.cylinder_between(
                parts,
                (e, y, level(e) - 0.08),
                (x, y, level(x) - 0.08),
                0.09,
                oak,
                sides=4,
            )
    site.cylinder_between(
        parts,
        (e, n - hd - 0.08, level(e)),
        (e, n + hd + 0.08, level(e)),
        0.085,
        (96, 89, 78),
        sides=6,
    )
    return supports


def furnishings(parts, field, spec):
    occupied = []
    for e, n, angle in spec["benches"]:
        grade = site.ground_height(field, e, n)
        stand = []
        for x in (-0.72, 0.72):
            site.flat_box(stand, x, 0, 0.096, 0.45, 0, 0.42, (78, 80, 71))
            site.flat_box(stand, x, 0.17, 0.085, 0.085, 0.40, 0.88, (78, 80, 71))
        for y in (-0.15, 0, 0.15):
            site.flat_box(stand, 0, y, 1.80, 0.137, 0.41, 0.47, (130, 100, 70))
        for level in (0.66, 0.81):
            site.flat_box(
                stand,
                0,
                0.17,
                1.80,
                0.079,
                level - 0.067,
                level + 0.067,
                (130, 100, 70),
            )
        spin = trimesh.transformations.rotation_matrix(np.deg2rad(angle), (0, 1, 0))
        for mesh in stand:
            mesh.apply_transform(spin)
            mesh.apply_translation((e, grade, -n))
            parts.append(mesh)
        footprint = trimesh.util.concatenate(stand).bounds[:, [0, 2]]
        occupied.append(
            box(footprint[0, 0], -footprint[1, 1], footprint[1, 0], -footprint[0, 1])
        )
    for e, n in spec["lamps"]:
        z = site.ground_height(field, e, n)
        site.cylinder_between(
            parts, (e, n, z - 0.04), (e, n, z + 2.68), 0.066, (75, 85, 72)
        )
        site.orb(parts, (e, n, z + 2.77), (0.16, 0.16, 0.19), (221, 219, 195), 1)
        occupied.append(box(e - 0.11, n - 0.11, e + 0.11, n + 0.11))
    for e, n, radius, height in spec["exposed_rocks"]:
        z = site.ground_height(field, e, n)
        site.orb(
            parts,
            (e, n, z + height * 0.32),
            (radius, 0.80 * radius, height * 0.68),
            (137, 127, 105),
            0,
        )
        occupied.append(
            box(
                e - radius * 0.77,
                n - radius * 0.59,
                e + radius * 0.77,
                n + radius * 0.59,
            )
        )
    return occupied


def meteorite_study(parts, field, row):
    e, n = row["center_enu_m"]
    length, depth, height = row["length_width_height_m"]
    low = row["bottom_above_grade_m"]
    base = site.ground_height(field, e, n)
    angle = np.deg2rad(row["axis_north_of_east_deg"])
    east, north = np.cos(angle), np.sin(angle)
    mesh = trimesh.creation.icosphere(subdivisions=4)
    across, up, along = mesh.vertices.T.copy()
    shell = (
        1 + 0.070 * np.sin(9 * up + 3 * along) + 0.049 * np.cos(10 * along - 5 * across)
    )
    relief = np.zeros(len(across))
    for u, v, size_u, size_v, reach in (
        (-0.58, 0.35, 0.21, 0.18, 0.27),
        (-0.25, 0.03, 0.22, 0.24, 0.34),
        (-0.39, -0.40, 0.24, 0.20, 0.25),
        (0.15, 0.52, 0.23, 0.21, 0.27),
        (0.21, 0.02, 0.18, 0.27, 0.38),
        (0.37, -0.46, 0.26, 0.18, 0.29),
        (0.60, 0.14, 0.19, 0.22, 0.32),
    ):
        relief += reach * np.exp(
            -(((along - u) / size_u) ** 2) - ((up - v) / size_v) ** 2
        )
    relief *= np.clip(-across * 5, 0, 1)
    lr = along * shell * length / 2
    fb = across * shell * depth / 2 + relief
    z = up * (1 + 0.09 * along) * shell + 0.13 * along
    z = low + height * (z - z.min()) / np.ptp(z)
    mesh.vertices = np.column_stack(
        (e + east * lr + north * fb, base + z, -n - north * lr + east * fb)
    )
    mesh.invert()
    mottling = np.sin(17 * along + 6 * up) * np.cos(12 * up - 9 * across)
    tint = np.clip(0.35 + 0.18 * mottling - 0.78 * relief, 0, 1)
    colors = np.array([65, 73, 78]) + tint[:, None] * np.array([52, 32, 24])
    mesh.visual.vertex_colors = (
        np.c_[colors, np.full(len(colors), 255)].round().astype(np.uint8)
    )
    parts.append(mesh)
    for offset in (-row["support_spacing_m"] / 2, row["support_spacing_m"] / 2):
        x, y = e + east * offset, n + north * offset
        site.cylinder_between(
            parts, (x, y, base - 0.07), (x, y, base + low + 0.20), 0.036, (58, 59, 57)
        )
    vertices = mesh.vertices
    return box(
        vertices[:, 0].min(),
        -vertices[:, 2].max(),
        vertices[:, 0].max(),
        -vertices[:, 2].min(),
    )


def geology_panel(parts, field, row):
    e, n = row["center_enu_m"]
    width, depth = row["width_m"], row["depth_m"]
    foot = site.ground_height(field, e, n)
    rise = row["low_edge_height_m"]
    tilt = np.deg2rad(26)
    base = foot + rise + np.sin(tilt) * depth / 2
    panel = trimesh.creation.box(extents=[depth, 0.033, width])
    panel.apply_transform(trimesh.transformations.rotation_matrix(tilt, [0, 0, 1]))
    panel.apply_translation([e, base, -n])
    panel.visual.vertex_colors = [72, 88, 101, 255]
    parts.append(panel)
    for offset in (-width * 0.33, width * 0.33):
        site.flat_box(
            parts, e, n + offset, 0.048, 0.051, foot - 0.05, base, (61, 68, 67)
        )

    def front(u, v):
        return e + v * np.cos(tilt) - 0.008, n - u, base + v * np.sin(tilt) + 0.017

    for title, y, glyph, height in (
        ("TOMANOWOS", 0.106, 0.037, 0.039),
        ("WILLAMETTE METEORITE", 0.038, 0.021, 0.027),
    ):
        site.text_strokes(
            parts, title, lambda u, v: front(u, v + y), glyph, height, (222, 194, 145)
        )
    for j, length in enumerate((0.49, 0.52, 0.42, 0.46)):
        y = -0.035 - 0.027 * j
        site.beam(
            parts, front(-length / 2, y), front(length / 2, y), 0.003, (163, 176, 181)
        )
    return box(e - depth / 2, n - width / 2, e + depth / 2, n + width / 2)


def geology_exhibits(parts, stones, field, spec, beds, paved):
    replica = meteorite_study(parts, field, spec["replica"])
    panel = geology_panel(parts, field, spec["tomanowos_panel"])
    row = spec["basalt"]
    e, n = row["center_enu_m"]
    width, depth, height = row["width_depth_height_m"]
    z = site.ground_height(field, e, n)
    angles = np.deg2rad([13, 68, 133, 184, 255, 312])
    outline = [(e + width / 2 * np.cos(a), n + depth / 2 * np.sin(a)) for a in angles]
    column = Polygon(outline)
    vertices = [(x, z - 0.06, -y) for x, y in outline]
    vertices.extend(
        (x + 0.016, z + height + 0.17 * (x - e), -y + 0.010) for x, y in outline
    )
    basalt = trimesh.convex.convex_hull(vertices)
    basalt.visual.vertex_colors = [88, 89, 84, 255]
    parts.append(basalt)
    basalt_box = box(*column.buffer(0.021).bounds)
    occupied = [replica, panel, basalt_box]
    assert all(
        beds.buffer(0.015).covers(shape) and paved.distance(shape) > 0.26
        for shape in occupied
    )
    assert all(a.disjoint(b) for i, a in enumerate(occupied) for b in occupied[:i])

    pad = Polygon(spec["flagstone_setting_enu_m"])
    assert pad.is_valid and pad.intersection(paved).area < 0.10
    assert pad.distance(paved) < 0.14
    min_e, min_n, _, _ = pad.bounds
    seeds = MultiPoint(
        [
            (min_e + 0.12 + 0.30 * i + 0.07 * (j % 2), min_n + 0.19 + 0.39 * j)
            for i in range(4)
            for j in range(6)
        ]
    )
    site.drape(stones, field, pad, (111, 107, 93), 0.077, 0.31)
    cells = sorted(
        get_parts(voronoi_polygons(seeds, extend_to=pad.envelope)),
        key=lambda p: p.bounds,
    )
    for i, cell in enumerate(cells):
        slab = cell.intersection(pad).buffer(-0.01)
        if slab.area > 0.004:
            tint = 145 + (i * 17) % 30
            site.drape(stones, field, slab, (tint, tint - 1, tint - 7), 0.091, 0.24)
    return occupied, pad.area


def stone_specimen(parts, field, row, petrified_wood):
    """Form two field specimens from irregular sections and original vertex colors."""
    e, n = row["center_enu_m"]
    width, depth, height = row["width_depth_height_m"]
    grade = site.ground_height(field, e, n) + 0.059
    bearing = np.deg2rad(row["bearing_north_of_east_deg"])
    rng = np.random.default_rng(43 if petrified_wood else 38)
    sides = 19
    angles = np.arange(sides) * (2 * np.pi / sides)
    rim = rng.uniform(0.89, 1.08, sides)
    tint = rng.uniform(-12, 12, sides)
    # The top of the fossil is an oblique fractured section with nested strata.
    if petrified_wood:
        sections = (
            (-0.06, 0.79),
            (0.12, 0.93),
            (0.42, 1),
            (0.72, 0.91),
            (0.79, 0.72),
            (0.82, 0.52),
            (0.86, 0.31),
            (0.90, 0.09),
        )
    else:
        sections = (
            (-0.06, 0.57),
            (0.16, 0.90),
            (0.43, 1),
            (0.72, 0.87),
            (0.91, 0.63),
            (0.98, 0.32),
            (0.99, 0.12),
        )
    vertices, colors, faces = [], [], []
    for i, (level, scale) in enumerate(sections):
        for j, angle in enumerate(angles):
            a = angle + (0.023 * np.sin(i + j * 2.51))
            u = np.cos(a) * scale * rim[j]
            v = np.sin(a) * scale * rim[j]
            shift = (
                0.30 * u + 0.06 * np.sin(a * 3) * scale
                if petrified_wood and i >= 3
                else 0
            )
            ripple = rng.uniform(-0.052, 0.063) * scale
            dx = u * width / 2
            dy = v * depth / 2
            x = e + dx * np.cos(bearing) - dy * np.sin(bearing)
            y = n + dx * np.sin(bearing) + dy * np.cos(bearing)
            vertices.append((x, grade + height * (level + shift + ripple), -y))
            if petrified_wood:
                base = (113, 102, 93) if i < 4 else (156, 148, 137)
                trace = (i % 2) * 10 + 7 * np.cos(5 * a + 0.9 * i)
            else:
                moss = i >= 3 and np.cos(2 * a + 0.4 * i) > 0.12
                base = (113, 121, 96) if moss else (138, 139, 129)
                trace = -15 if i < 2 else 0
            color = np.clip(
                np.array(base) + tint[j] + trace + rng.uniform(-9, 9), 0, 255
            )
            colors.append((*np.round(color).astype(np.uint8), 255))
    for i in range(len(sections) - 1):
        for j in range(sides):
            a, b = i * sides + j, i * sides + (j + 1) % sides
            faces.extend(((a, b, b + sides), (a, b + sides, a + sides)))
    last = (len(sections) - 1) * sides
    faces += [(0, j + 1, j) for j in range(1, sides - 1)]
    faces += [(last, last + j, last + j + 1) for j in range(1, sides - 1)]
    mesh = trimesh.Trimesh(vertices=vertices, faces=faces, process=False)
    mesh.fix_normals()
    mesh.visual.vertex_colors = colors
    parts.append(mesh)
    b = mesh.bounds
    return box(b[0, 0], -b[1, 2], b[1, 0], -b[0, 2])


def specimen_sign(parts, field, row):
    e, n = row["center_enu_m"]
    width, height = row["width_m"], row["height_m"]
    ground = site.ground_height(field, e, n) + 0.059
    angle = np.deg2rad(72)
    z = ground + row["low_edge_height_m"] + np.sin(angle) * height / 2
    board = trimesh.creation.box(extents=(height, 0.016, width))
    board.apply_transform(trimesh.transformations.rotation_matrix(angle, (0, 0, 1)))
    board.apply_translation((e, z, -n))
    board.visual.vertex_colors = (51, 63, 68, 255)
    parts.append(board)
    site.flat_box(
        parts, e + 0.037, n, 0.046, 0.058, ground - 0.047, z + 0.025, (65, 65, 61)
    )

    def face(u, v):
        return e + v * np.cos(angle) - 0.010, n - u, z + v * np.sin(angle) + 0.003

    site.text_strokes(
        parts,
        row["title"],
        lambda u, v: face(u, v + 0.058),
        0.019,
        0.023,
        (226, 222, 202),
    )
    for i, length in enumerate((0.285, 0.273, 0.29, 0.25, 0.163)):
        y = 0.019 - i * 0.020
        site.beam(
            parts, face(-length / 2, y), face(length / 2, y), 0.0017, (163, 168, 164)
        )
    return box(e - 0.057, n - width / 2, e + 0.072, n + width / 2)


def planting(parts, field, spec, paving):
    occupied = []
    for i, (e, n, h, r, form) in enumerate(spec["trees"]):
        site.canopy(
            parts,
            field,
            dict(position_enu_m=[e, n], height_m=h, crown_radius_m=r, form=form),
            i + 20,
        )
        radius = r * (0.071 if form == "rounded" else 0.091)
        occupied.append(box(e - radius, n - radius, e + radius, n + radius))
    for i, (e, n, r, h) in enumerate(spec["shrubs"]):
        assert paving.distance(Point(e, n)) > r * 0.50
        for side in (-1, 0, 1):
            x, y = e + r * 0.37 * side, n + (abs(side) - 0.5) * r * 0.2
            z = site.ground_height(field, x, y)
            site.orb(
                parts,
                (x, y, z + h * 0.38),
                (r * 0.55, r * 0.58, h * 0.57),
                [(77, 100, 62), (101, 113, 67), (87, 108, 70)][(i + side) % 3],
                1,
            )
    return occupied


def paths(spec, field, paving, occupied):
    branches = []
    for walk in spec["walks"]:
        line = LineString(walk["axis"])
        assert paving.covers(line.buffer(0.57, cap_style="flat"))
        assert min(line.distance(poly) for poly in occupied) > 0.52
        points = [list(p) for p in segmentize(line, 4.1).coords]
        grades = [site.ground_height(field, *p) for p in points]
        assert (
            max(abs(b - a) for a, b in zip(grades[:-1], grades[1:], strict=True)) < 0.27
        )
        attach = walk.get("connect_end", False)
        branch = dict(
            anchor_enu_m=points[0], points_enu_m=points[1:-1] if attach else points[1:]
        )
        if attach:
            branch["end_enu_m"] = points[-1]
        branches.append(branch)
    return branches


def build(stage, audit):
    spec = site.read(SPEC)
    config = site.read(site.scene / "presentation.json")
    manifest = site.read(site.scene / "manifest.json")
    field_file = site.scene / manifest["heightfield_url"]
    graph_file = site.scene / "navigation.json"
    pins = spec["pins"]
    assert pins == dict(
        presentation=config["asset_sha256"],
        model=manifest["model"]["sha256"],
        heightfield=site.pin(field_file),
        navigation=site.pin(graph_file),
    )
    field, graph = site.read(field_file), site.read(graph_file)

    paved = walkway(spec)
    beds = unary_union([Polygon(row) for row in spec["planting_beds"]]).difference(
        paved
    )
    lawn = Polygon(spec["lawn"]).difference(paved.union(beds))
    walks, ground, frame, details, trees = [], [], [], [], []
    site.drape(walks, field, paved, (178, 167, 144), 0.071, 0.46)
    site.drape(ground, field, lawn, (118, 145, 83), 0.057, 0.62)
    site.drape(ground, field, beds, (111, 102, 73), 0.059, 0.51)
    exhibits, flagstones = [], []
    geology_boxes, flagstone_area = geology_exhibits(
        exhibits, flagstones, field, spec["geology_exhibits"], beds, paved
    )
    supports = [
        poly for door in spec["gateways"] for poly in gateway(frame, field, door)
    ]
    fixtures = furnishings(details, field, spec)
    assert all(
        not geology.intersects(fixture)
        for geology in geology_boxes
        for fixture in fixtures
    )
    erratic, wood, signs = [], [], []
    specimens = spec["geology_exhibits"]["specimens"]
    specimen_boxes = []
    for name, parts, is_wood in (
        ("granite_erratic", erratic, False),
        ("petrified_wood", wood, True),
    ):
        row = specimens[name]
        specimen_boxes.append(stone_specimen(parts, field, row, is_wood))
        specimen_boxes.append(specimen_sign(signs, field, row["panel"]))
    occupied = supports + fixtures + planting(trees, field, spec, paved) + geology_boxes
    for shape in specimen_boxes:
        assert beds.covers(shape) and paved.distance(shape) > 0.26
        assert all(shape.disjoint(existing) for existing in occupied)
        occupied.append(shape)
    branches = paths(spec, field, paved, occupied)
    old_edges = {
        frozenset((a, b)) for a, b, _, kind in graph["edges"] if kind == "path"
    }
    retired = []
    for a, b in zip(spec["old_spine"][:-1], spec["old_spine"][1:], strict=True):
        if frozenset([a, b]) in old_edges:
            retired.append([graph["nodes_enu_m"][i] for i in (a, b)])
    assert len(retired) == len(spec["old_spine"]) - 2
    assert branches[0]["anchor_enu_m"] == graph["nodes_enu_m"][spec["old_spine"][0]]
    assert branches[0]["end_enu_m"] == graph["nodes_enu_m"][spec["old_spine"][-1]]
    stage.mkdir(parents=True, exist_ok=True)
    model, descriptor = stage / "site.glb", stage / "site.json"
    faces = site.export(
        model,
        (GROUND, walks, "landscape-surface"),
        (GREEN, ground, "landscape-surface"),
        (FRAME, frame, "landscape-detail"),
        (DETAIL, details, "landscape-detail"),
        (PLANT, trees, "landscape-vegetation"),
        (GEOLOGY, exhibits, "landscape-detail"),
        (FLAGSTONES, flagstones, "landscape-surface"),
        (ERRATIC, erratic, "landscape-detail"),
        (PETRIFIED_WOOD, wood, "landscape-detail"),
        (SPECIMEN_SIGNS, signs, "landscape-detail"),
        surface_layer=GROUND,
    )
    site.fairmount.write_json(
        descriptor,
        dict(
            source_presentation_sha256=pins["presentation"],
            source_base_model_sha256=pins["model"],
            source_heightfield_sha256=pins["heightfield"],
            source_navigation_sha256=pins["navigation"],
            url=f"{PACKAGE}/site.glb",
            sha256=site.pin(model),
            ground_node=GROUND,
            buildings=[],
            closed_site_boxes_enu_m=[list(poly.bounds) for poly in occupied],
            walkable_ground=dict(
                bounds_enu_m=[list(paved.bounds)],
                paths=branches,
                retired_path_edges_enu_m=retired,
            ),
        ),
        compact=True,
    )
    stats = dict(
        paving_area_m2=round(paved.area, 3),
        planting_area_m2=round(beds.area, 3),
        lawn_area_m2=round(lawn.area, 3),
        route_lengths_m=[
            round(LineString(row["axis"]).length, 3) for row in spec["walks"]
        ],
        route_edges=[
            len(row["points_enu_m"]) + int("end_enu_m" in row) for row in branches
        ],
        retired_path_edges=len(retired),
        gate_posts=len(supports),
        collision_boxes=len(occupied),
        geology_collision_boxes=len(geology_boxes) + len(specimen_boxes),
        specimen_walk_clearance_m=round(
            min(paved.distance(b) for b in specimen_boxes), 3
        ),
        flagstone_area_m2=round(flagstone_area, 3),
        faces=faces,
        asset_sha256=site.pin(model),
        descriptor_sha256=site.pin(descriptor),
    )
    site.fairmount.write_json(audit, stats)
    print(stats)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--stage", required=True, type=Path)
    parser.add_argument("--audit", required=True, type=Path)
    args = parser.parse_args()
    build(args.stage, args.audit)
