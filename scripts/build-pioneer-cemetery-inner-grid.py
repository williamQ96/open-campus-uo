# SPDX-License-Identifier: Apache-2.0
"""Build screened interior plot edges, markers and exposed grass traces."""

import argparse
from hashlib import sha256
from importlib import import_module
from math import cos, hypot, radians, sin
from pathlib import Path

import numpy as np
import trimesh
from shapely import constrained_delaunay_triangles, distance, points
from shapely.affinity import scale as scale_plan
from shapely.geometry import LineString, Point, Polygon, box
from shapely.geometry.polygon import orient
from shapely.ops import unary_union

cemetery = import_module("build-pioneer-cemetery-landscape-review")
PACKAGE = "pioneer-cemetery-inner-grid-review"
GROUND = "pioneer-inner-grid-grass"
DETAIL = "pioneer-inner-grid-stone"
PLANTS = "pioneer-inner-grid-shrubs"
NORTHEAST_COVER = "pioneer-northeast-ground-cover"
WALTON_GRASS = "pioneer-walton-east-grass"
WALTON_WEST_GRASS = "pioneer-walton-west-grass"
WALTON_WEST_MARKERS = "pioneer-walton-west-markers"
WALTON_WEST_CURB = "pioneer-walton-west-curb"
WALTON_MEMORIAL = "pioneer-walton-family-memorial"
WALTON_INSCRIPTION = "pioneer-walton-family-inscription"
SHELTON_STONE = "pioneer-shelton-mcmurphey-stone"
SHELTON_INSCRIPTION = "pioneer-shelton-mcmurphey-inscription"
DAVIES_DETAIL = "pioneer-davies-plot-stone"
DAVIES_INSCRIPTION = "pioneer-davies-inscription"
STRAUB_DETAIL = "pioneer-straub-family-plot"
STRAUB_INSCRIPTION = "pioneer-straub-family-inscription"
HUMPHREY_MONUMENT = "pioneer-humphrey-urn-monument"
SEVERSON_MARKERS = "pioneer-severson-zinc-lambs"
SEVERSON_CURB = "pioneer-severson-lot-curb"
WISCARSON_MARKER = "pioneer-wiscarson-double-column"
NORTH_INSCRIPTIONS = "pioneer-severson-wiscarson-inscriptions"
GRIFFIN_SHAFT = "pioneer-griffin-plot-shaft"
GRIFFIN_CURBS = "pioneer-griffin-plot-curbs"
GRIFFIN_RAILS = "pioneer-griffin-ironwork"
HOUSTON_CURB = "pioneer-houston-east-curb"
BONNETT_MONUMENT = "pioneer-bonnett-zinc-monument"
BONNETT_INSCRIPTIONS = "pioneer-bonnett-zinc-inscriptions"
KINCAID_MARKERS = "pioneer-kincaid-family-markers"
KINCAID_ROSE = "pioneer-kincaid-plot-rose"
DORRIS_MARKER = "pioneer-dorris-family-tablet"
TOUR_INSCRIPTIONS = "pioneer-kincaid-dorris-inscriptions"
EARLY_ZINC = "pioneer-kitchen-kompp-jennings-zinc"
EARLY_ZINC_TEXT = "pioneer-kitchen-kompp-jennings-tablets"
JENNINGS_PILLOWS = "pioneer-jennings-pillow-markers"
JENNINGS_PILLOW_TEXT = "pioneer-jennings-pillow-inscriptions"
GAR_STONES = "pioneer-gar-plot-stones"
GAR_TABLET = "pioneer-gar-rededication-tablet"
GAR_JOINTS = "pioneer-gar-paving-joints"
VETERANS_E171_STONES = "pioneer-e171-veterans-stones"
VETERANS_E171_TABLETS = "pioneer-e171-veterans-tablets"
G370_MONUMENTS = "pioneer-g370-monuments"
G370_INSCRIPTIONS = "pioneer-g370-inscriptions"
G370_PLAQUE = "pioneer-g370-bronze-plaque"
G370_EDGING = "pioneer-g370-edging"
G370_GUIDE = "pioneer-g370-guide-sign"
G370_ROSE = "pioneer-g370-rose"
G370_MULCH = "pioneer-g370-rose-mulch"


def footprint(row):
    points = row["points_enu_m"]
    line = LineString([*points, points[0]] if row.get("closed") else points)
    return line.buffer(0.105, cap_style="flat", join_style="mitre")


def strip(row):
    return LineString(row["centerline_enu_m"]).buffer(
        row["width_m"] / 2, cap_style="flat"
    )


def tree_bases(base, metadata, source_sha):
    records = metadata / "context-trees-l2.json"
    assert (
        sha256(records.read_text(encoding="utf-8").encode()).hexdigest() == source_sha
    )
    dropped = {item["index"] for item in base["procedural_context_trees_to_remove"]}
    context = cemetery.read(records)["trees"]
    footprints = [
        Point(e, -south).buffer(min(0.29, 0.024 * row["standing_height_m"]))
        for row in context
        if row["index"] not in dropped
        for e, _, south in [row["origin_gltf_m"]]
    ]
    footprints.extend(
        Point(row["position_enu_m"]).buffer(0.071 * row["crown_radius_m"])
        for row in base["canopy_estimates"]
    )
    return unary_union(footprints)


def low_shrub(parts, field, row):
    e, n = row["position_enu_m"]
    sx, sn = row["spread_m"]
    height = row["height_m"]
    for i, (de, dn, scale) in enumerate(
        ((-0.25, -0.25, 0.73), (0.31, -0.16, 0.84), (0, 0, 1), (-0.18, 0.27, 0.81))
    ):
        x, y = e + de * sx, n + dn * sn
        z = cemetery.ground_height(field, x, y)
        color = ((96, 119, 73), (117, 133, 83), (102, 125, 77))[i % 3]
        cemetery.orb(
            parts,
            (x, y, z + height * scale * 0.57),
            (sx * 0.28, sn * 0.28, height * scale * 0.43),
            color,
        )


def ground_cover(mesh, record, plan, lift):
    """Lay out the cemetery cover on the existing L2 grade without changing it."""
    assert plan.is_valid and not plan.is_empty
    triangles = mesh.triangles
    west, south, east, north = plan.bounds
    within = (
        (triangles[:, :, 0].max(axis=1) >= west)
        & (triangles[:, :, 0].min(axis=1) <= east)
        & (triangles[:, :, 2].max(axis=1) >= -north)
        & (triangles[:, :, 2].min(axis=1) <= -south)
    )
    cover = []
    area = 0.0
    grass = np.array(record["grass_rgb"])
    sparse = np.array(record["sparse_grass_rgb"])
    edge = record.get("edge_grass_rgb")
    boundary = plan.boundary if edge is not None else None
    for face in triangles[within]:
        piece = plan.intersection(Polygon(face[:, [0, 2]] * [1, -1]))
        if piece.area < 1e-5:
            continue
        e0, h0, z0 = face[0]
        nx, ny, nz = np.cross(face[1] - face[0], face[2] - face[0])

        def height(e, n):
            return h0 - (nx * (e - e0) + nz * (-n - z0)) / ny + lift

        count = len(cover)
        cemetery.landscape.top_surface(cover, piece, height, grass, cell=2.5)
        if len(cover) == count:
            continue
        area += piece.area
        surface = cover[-1]
        e, n = surface.vertices[:, 0], -surface.vertices[:, 2]
        mix = np.zeros(len(e))
        for (x, y), (rx, ry) in record["sparse_grass_enu_m"]:
            radius = np.hypot((e - x) / rx, (n - y) / ry)
            mix = np.maximum(mix, np.maximum(1 - radius, 0))
        variation = 2.5 * np.sin(e * 0.21 + n * 0.16) + 1.5 * np.sin(
            e * 0.47 - n * 0.35
        )
        colors = grass + mix[:, None] * (sparse - grass) + variation[:, None]
        if boundary is not None:
            fade = np.minimum(distance(points(e, n), boundary) / 0.85, 1)
            colors = edge + (colors - edge) * fade[:, None]
        surface.visual.vertex_colors[:, :3] = np.rint(colors).astype(np.uint8)
    return cover, area


def walton_memorial(record, ground):
    """Build the restored obelisk and its visible inscription on the plot cover."""
    e, n = record["center_enu_m"]
    surface = trimesh.util.concatenate(ground)
    hit, _, _ = surface.ray.intersects_location([(e, 100, -n)], [(0, -1, 0)])
    assert len(hit) == 1
    grade = float(hit[0, 1])
    profile = np.array(record["profile_height_width_m"])
    vertices = []
    for height, width in profile:
        radius = width / 2
        vertices.extend(
            (e + x * radius, grade + height, -n - y * radius)
            for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))
        )

    faces = [(0, 2, 1), (0, 3, 2)]
    stone = record["granite_rgb"]
    colors = [stone, stone]
    for ring in range(len(profile) - 1):
        bottom = ring * 4
        top = bottom + 4
        for side in range(4):
            end = (side + 1) % 4
            faces.extend(
                (
                    (bottom + side, bottom + end, top + end),
                    (bottom + side, top + end, top + side),
                )
            )
            tone = tuple(value + (0, 3, -2, -4)[side] for value in stone)
            colors.extend((tone, tone))
    faces.extend(((top, top + 1, top + 2), (top, top + 2, top + 3)))
    colors.extend((stone, stone))
    # Keep the cut faces flat and retain the normals at the bevels.
    body = trimesh.Trimesh(
        vertices=np.asarray(vertices)[faces].reshape(-1, 3),
        faces=np.arange(len(faces) * 3).reshape(-1, 3),
        vertex_colors=np.repeat(
            np.column_stack((colors, np.full(len(faces), 255))), 3, axis=0
        ),
        process=False,
    )
    letters = []
    for row in record["visible_inscription"]:
        baseline, width, height = row["baseline_m"], *row["glyph_m"]

        def on_front(x, y):
            z = baseline + y
            side = np.interp(z, profile[:, 0], profile[:, 1]) / 2
            return e + x, n - side - 0.002, grade + z

        cemetery.text_strokes(
            letters, row["text"], on_front, width, height, (87, 89, 82)
        )
        if row.get("border"):
            half_width = width * len(row["text"]) * 0.64
            frame = [
                on_front(x, y)
                for x, y in (
                    (-half_width, -0.021),
                    (half_width, -0.021),
                    (half_width, height + 0.021),
                    (-half_width, height + 0.021),
                )
            ]
            for start, end in zip(frame, frame[1:] + frame[:1], strict=True):
                cemetery.beam(letters, start, end, 0.00165, (117, 118, 111))
    pad = float(profile[:, 1].max() / 2) + 0.025
    return [body], letters, box(e - pad, n - pad, e + pad, n + pad), grade


def stone_rings(rings, tones, *, cap=True):
    """Join convex, equally sampled cross sections and retain the cut faces."""
    rings = np.array(rings)
    sides = rings.shape[1]
    end = (len(rings) - 1) * sides
    faces = [(0, i + 1, i) for i in range(1, sides - 1)]
    colors = [tones[0]] * len(faces)
    for ring, tone in enumerate(tones):
        for side in range(sides):
            a = ring * sides + side
            b = ring * sides + (side + 1) % sides
            faces.extend(((a, b, b + sides), (a, b + sides, a + sides)))
            shade = (0, -7, 4, -3, 2, -5, 1, -2)[side]
            colors.extend([tuple(value + shade for value in tone)] * 2)
    if cap:
        faces.extend((end, end + i, end + i + 1) for i in range(1, sides - 1))
        colors.extend([tones[-1]] * (sides - 2))
    mesh = trimesh.Trimesh(vertices=rings.reshape(-1, 3), faces=faces, process=False)
    mesh.fix_normals()
    return trimesh.Trimesh(
        vertices=mesh.vertices[mesh.faces].reshape(-1, 3),
        faces=np.arange(len(faces) * 3).reshape(-1, 3),
        vertex_colors=np.repeat(
            np.column_stack((colors, np.full(len(colors), 255))), 3, axis=0
        ),
        process=False,
    )


def shelton_plot(record, field):
    """Build the east-facing markers and the two sampled lengths of basalt curb."""
    parts, letters, curb_bounds, marker_bounds = [], [], [], []
    e, n = record["main_center_enu_m"]
    grade = cemetery.ground_height(field, e, n) + 0.018
    plan = ((-1, -1), (1, -1), (1, 1), (-1, 1))
    profile = record["main_profile_h_depth_width_m"]
    parts.append(
        stone_rings(
            [
                [
                    (e + dx * depth / 2, grade + h, -n - dy * width / 2)
                    for dx, dy in plan
                ]
                for h, depth, width in profile
            ],
            [tuple(tone) for tone in record["monument_ring_rgb"]],
        )
    )
    marker_bounds.append(box(e - 0.72, n - 0.85, e + 0.72, n + 0.85))
    # The east face has a name band and the two pilasters shown in photo 10.
    cemetery.flat_box(
        parts, e + 0.605, n, 0.024, 0.99, grade + 0.38, grade + 0.57, (101, 99, 91)
    )
    for offset in (-0.47, 0.47):
        for low, high, width in (
            (0.69, 0.78, 0.15),
            (0.78, 1.51, 0.09),
            (1.51, 1.60, 0.15),
        ):
            cemetery.flat_box(
                parts,
                e + 0.437,
                n + offset,
                0.09,
                width,
                grade + low,
                grade + high,
                (157, 151, 138),
            )
    cemetery.text_strokes(
        letters,
        "MCMURPHEY",
        lambda u, v: (e + 0.618, n + u, grade + 0.428 + v),
        0.081,
        0.087,
        (195, 191, 177),
    )

    for slab in record["slant_markers"]:
        x, y = slab["center_enu_m"]
        base = cemetery.ground_height(field, x, y) + 0.018
        width = slab["width_m"]
        west, east = x - 0.26, x + 0.26
        rear, front = slab["top_height_m"], 0.13
        ring = (
            (west, base - 0.07),
            (east, base - 0.07),
            (east, base + front - 0.025),
            (east - 0.012, base + front - 0.008),
            (east - 0.027, base + front + 0.006),
            (west, base + rear),
        )
        parts.append(
            stone_rings(
                [
                    [(a, b, -y + width / 2) for a, b in ring],
                    [(a, b, -y - width / 2) for a, b in ring],
                ],
                [(160, 154, 139)],
            )
        )
        marker_bounds.append(box(west, y - width / 2, east, y + width / 2))

        run = east - 0.027 - west
        for index, line in enumerate(slab["inscription"]):
            baseline = 0.363 - index * 0.106
            glyph_width, glyph_height = (0.024, 0.042) if index == 0 else (0.022, 0.035)

            def on_slope(u, v):
                f = (baseline + v) / run
                z = base + front + 0.006 + f * (rear - front - 0.006)
                return east - 0.027 - f * run, y + u, z + 0.002

            cemetery.text_strokes(
                letters, line, on_slope, glyph_width, glyph_height, (74, 72, 67)
            )

    # Polygonal sections lie on their sides. Gaps and section sizes are estimated.
    for run in record["curb_runs"]:
        start, end = np.array(run["axis_enu_m"])
        axis = (end - start) / np.linalg.norm(end - start)
        cross = np.array([-axis[1], axis[0]])
        for i, (offset, length, width, height) in enumerate(run["sections_m"]):
            a, b = start + axis * offset, start + axis * (offset + length)
            grade_start, grade_end = (
                cemetery.ground_height(field, *p) + 0.018 for p in (a, b)
            )
            style = (
                (-0.42, -0.10),
                (0.40, -0.10),
                (0.53, 0.28),
                (0.35, 0.82),
                (0.07, 1.0),
                (-0.29, 0.92),
                (-0.51, 0.52),
            )
            rings = []
            for p, h, scale in ((a, grade_start, 0.87), (b, grade_end, 1.0)):
                rings.append(
                    [
                        (x, h + dz * height, -y)
                        for lateral, dz in style
                        for x, y in [p + cross * width * lateral * scale]
                    ]
                )
            tone = (100 + 5 * (i % 3), 96 + 5 * (i % 3), 85 + 5 * (i % 3))
            parts.append(stone_rings(rings, [tone]))
            curb_bounds.append(
                LineString([a, b]).buffer(width * 0.53, cap_style="flat")
            )
    return parts, letters, curb_bounds, marker_bounds


def davies_plot(record, field):
    """Reproduce the west entrance and the three markers visible in photo 11."""
    stone, letters, footing = [], [], []
    e, n = record["main_center_enu_m"]
    grade = cemetery.ground_height(field, e, n) + 0.018
    pale, dark, concrete = (165, 158, 143), (118, 114, 103), (149, 143, 128)
    rect = ((-1, -1), (1, -1), (1, 1), (-1, 1))
    cemetery.flat_box(stone, e, n, 0.62, 0.84, grade - 0.07, grade + 0.15, concrete)
    footing.append(box(e - 0.31, n - 0.42, e + 0.31, n + 0.42))
    block = stone_rings(
        [
            [(e + a * d, grade + h, -n + b * w) for a, b in rect]
            for h, d, w in ((0.15, 0.245, 0.34), (0.33, 0.153, 0.253))
        ],
        [pale],
    )
    stone.append(block)
    _, _, _, _, _, carve = cemetery.fairmount.chapter.setup_face(
        stone, (e, n + 0.5), (e, n - 0.5)
    )
    carve(
        Polygon(
            [
                (0.247, grade + 0.30),
                (0.753, grade + 0.30),
                (0.753, grade + 1.24),
                (0.705, grade + 1.39),
                (0.64, grade + 1.42),
                (0.36, grade + 1.42),
                (0.291, grade + 1.39),
                (0.247, grade + 1.24),
            ]
        ),
        -0.11,
        0.154,
        pale,
    )
    carve(
        Polygon(
            [
                (0.288, grade + 0.54),
                (0.712, grade + 0.54),
                (0.712, grade + 1.17),
                (0.66, grade + 1.27),
                (0.50, grade + 1.36),
                (0.34, grade + 1.27),
                (0.288, grade + 1.17),
            ]
        ),
        0.153,
        0.158,
        dark,
    )
    cemetery.text_strokes(
        letters,
        "DAVIES",
        lambda u, v: (
            e
            - np.interp(grade + 0.184 + v, [grade + 0.15, grade + 0.33], [0.245, 0.153])
            - 0.002,
            n - u,
            grade + 0.184 + v,
        ),
        0.068,
        0.088,
        (82, 78, 66),
    )

    for marker in record["side_markers"]:
        x, y = marker["center_enu_m"]
        h, w = marker["height_m"], marker["width_m"]
        z = cemetery.ground_height(field, x, y) + 0.018
        _, _, _, _, _, carve = cemetery.fairmount.chapter.setup_face(
            stone, (x, y + w / 2), (x, y - w / 2)
        )
        carve(
            Polygon(
                [
                    (u * w, z + v * h)
                    for u, v in (
                        (0, -0.12),
                        (1, -0.12),
                        (1, 0.66),
                        (0.72, 0.86),
                        (0.50, 1.0),
                        (0.30, 0.86),
                        (0, 0.66),
                    )
                ]
            ),
            -0.067,
            0.067,
            pale,
        )
        footing.append(box(x - 0.067, y - w / 2, x + 0.067, y + w / 2))
        for i, line in enumerate(marker["inscription"]):
            baseline = z + h * (0.55 - i * 0.17)
            cemetery.text_strokes(
                letters,
                line,
                lambda u, v: (x - 0.069, y - u, baseline + v),
                0.027,
                0.039,
                (82, 78, 66),
            )

    for row in record["curb_runs"]:
        line = LineString(row["ends_enu_m"])
        shape = line.buffer(0.115, cap_style="flat")
        mesh = cemetery.landscape.cap(shape, -0.07, row["height_m"], concrete)
        mesh.vertices[:, 1] += [
            cemetery.ground_height(field, x, -z) + 0.018 for x, _, z in mesh.vertices
        ]
        stone.append(mesh)
        footing.append(shape)

    west, south, east, north = record["step_bounds_enu_m"]
    height = record["step_height_m"]
    step = box(west, south, east, north)
    z = cemetery.ground_height(field, (west + east) / 2, (south + north) / 2) + 0.018
    cemetery.solid(stone, step, z - 0.10, z + height, dark)
    footing.append(step)
    for x, y in record["post_centers_enu_m"]:
        z = cemetery.ground_height(field, x, y) + 0.018
        stone.append(
            stone_rings(
                [
                    [(x + a * d, z + h, -y + b * w) for a, b in rect]
                    for h, d, w in (
                        (-0.08, 0.153, 0.161),
                        (0.28, 0.153, 0.161),
                        (0.334, 0.128, 0.138),
                    )
                ],
                [concrete, pale],
            )
        )
        footing.append(box(x - 0.153, y - 0.161, x + 0.153, y + 0.161))
    return stone, letters, unary_union(footing), footing[0]


def straub_plot(record, field):
    """Fit the terraces, tilted slabs and photographed inscriptions."""
    parts, letters, footings = [], [], []
    concrete = (132, 122, 101)
    bronze = (104, 84, 57)
    plaque = record["john_plaque"]
    for index, slab in enumerate(record["slabs"]):
        e, n = slab["center_enu_m"]
        w, d = np.asarray(slab["size_enu_m"]) / 2
        top = cemetery.ground_height(field, e, n) + slab["height_m"]
        outline = box(e - w, n - d, e + w, n + d)
        pedestal = box(e - w * 0.79, n - d * 0.83, e + w * 0.79, n + d * 0.83)
        low = min(
            cemetery.ground_height(field, x, y) for x, y in outline.exterior.coords
        )
        cemetery.solid(
            parts, pedestal, min(low - 0.03, top - 0.15), top - 0.121, (105, 98, 81)
        )
        cemetery.solid(parts, outline, top - 0.122, top, concrete)
        if index == plaque["slab_index"]:
            pe, pn = np.array([e, n]) + plaque["offset_enu_m"]
            depth, width = plaque["size_enu_m"]
            assert outline.covers(
                box(pe - depth / 2, pn - width / 2, pe + depth / 2, pn + width / 2)
            )
            cemetery.flat_box(
                parts, pe, pn, depth, width, top, top + 0.006, (158, 163, 163)
            )
            for line, shift in zip(
                plaque["lines"], (0.064, 0.001, -0.062), strict=True
            ):
                cemetery.text_strokes(
                    letters,
                    line,
                    lambda u, v: (pe + shift + v - 0.017, pn - u, top + 0.007),
                    0.023,
                    0.034,
                    (74, 68, 60),
                )
        else:
            cemetery.flat_box(parts, e, n, 0.28, 0.43, top, top + 0.009, bronze)
        for panel in slab.get("tilted_panels", ()):
            x, y = np.array([e, n]) + panel["offset_enu_m"]
            thickness, span, rise = panel["dimensions_m"]
            angle = np.deg2rad(panel["tilt_degrees"])
            mesh = trimesh.creation.box(extents=(thickness, rise, span))
            transform = trimesh.transformations.rotation_matrix(angle, (0, 0, 1))
            transform[:3, 3] = [
                x - rise * np.sin(angle) / 2,
                top + rise * np.cos(angle) / 2 - 0.015,
                -y,
            ]
            mesh.apply_transform(transform)
            assert outline.covers(
                box(
                    mesh.bounds[0, 0],
                    -mesh.bounds[1, 2],
                    mesh.bounds[1, 0],
                    -mesh.bounds[0, 2],
                )
            )
            mesh.visual.vertex_colors = (124, 121, 105, 255)
            parts.append(mesh)
        footings.append(outline)

    e, n = record["marker_center_enu_m"]
    w, h = record["marker_width_m"], record["marker_height_m"]
    ground = cemetery.ground_height(field, e, n)
    cemetery.flat_box(
        parts, e, n, 0.71, 0.82, ground - 0.05, ground + 0.24, (138, 130, 112)
    )
    start = ground + 0.23
    shape = Polygon(
        [
            (w * u, start + (h - 0.23) * v)
            for u, v in (
                (0, 0),
                (1, 0),
                (1, 0.88),
                (0.79, 0.966),
                (0.5, 1),
                (0.21, 0.966),
                (0, 0.88),
            )
        ]
    )
    _, _, _, _, _, carve = cemetery.fairmount.chapter.setup_face(
        parts, (e, n + w / 2), (e, n - w / 2)
    )
    carve(shape, -0.135, 0.135, (155, 118, 106))
    for side, name, glyph_width in (
        (-1, record["marker_faces"]["west"], 0.083),
        (1, record["marker_faces"]["east"], 0.059),
    ):
        cemetery.flat_box(
            parts,
            e + side * 0.136,
            n,
            0.008,
            0.603,
            ground + 0.588,
            ground + 0.710,
            (112, 103, 88),
        )
        cemetery.text_strokes(
            letters,
            name,
            lambda u, v: (e + side * 0.142, n + side * u, ground + 0.617 + v),
            glyph_width,
            0.068,
            (199, 184, 158),
        )
    footings.append(box(e - 0.355, n - 0.41, e + 0.355, n + 0.41))
    return parts, letters, footings


def humphrey_monument(record, field):
    e, n = record["center_enu_m"]
    h, width = record["height_m"], record["base_width_m"]
    base = cemetery.ground_height(field, e, n)
    parts = []
    for scale, low, high, color in (
        (1, -0.020, 0.062, (145, 145, 136)),
        (0.88, 0.061, 0.124, (170, 168, 154)),
        (0.74, 0.122, 0.256, (181, 177, 161)),
    ):
        cemetery.flat_box(
            parts,
            e,
            n,
            width * scale,
            width * scale,
            base + h * low,
            base + h * high,
            color,
        )
    profile = (
        (0, 0.255),
        (0.33, 0.255),
        (0.36, 0.275),
        (0.36, 0.286),
        (0.26, 0.307),
        (0.241, 0.32),
        (0.228, 0.725),
        (0.248, 0.752),
        (0.305, 0.758),
        (0.31, 0.789),
        (0.235, 0.812),
        (0.15, 0.832),
        (0.16, 0.858),
        (0.242, 0.876),
        (0.269, 0.904),
        (0.255, 0.924),
        (0.206, 0.949),
        (0.194, 0.973),
        (0.10, 0.985),
        (0.083, 1),
        (0, 1),
    )
    mesh = trimesh.creation.revolve([(r, h * z) for r, z in profile], sections=28)
    mesh.vertices = mesh.vertices[:, [0, 2, 1]] * [1, 1, -1] + [e, base, -n]
    mesh.visual.vertex_colors = np.tile((182, 180, 166, 255), (len(mesh.vertices), 1))
    parts.append(mesh)
    half = width / 2
    return parts, box(e - half, n - half, e + half, n + half)


def severson_marker(parts, letters, grade, row, size, height):
    e, n = row["center_enu_m"]
    depth, width = size
    z = grade(e, n)
    pale, dark = (155, 166, 163), (121, 136, 133)
    cemetery.flat_box(
        parts, e, n, depth + 0.07, width + 0.07, z - 0.045, z + 0.039, (144, 141, 123)
    )
    section = ((-1, -1), (1, -1), (1, 1), (-1, 1))
    profile = (
        (0.039, 1.00),
        (0.105, 1.00),
        (0.143, 0.97),
        (0.152, 0.86),
        (0.256, 0.74),
        (0.270, 0.83),
        (0.300, 0.78),
    )
    parts.append(
        stone_rings(
            [
                [
                    (e + x * depth * s / 2, z + t, -n + y * width * s / 2)
                    for x, y in section
                ]
                for t, s in profile
            ],
            [dark, pale, dark, dark, pale, dark],
        )
    )
    for i, line in enumerate((row["name"], "SEVERSON", row["dates"])):
        baseline = z + 0.226 - i * 0.028
        cemetery.text_strokes(
            letters,
            line,
            lambda u, v: (
                e
                - depth / 2 * np.interp(baseline + v - z, [0.152, 0.256], [0.86, 0.74])
                - 0.002,
                n - u,
                baseline + v,
            ),
            0.020,
            0.021,
            (195, 204, 195),
        )
    # The curled legs rest on the plinth and the head turns toward the west face.
    for p, scales, tone in (
        ((e, n - 0.035, z + 0.374), (0.074, 0.115, 0.062), pale),
        ((e - 0.012, n + 0.063, z + 0.416), (0.058, 0.051, 0.071), pale),
        ((e - 0.039, n + 0.083, z + height - 0.041), (0.043, 0.035, 0.041), pale),
        (
            (e - 0.065, n + 0.092, z + height - 0.055),
            (0.031, 0.024, 0.023),
            (164, 174, 170),
        ),
        ((e - 0.014, n + 0.052, z + 0.455), (0.026, 0.016, 0.025), dark),
        ((e - 0.052, n + 0.058, z + 0.455), (0.010, 0.021, 0.020), dark),
        ((e - 0.043, n + 0.033, z + 0.321), (0.040, 0.054, 0.026), pale),
        ((e + 0.038, n + 0.027, z + 0.321), (0.028, 0.044, 0.024), pale),
        ((e - 0.031, n - 0.105, z + 0.323), (0.044, 0.059, 0.027), pale),
        ((e + 0.003, n - 0.146, z + 0.334), (0.020, 0.026, 0.029), dark),
    ):
        cemetery.orb(parts, p, scales, tone, subdivisions=1)
    for j in range(24):
        phase = j * np.pi * (3 - np.sqrt(5))
        radial = np.sqrt(1 - (j / 26) ** 2)
        p = (
            e + 0.072 * radial * np.cos(phase),
            n - 0.035 + 0.105 * radial * np.sin(phase),
            z + 0.374 + 0.058 * j / 26,
        )
        cemetery.orb(parts, p, (0.011, 0.012, 0.010), pale, subdivisions=0)
    return box(
        e - depth / 2 - 0.035,
        n - width / 2 - 0.035,
        e + depth / 2 + 0.035,
        n + width / 2 + 0.035,
    )


def draped_plot_curb(axis, grade, half_width, height, tone):
    parts = []
    samples = list(axis.segmentize(0.48).coords)
    for start, end in zip(samples[:-1], samples[1:], strict=True):
        shape = LineString([start, end]).buffer(half_width, cap_style="flat")
        mesh = cemetery.landscape.cap(shape, -0.065, height, tone)
        mesh.vertices[:, 1] += [grade(x, -y) for x, _, y in mesh.vertices]
        parts.append(mesh)
    return parts


def severson_plot(record, grade):
    parts, letters = [], []
    footings = [
        severson_marker(
            parts,
            letters,
            grade,
            row,
            record["zinc_base_size_m"],
            record["marker_height_m"],
        )
        for row in record["markers"]
    ]
    w, s, e, n = record["plot_bounds_enu_m"]
    a, b = record["curb_opening_e_m"]
    # Retain the south-side opening marked in the field sketch.
    outline = LineString([(a, s), (w, s), (w, n), (e, n), (e, s), (b, s)])
    border = draped_plot_curb(outline, grade, 0.077, 0.113, (148, 144, 123))
    return parts, letters, border, footings, outline


def wiscarson_marker(record, grade):
    e, n = record["center_enu_m"]
    z = grade(e, n)
    depth, width = record["base_size_enu_m"]
    h = record["height_m"]
    k = h / 1.42
    stone = (174, 174, 159)
    parts, letters = [], []
    cemetery.flat_box(
        parts, e, n, depth, width, z - 0.06, z + 0.205 * k, (142, 143, 129)
    )
    for side, text in ((1, ("MARY E.", "1851 - 1939")), (-1, ("JOHN", "1831 - 1906"))):
        y = n + side * 0.239
        cemetery.flat_box(parts, e, y, 0.30, 0.301, z + 0.205 * k, z + 0.459 * k, stone)
        for low, high, radius in (
            (0.457, 0.493, 0.146),
            (0.493, 0.546, 0.127),
            (0.546, 0.994, 0.112),
            (0.994, 1.021, 0.121),
            (1.021, 1.062, 0.151),
            (1.062, 1.091, 0.147),
        ):
            cemetery.cylinder_between(
                parts,
                (e, y, z + low * k),
                (e, y, z + high * k),
                radius,
                stone,
                sides=24,
            )
        for index, line in enumerate(text):
            cemetery.text_strokes(
                letters,
                line,
                lambda u, v: (e - 0.151, y - u, z + (0.397 - index * 0.066) * k + v),
                0.020,
                0.027,
                (118, 120, 109),
            )
    _, _, _, _, _, carve = cemetery.fairmount.chapter.setup_face(
        parts, (e, n + 0.44), (e, n - 0.44)
    )
    arch_coords = (
        (0, 1.06),
        (0, 1.19),
        (0.21, 1.20),
        (0.32, 1.30),
        (0.38, 1.354),
        (0.38, 1.38),
        (0.46, 1.42),
        (0.56, 1.42),
        (0.64, 1.38),
        (0.64, 1.35),
        (0.69, 1.30),
        (0.79, 1.20),
        (1, 1.19),
        (1, 1.06),
        (0.65, 1.06),
        (0.62, 1.095),
        (0.55, 1.132),
        (0.50, 1.152),
        (0.45, 1.132),
        (0.38, 1.095),
        (0.35, 1.06),
    )
    carve(
        Polygon([(x * 0.88, z + y * k) for x, y in arch_coords]), -0.126, 0.126, stone
    )
    # Three interlocking rings are legible on the 1997 photograph.
    for i in (-1, 0, 1):
        loop = [
            (
                e - 0.128,
                n + i * 0.048 + 0.034 * np.cos(t),
                z + (1.238 + 0.014 * (i % 2)) * k + 0.022 * np.sin(t),
            )
            for t in np.linspace(0, 2 * np.pi, 17)
        ]
        for a, b in zip(loop[:-1], loop[1:], strict=True):
            cemetery.cylinder_between(letters, a, b, 0.005, (143, 145, 132), sides=5)
    return (
        parts,
        letters,
        box(e - depth / 2, n - width / 2, e + depth / 2, n + width / 2),
    )


def measured_plot_edges(record, grade):
    parts, bounds = [], []
    length = 0.0
    for run in record["curbs"]:
        axis = LineString(run["ends_enu_m"])
        half_width = run["width_m"] / 2
        parts.extend(
            draped_plot_curb(axis, grade, half_width, run["height_m"], (150, 147, 130))
        )
        bounds.append(axis.buffer(half_width, cap_style="flat"))
        length += axis.length
    return parts, unary_union(bounds), length


def griffin_shaft(record, grade):
    e, n = record["center_enu_m"]
    z = grade(e, n)
    width, depth = record["footprint_size_m"]
    footing = box(e - width / 2, n - depth / 2, e + width / 2, n + depth / 2)
    parts = []
    cemetery.flat_box(parts, e, n, width, depth, z - 0.065, z + 0.205, (108, 111, 103))
    profile = (
        (0.203, 0.311, 0.326),
        (0.346, 0.311, 0.326),
        (0.394, 0.257, 0.278),
        (0.521, 0.248, 0.267),
        (0.554, 0.215, 0.225),
        (1.707, 0.179, 0.189),
        (1.748, 0.194, 0.203),
        (1.784, 0.229, 0.239),
        (1.828, 0.229, 0.239),
        (1.861, 0.201, 0.210),
        (1.928, 0.172, 0.177),
        (2.017, 0.133, 0.139),
        (2.098, 0.087, 0.091),
        (record["height_m"], 0.036, 0.038),
    )
    rings = []
    for h, x, y in profile:
        bevel = 0.034
        corners = [
            (-x + bevel, -y),
            (x - bevel, -y),
            (x, -y + bevel),
            (x, y - bevel),
            (x - bevel, y),
            (-x + bevel, y),
            (-x, y - bevel),
            (-x, -y + bevel),
        ]
        rings.append([(e + de, z + h, -n - dn) for de, dn in corners])
    tones = (
        [(126, 127, 118)] * 4
        + [(174, 174, 163)] * 2
        + [(139, 140, 132)] * 3
        + [(125, 127, 120)] * 4
    )
    parts.append(stone_rings(rings, tones))
    for a, b in (
        ((e - 0.216, n - 0.192), (e - 0.216, n + 0.192)),
        ((e + 0.216, n + 0.192), (e + 0.216, n - 0.192)),
        ((e - 0.182, n + 0.224), (e + 0.182, n + 0.224)),
        ((e + 0.182, n - 0.224), (e - 0.182, n - 0.224)),
    ):
        _, _, _, _, _, slab = cemetery.fairmount.chapter.setup_face(parts, a, b)
        span = hypot(b[0] - a[0], b[1] - a[1])
        arch = Polygon(
            [
                (span * t, z + h)
                for t, h in (
                    (0, 1.786),
                    (1, 1.786),
                    (1, 1.830),
                    (0.84, 1.897),
                    (0.67, 1.941),
                    (0.50, 1.963),
                    (0.33, 1.941),
                    (0.16, 1.897),
                    (0, 1.830),
                )
            ]
        )
        slab(arch, -0.048, 0.012, (154, 155, 145))
    return parts, footing


def griffin_ironwork(record, grade):
    parts, footprints, installed_posts = [], [], set()
    height = record["posts_height_m"]
    rail_radius, post_radius = record["rail_radius_m"], record["post_radius_m"]
    rail_tones = ((103, 79, 56), (112, 83, 61))
    length = 0
    for run in record["runs"]:
        axis = LineString(run["ends_enu_m"])
        posts = []
        for stop in run["post_stops"]:
            p = axis.interpolate(stop, normalized=True)
            e, n = round(p.x, 6), round(p.y, 6)
            z = grade(e, n)
            posts.append((e, n, z))
            if (e, n) in installed_posts:
                continue
            installed_posts.add((e, n))
            cemetery.cylinder_between(
                parts,
                (e, n, z + 0.10),
                (e, n, z + height),
                post_radius,
                (102, 76, 55),
                sides=8,
            )
            cemetery.orb(
                parts,
                (e, n, z + height),
                (post_radius * 1.18, post_radius * 1.18, 0.024),
                (117, 87, 61),
            )
        for a, b in zip(posts[:-1], posts[1:], strict=True):
            for level, tone in zip(record["rail_levels_m"], rail_tones, strict=True):
                cemetery.cylinder_between(
                    parts,
                    (a[0], a[1], a[2] + level),
                    (b[0], b[1], b[2] + level),
                    rail_radius,
                    tone,
                    sides=8,
                )
        footprints.append(axis.buffer(post_radius * 1.18, cap_style="square"))
        length += axis.length
    return parts, footprints, length, len(installed_posts)


def kincaid_markers(record, grade):
    e, n = record["center_enu_m"]
    z = grade(e, n)
    w, d = (size / 2 for size in record["footprint_size_m"])
    parts, lettering = [], []
    base = box(e - w, n - d, e + w, n + d)
    cemetery.solid(parts, base, z - 0.06, z + 0.19, (139, 152, 151))
    profile = [
        (0.183, 0.268, 0.294),
        (0.259, 0.266, 0.290),
        (0.277, 0.253, 0.275),
        (1.693, 0.228, 0.256),
        (1.751, 0.251, 0.278),
        (1.777, 0.280, 0.308),
        (1.853, 0.289, 0.316),
        (1.889, 0.326, 0.365),
        (1.958, 0.326, 0.365),
        (record["height_m"], 0.292, 0.327),
    ]
    rings = []
    for h, x, y in profile:
        t = 0.021
        corners = (
            (-x + t, -y),
            (x - t, -y),
            (x, -y + t),
            (x, y - t),
            (x - t, y),
            (-x + t, y),
            (-x, y - t),
            (-x, -y + t),
        )
        rings.append([(e + dx, z + h, -n - dy) for dx, dy in corners])
    shades = [(142, 153, 150)] * 3 + [(113, 130, 128)] * 3 + [(156, 164, 156)] * 3
    parts.append(stone_rings(rings, shades))
    cemetery.text_strokes(
        lettering,
        "KINCAID",
        lambda u, v: (
            e - (0.253 - (1.25 + v - 0.277) * 0.025 / 1.416) - 0.004,
            n - u,
            z + 1.25 + v,
        ),
        0.047,
        0.086,
        (75, 89, 84),
    )
    tablets = []
    for east, north in record["nearby_tablets"]:
        shape = box(east - 0.22, north - 0.305, east + 0.22, north + 0.305)
        surface = grade(east, north)
        cemetery.solid(parts, shape, surface - 0.043, surface + 0.105, (153, 158, 147))
        tablets.append(shape)
    return parts, lettering, base, tablets


def dorris_tablet(record, grade):
    e, n = record["center_enu_m"]
    z = grade(e, n)
    w, d = (size / 2 for size in record["footprint_size_m"])
    parts, lettering = [], []
    base = box(e - w, n - d, e + w, n + d)
    cemetery.solid(parts, base, z - 0.052, z + 0.127, (119, 135, 139))
    slab_w, slab_d = w - 0.058, d - 0.065

    def top(east):
        return z + record["high_point_m"] - 0.102 * (e + slab_w - east) / (2 * slab_w)

    tablet = cemetery.landscape.cap(
        box(e - slab_w, n - slab_d, e + slab_w, n + slab_d),
        z + 0.121,
        z + 0.36,
        (131, 144, 149),
    )
    crest = np.isclose(tablet.vertices[:, 1], z + 0.36)
    tablet.vertices[crest, 1] = top(tablet.vertices[crest, 0])
    parts.append(tablet)
    ink = (72, 88, 92)
    cemetery.text_strokes(
        lettering,
        "DORRIS",
        lambda u, v: (e - slab_w - 0.003, n - u, z + 0.166 + v),
        0.083,
        0.072,
        ink,
    )
    for name, across, inward in (
        ("BENJAMIN F", 0.245, 0.161),
        ("1829-1915", 0.245, 0.081),
        ("CECILE PELLET", -0.239, 0.161),
        ("1832-1906", -0.239, 0.081),
        ("EDWARD P", 0.245, -0.077),
        ("1860-1937", 0.245, -0.155),
    ):
        cemetery.text_strokes(
            lettering,
            name,
            lambda u, v: (e + inward + v, n + across - u, top(e + inward + v) + 0.0035),
            0.025,
            0.039,
            (88, 105, 108),
        )
    return parts, lettering, base


def bonnett_monument(record, grade):
    e, n = record["center_enu_m"]
    z = grade(e, n)
    w = record["zinc_base_m"] / 2
    zinc = (149, 154, 149)
    shade = (128, 137, 135)
    bright = (165, 171, 166)
    letters, parts = [], []
    corners = ((-1, -1), (1, -1), (1, 1), (-1, 1))
    profile = (
        (-0.08, w, shade),
        (0.31, w, zinc),
        (0.355, w - 0.021, bright),
        (0.391, 0.310, zinc),
        (0.545, 0.310, shade),
        (0.584, 0.265, bright),
        (0.639, 0.259, zinc),
        (1.538, 0.249, zinc),
        (1.570, 0.288, bright),
        (1.631, 0.276, shade),
        (1.798, 0.107, zinc),
        (1.852, 0.084, shade),
        (1.896, 0.112, zinc),
        (1.985, 0.155, bright),
        (2.079, 0.158, zinc),
        (2.123, 0.135, bright),
        (2.148, 0.079, shade),
        (2.194, 0.082, bright),
        (2.236, 0.040, zinc),
        (record["height_m"], 0.018, bright),
    )
    parts.append(
        stone_rings(
            [
                [(e + a * r, z + h, -n - b * r) for a, b in corners]
                for h, r, _ in profile
            ],
            [tone for _, _, tone in profile[1:]],
        )
    )
    inscription_faces = {
        tuple(face["outward_enu"]): face["lines"] for face in record["plate_faces"]
    }
    for normal in ((1, 0), (0, 1), (-1, 0), (0, -1)):
        face = np.array(normal)
        along = np.array([-face[1], face[0]])
        center = np.array([e, n])
        _, _, _, _, point, slab = cemetery.fairmount.chapter.setup_face(
            parts, center - along * w, center + along * w
        )
        # A pointed hood over an arched applied zinc tablet on each visible face.
        for uprights, inner, outer, tone in (
            (
                [
                    (-0.186, 0.73),
                    (0.186, 0.73),
                    (0.178, 1.402),
                    (0.135, 1.492),
                    (0, 1.55),
                    (-0.135, 1.492),
                    (-0.178, 1.402),
                ],
                0.250,
                0.271,
                shade,
            ),
            (
                [
                    (-0.161, 0.76),
                    (0.161, 0.76),
                    (0.155, 1.394),
                    (0.115, 1.465),
                    (0, 1.519),
                    (-0.115, 1.465),
                    (-0.155, 1.394),
                ],
                0.271,
                0.278,
                (108, 124, 122),
            ),
            (
                [
                    (-0.256, 1.459),
                    (-0.244, 1.607),
                    (0, 1.793),
                    (0.244, 1.607),
                    (0.256, 1.459),
                    (0.196, 1.502),
                    (0.174, 1.589),
                    (0, 1.715),
                    (-0.174, 1.589),
                    (-0.196, 1.502),
                ],
                0.219,
                0.307,
                bright,
            ),
        ):
            slab(Polygon([(w + u, z + h) for u, h in uprights]), inner, outer, tone)
        for line in (-1, 1):
            u = w + line * 0.218
            cemetery.beam(
                parts,
                point(u, 0.258, z + 0.62),
                point(u, 0.258, z + 1.484),
                0.015,
                zinc,
            )
            for h in (0.699, 1.353, 1.492):
                cemetery.beam(
                    parts,
                    point(u - 0.017, 0.265, z + h),
                    point(u + 0.017, 0.265, z + h),
                    0.010,
                    bright,
                )
        drape = [
            point(w + u, 0.282, z + 1.572 - 0.046 * (1 - (u / 0.164) ** 2))
            for u in np.linspace(-0.164, 0.164, 9)
        ]
        for a, b in zip(drape[:-1], drape[1:], strict=True):
            cemetery.beam(parts, a, b, 0.006, zinc)
        for index, h in enumerate((0.121, 0.202, 0.281)):
            for offset in (-0.263, -0.100, 0.084, 0.256):
                u = w + offset + (index % 2) * 0.011
                p = [
                    (u - 0.052, h - 0.013),
                    (u - 0.032, h + 0.017),
                    (u + 0.026, h + 0.021),
                    (u + 0.056, h - 0.009),
                    (u + 0.018, h - 0.024),
                ]
                slab(
                    Polygon([(x, z + y) for x, y in p]),
                    w + 0.001,
                    w + 0.007,
                    shade if index == 1 else zinc,
                )
        cemetery.text_strokes(
            letters,
            "BONNETT",
            lambda u, v: point(w + u, 0.313, z + 0.427 + v),
            0.044,
            0.079,
            bright,
        )
        for i, line in enumerate(inscription_faces.get(normal, ())):
            cemetery.text_strokes(
                letters,
                line,
                lambda u, v: point(w + u, 0.279, z + 1.287 - i * 0.077 + v),
                min(0.022, 0.268 / (len(line) * 1.23)),
                0.041,
                bright,
            )
        if normal == (1, 0):
            bonnett_sheaf(letters, point, w, z, bright)
    return parts, letters, box(e - w, n - w, e + w, n + w)


def bonnett_sheaf(parts, point, w, z, tone):
    """Simplify the documented bound wheat and scythe as raised metal strokes."""
    strokes = [
        [
            (-0.072, 0.948),
            (0.098, 1.218),
            (0.108, 1.269),
            (0.069, 1.297),
            (0.016, 1.301),
        ],
        [(-0.071, 1.036), (0.034, 1.032)],
    ]
    for i in (-2, -1, 0, 1, 2):
        root, tip = -0.018 + i * 0.008, -0.018 + i * 0.027
        strokes.extend(
            (
                [(root, 0.965), (root, 1.046), (tip, 1.272)],
                [(tip - 0.016, 1.233), (tip, 1.269), (tip + 0.012, 1.246)],
            )
        )
    for stroke in strokes:
        coords = [point(w + u, 0.283, z + h) for u, h in stroke]
        for a, b in zip(coords[:-1], coords[1:], strict=True):
            cemetery.beam(parts, a, b, 0.004, tone)
    cemetery.text_strokes(
        parts,
        "AT REST",
        lambda u, v: point(w + u, 0.280, z + 0.863 + v),
        0.026,
        0.048,
        tone,
    )


def zinc_stack(parts, e, n, grade, tiers):
    rings = [
        [
            (e - half_e, grade + h, -n + half_n),
            (e + half_e, grade + h, -n + half_n),
            (e + half_e, grade + h, -n - half_n),
            (e - half_e, grade + h, -n - half_n),
        ]
        for h, half_e, half_n, _ in tiers
    ]
    parts.append(stone_rings(rings, [tone for _, _, _, tone in tiers[1:]]))


def zinc_arch(z, center, half_width, foot, shoulder, crown, pointed):
    if pointed:
        head = [(1, 0), (0.73, 0.58), (0, 1), (-0.73, 0.58), (-1, 0)]
    else:
        head = [(np.cos(a), np.sin(a)) for a in np.linspace(0, np.pi, 13)]
    return Polygon(
        [
            (center - half_width, z + foot),
            (center + half_width, z + foot),
            *[
                (center + half_width * u, z + shoulder + (crown - shoulder) * v)
                for u, v in head
            ],
        ]
    )


def kitchen_or_kompp(parts, letters, record, grade):
    e, n = record["center_enu_m"]
    z = grade(e, n)
    h = record["height_m"]
    half = record["cast_base_m"] / 2
    concrete, zinc, dark, light = (
        (149, 145, 131),
        (143, 153, 153),
        (111, 127, 130),
        (169, 176, 172),
    )
    pointed = record["pointed_hood"]
    profile = (
        (-0.024, 1.15, concrete),
        (0.046, 1.15, concrete),
        (0.055, 1.00, dark),
        (0.166, 1.00, zinc),
        (0.190, 0.96, light),
        (0.216, 0.77, zinc),
        (0.276, 0.77, dark),
        (0.302, 0.60, light),
        (0.333, 0.57, zinc),
        (0.704, 0.57, zinc),
        (0.738, 0.72, light),
        (0.780, 0.67, zinc),
        (0.833, 0.27, zinc),
        (0.866, 0.21, dark),
        (0.894, 0.36, light),
        (0.939, 0.40 if pointed else 0.43, zinc),
        (0.964, 0.35, light),
        (0.986, 0.15, zinc),
        (1.000, 0.052, light),
    )
    zinc_stack(
        parts,
        e,
        n,
        z,
        [(level * h, half * r, half * r, tint) for level, r, tint in profile],
    )
    center = np.array([e, n])
    for side, names in zip(
        ((1, 0), (0, 1), (-1, 0), (0, -1)), record["tablet_names"], strict=True
    ):
        along = np.array([-side[1], side[0]])
        _, _, _, _, point, slab = cemetery.fairmount.chapter.setup_face(
            parts, center - along * half, center + along * half
        )
        face = half * 0.57
        surround = zinc_arch(z, half, 0.192, h * 0.35, h * 0.644, h * 0.712, pointed)
        insert = zinc_arch(z, half, 0.162, h * 0.367, h * 0.635, h * 0.694, pointed)
        hood = zinc_arch(z, half, 0.239, h * 0.655, h * 0.735, h * 0.803, pointed)
        slab(surround, face - 0.002, face + 0.019, light)
        slab(insert, face + 0.018, face + 0.027, dark)
        slab(
            hood.difference(
                zinc_arch(z, half, 0.205, h * 0.646, h * 0.715, h * 0.768, pointed)
            ),
            face - 0.006,
            face + 0.072,
            zinc,
        )
        for u in (-0.167, 0.167):
            cemetery.beam(
                parts,
                point(half + u, face + 0.031, z + h * 0.37),
                point(half + u, face + 0.028, z + h * 0.639),
                0.012,
                zinc,
            )
        if pointed and side == (1, 0):
            for mirror in (-1, 1):
                center_u = half + mirror * 0.055
                cemetery.orb(
                    letters,
                    point(center_u, face + 0.037, z + h * 0.561),
                    (0.019, 0.018, 0.021),
                    light,
                )
                silhouette = [
                    (0, 0.549),
                    (0.032, 0.513),
                    (-0.021, 0.483),
                    (0.028, 0.477),
                ]
                kneeling = [
                    point(center_u + mirror * u, face + 0.038, z + h * y)
                    for u, y in silhouette
                ]
                for a, b in zip(kneeling, kneeling[1:]):
                    cemetery.beam(letters, a, b, 0.009, light)
        if not pointed and side == (1, 0):
            relief = [
                point(
                    half + 0.070 * np.cos(a),
                    face + 0.036,
                    z + h * 0.525 + 0.106 * np.sin(a),
                )
                for a in np.linspace(0, 2 * np.pi, 21)
            ]
            for a, b in zip(relief, relief[1:]):
                cemetery.beam(letters, a, b, 0.006, light)
        if not pointed and side == (-1, 0):
            garland = [
                point(half + u, face + 0.036, z + h * 0.49 + 0.08 * (u / 0.123) ** 2)
                for u in np.linspace(-0.123, 0.123, 11)
            ]
            for a, b in zip(garland, garland[1:]):
                cemetery.beam(letters, a, b, 0.006, light)
        if pointed:
            cord = [
                point(
                    half + u, face + 0.061, z + h * (0.752 - 0.050 * (u / 0.149) ** 2)
                )
                for u in np.linspace(-0.149, 0.149, 9)
            ]
            for a, b in zip(cord, cord[1:]):
                cemetery.beam(letters, a, b, 0.006, light)
        for index, line in enumerate(names):
            cemetery.text_strokes(
                letters,
                line,
                lambda u, v: point(
                    half + u, face + 0.031, z + h * (0.591 - index * 0.045) + v
                ),
                min(0.028, 0.26 / (len(line) * 1.25)),
                0.047,
                light,
            )
        if side == (-1, 0) or (not pointed and side == (1, 0)):
            cemetery.text_strokes(
                letters,
                record["name"],
                lambda u, v: point(half + u, half * 0.783, z + h * 0.226 + v),
                0.039,
                0.074,
                light,
            )
        for i, u in enumerate(np.linspace(-half * 0.73, half * 0.73, 6)):
            x = 0.034 if i % 2 else 0.042
            slab(
                Polygon(
                    [
                        (half + u - x, z + h * 0.087),
                        (half + u - x * 0.55, z + h * 0.132),
                        (half + u + x, z + h * 0.122),
                        (half + u + x * 0.65, z + h * 0.076),
                    ]
                ),
                half - 0.003,
                half + 0.006,
                dark if i % 3 == 0 else zinc,
            )
    footing = half * 1.15
    return box(e - footing, n - footing, e + footing, n + footing)


def zinc_pillow_face(parts, plan, elevation, center, half_width, depth):
    e, n = center
    centers = (
        (e - 0.071, n),
        (e + 0.042, n),
        (e - 0.014, n - half_width * 0.77),
        (e - 0.014, n + half_width * 0.77),
    )
    radius = 0.010
    seat_tint = (143, 156, 152)
    outlines = [Point(point).buffer(radius, quad_segs=4) for point in centers]

    def surface(shape, height, tone):
        vertices = [
            (x, height(x, y), -y)
            for triangle in constrained_delaunay_triangles(shape).geoms
            for x, y in list(orient(triangle).exterior.coords)[:3]
        ]
        mesh = trimesh.Trimesh(
            vertices=vertices,
            faces=np.arange(len(vertices)).reshape(-1, 3),
            process=False,
        )
        mesh.visual.vertex_colors = (*tone, 255)
        parts.append(mesh)

    surface(plan.difference(unary_union(outlines)), elevation, seat_tint)
    for (east, north), outline in zip(centers, outlines, strict=True):
        rim = radius * 0.6
        inset = Point(east, north).buffer(rim, quad_segs=4)
        assert plan.covers(outline)
        surface(
            outline.difference(inset),
            lambda x, y: (
                elevation(x, y)
                + depth
                * np.clip((radius - hypot(x - east, y - north)) / (radius - rim), 0, 1)
            ),
            (131, 143, 140),
        )
        surface(
            inset,
            lambda x, y: elevation(x, y) + depth,
            (121, 132, 129) if depth < 0 else (150, 161, 157),
        )


def zinc_pillow(parts, letters, record, grade):
    e, n = record["center_enu_m"]
    half_e, half_n, h = record["dimensions_m"]
    half_e /= 2
    half_n /= 2
    z = grade(e, n)
    corners = ((-1, -1), (1, -1), (1, 1), (-1, 1))
    tiers = ((-0.05, 1.08), (0.045, 1.08), (0.117, 1.0), (h, 0.84))
    slope = record.get("top_slope", 0.31)
    rings = [
        [
            (e + a * half_e * scale, z + level, -n - b * half_n * scale)
            for a, b in corners
        ]
        for level, scale in tiers
    ]
    rings[-1] = [
        (x, y - slope * (e + half_e * 0.84 - x), south) for x, y, south in rings[-1]
    ]
    depth = record.get("face_relief_m", 0)
    parts.append(
        stone_rings(
            rings, [(157, 151, 136), (123, 138, 137), (143, 156, 152)], cap=not depth
        )
    )
    if depth:
        zinc_pillow_face(
            parts,
            Polygon([(x, -south) for x, _, south in rings[-1]]),
            lambda x, _: z + h - slope * (e + half_e * 0.84 - x),
            (e, n),
            half_n,
            depth,
        )
    cemetery.text_strokes(
        letters,
        record["label"],
        lambda u, v: (
            e + v - 0.039,
            n - u,
            z + h + 0.004 - slope * (half_e * 0.84 - v + 0.039),
        ),
        record.get("glyph_width_m", 0.030),
        record.get("glyph_height_m", 0.058),
        (178, 185, 178),
    )
    return box(
        e - half_e * 1.08, n - half_n * 1.08, e + half_e * 1.08, n + half_n * 1.08
    )


def jennings_zinc(parts, letters, record, grade):
    e, n = record["center_enu_m"]
    z = grade(e, n)
    h = record["height_m"]
    a, b = np.array(record["concrete_base_enu_m"]) / 2
    u, v = np.array(record["cast_base_enu_m"]) / 2
    concrete, rust, zinc, bright, recess = (
        (151, 145, 133),
        (125, 135, 134),
        (145, 155, 151),
        (172, 179, 172),
        (102, 116, 117),
    )
    zinc_stack(
        parts,
        e,
        n,
        z,
        [
            (-0.048, a, b, concrete),
            (0.145, a, b, concrete),
            (0.145, u, v, rust),
            (0.350, u, v, rust),
            (0.401, u * 0.93, v * 0.93, bright),
            (0.476, u * 0.78, v * 0.82, zinc),
            (0.528, u * 0.78, v * 0.82, bright),
            (0.547, 0.342, 0.520, zinc),
            (1.420, 0.342, 0.520, zinc),
            (1.472, 0.420, 0.615, bright),
            (1.534, 0.431, 0.642, rust),
            (1.572, 0.390, 0.598, bright),
        ],
    )
    center = np.array([e, n])
    labels = (
        (("MARY",), ("RHODA J",)),
        (("ADDIE", "CHARLES"),),
        (("RHODA J",), ("A C",)),
        (("MARY V",),),
    )
    for side, names in zip(((1, 0), (0, 1), (-1, 0), (0, -1)), labels, strict=True):
        along = np.array([-side[1], side[0]])
        half = v if side[0] else u
        _, _, _, _, point, slab = cemetery.fairmount.chapter.setup_face(
            parts, center - along * half, center + along * half
        )
        face = 0.342 if side[0] else 0.520
        slots = [-0.231, 0.231] if side[0] else [0.0]
        for offset, panel in zip(slots, names, strict=True):
            span = 0.184 if side[0] else 0.233
            slab(
                zinc_arch(z, half + offset, span, 0.617, 1.223, 1.37, True),
                face,
                face + 0.026,
                bright,
            )
            slab(
                zinc_arch(z, half + offset, span - 0.022, 0.644, 1.209, 1.338, True),
                face + 0.023,
                face + 0.033,
                recess,
            )
            for index, title in enumerate(panel):
                cemetery.text_strokes(
                    letters,
                    title,
                    lambda du, dv: point(
                        half + offset + du, face + 0.036, z + 1.077 - index * 0.105 + dv
                    ),
                    min(0.036, 0.26 / (len(title) * 1.25)),
                    0.054,
                    bright,
                )
        inset = 0.487 if side[0] else half * 0.63
        for offset in (-inset, inset):
            shaft = half + offset
            cemetery.cylinder_between(
                parts,
                point(shaft, face + 0.021, z + 0.575),
                point(shaft, face + 0.021, z + 1.388),
                0.026,
                bright,
                sides=10,
            )
            for level, radius in ((0.588, 0.042), (1.374, 0.038), (1.416, 0.046)):
                cemetery.cylinder_between(
                    parts,
                    point(shaft, face + 0.018, z + level),
                    point(shaft, face + 0.018, z + level + 0.042),
                    radius,
                    zinc,
                    sides=10,
                )
        if side == (1, 0):
            crown = zinc_arch(z, half, 0.545, 1.557, 1.619, h, False)
            slab(crown, -0.391, 0.391, zinc)
        if side[0]:
            crest = zinc_arch(z, half, 0.400, 1.589, 1.647, h - 0.052, False)
            slab(crest, 0.388, 0.408, rust)
            for k in np.linspace(0, 2 * np.pi, 32)[:-1]:
                p = point(
                    half + 0.113 * np.cos(k), 0.412, z + 1.742 + 0.113 * np.sin(k)
                )
                q = point(
                    half + 0.113 * np.cos(k + 2 * np.pi / 31),
                    0.412,
                    z + 1.742 + 0.113 * np.sin(k + 2 * np.pi / 31),
                )
                cemetery.beam(parts, p, q, 0.008, bright)
            cemetery.text_strokes(
                letters,
                "J",
                lambda du, dv: point(half + du, 0.416, z + 1.687 + dv),
                0.097,
                0.116,
                bright,
            )
            cemetery.text_strokes(
                letters,
                "JENNINGS",
                lambda du, dv: point(half + du, u * 0.78 + 0.005, z + 0.483 + dv),
                0.045,
                0.039,
                bright,
            )
    return box(e - a, n - b, e + a, n + b)


def upright_headstone(parts, row, grade):
    e, n = row["position_enu_m"]
    width, thickness, height = (row[k] for k in ("width_m", "thickness_m", "height_m"))
    z = grade(e, n)
    _, _, _, _, point, slab = cemetery.fairmount.chapter.setup_face(
        parts, (e, n + width / 2), (e, n - width / 2)
    )
    shoulder = z + height - min(0.12, width * 0.27)
    if row["profile"] == "round":
        crown = [
            (width * f, shoulder + (z + height - shoulder) * rise)
            for f, rise in [
                (1, 0),
                (0.86, 0.64),
                (0.68, 0.91),
                (0.5, 1),
                (0.32, 0.91),
                (0.14, 0.64),
                (0, 0),
            ]
        ]
    else:
        crown = [(width, z + height), (0, z + height)]
    color = {"pale": (195, 191, 167), "weathered": (119, 122, 109)}[row["tone"]]
    slab(
        Polygon([(0, z - 0.08), (width, z - 0.08), *crown]),
        -thickness / 2,
        thickness / 2,
        color,
    )
    if row.get("shield"):
        shield = [
            (0.27, 0.69),
            (0.73, 0.69),
            (0.70, 0.55),
            (0.50, 0.49),
            (0.30, 0.55),
            (0.27, 0.69),
        ]
        marks = [
            point(x * width, thickness / 2 + 0.001, z + y * height) for x, y in shield
        ]
        for a, b in zip(marks[:-1], marks[1:], strict=True):
            cemetery.beam(parts, a, b, 0.003, (151, 148, 133))
    return box(e - thickness / 2, n - width / 2, e + thickness / 2, n + width / 2)


def low_grave_tablet(parts, row, grade):
    e, n = row["position_enu_m"]
    half_width, half_depth = row["width_m"] / 2, row["depth_m"] / 2
    shape = box(e - half_depth, n - half_width, e + half_depth, n + half_width)
    east_edge, west_edge = row["edge_heights_m"]
    color = {"pale": (174, 174, 162), "weathered": (135, 137, 128)}[row["tone"]]

    def top(x, y):
        fraction = (e + half_depth - x) / (2 * half_depth)
        return grade(x, y) + east_edge + (west_edge - east_edge) * fraction

    foundation = min(grade(x, y) for x, y in shape.exterior.coords) - 0.045
    parts.append(
        cemetery.geometry.shell(shape, foundation, top, color, (126, 123, 113))
    )
    return shape


def gar_tablet(parts, ground, row, grade):
    e, n = row["center_enu_m"]
    dx, dy = (size / 2 for size in row["size_east_north_m"])
    low, high = row["sloped_height_m"]
    pad = Polygon(row["setting_enu_m"])
    z = grade(e, n)
    cemetery.landscape.top_surface(
        ground, pad, lambda x, y: grade(x, y) + 0.038, (140, 127, 111), cell=0.36
    )
    face = box(e - dx, n - dy, e + dx, n + dy)

    def top(x, _):
        return z + low + (x - e + dx) * (high - low) / (2 * dx)

    base = min(grade(x, y) for x, y in face.exterior.coords) - 0.022
    parts.append(
        cemetery.geometry.shell(face, base, top, (179, 177, 164), (139, 133, 119))
    )
    for index, line in enumerate(row["lines"]):

        def point(u, v):
            x = e + 0.15 - index * 0.085 + v
            return x, n - u, top(x, n - u) + 0.0015

        cemetery.text_strokes(
            parts,
            line,
            point,
            min(0.032, (2 * dy - 0.09) / (len(line) * 1.23)),
            0.031,
            (66, 64, 55),
        )
    return pad, face


def gar_plot(spec, ground, grade):
    footing = box(-433.72, -467.3276, -431.08, -464.8724)
    curb_axis = LineString(spec["west_curb_enu_m"])
    curb = curb_axis.buffer(0.076, cap_style="flat")
    pavement = unary_union([Polygon(ring) for ring in spec["pavement_rings_enu_m"]])
    pavement = pavement.difference(footing.buffer(0.015, join_style="mitre"))
    cemetery.landscape.top_surface(
        ground, pavement, lambda e, n: grade(e, n) + 0.032, (165, 160, 144), cell=0.58
    )

    joints = []
    e0, n0, e1, n1 = pavement.bounds
    # Cut narrow seams into the footprint so they stop at the paving edges.
    for e in np.arange(e0 + 1.26, e1, 1.41):
        seam = pavement.intersection(box(e - 0.009, n0, e + 0.009, n1))
        cemetery.landscape.top_surface(
            joints, seam, lambda x, y: grade(x, y) + 0.046, (123, 118, 104), cell=0.42
        )

    stones = draped_plot_curb(curb_axis, grade, 0.076, 0.082, (139, 137, 122))
    footprints = [upright_headstone(stones, row, grade) for row in spec["headstones"]]
    tablet = []
    pad, plaque = gar_tablet(tablet, ground, spec["plaque"], grade)
    for i, mark in enumerate(footprints):
        assert not mark.intersects(pavement.union(curb).union(pad).union(footing))
        assert all(mark.distance(other) > 0.02 for other in footprints[:i])
    assert not pad.intersects(pavement.union(footing))
    extent = unary_union([curb, pavement, pad, *footprints])
    return stones, tablet, joints, extent, [plaque, *footprints], pavement


def g370_monument(stones, text, row, grade):
    e, n = row["position_enu_m"]
    width, depth = row["body_size_m"]
    footing_e, footing_n = row["footing_size_m"]
    z = grade(e, n)
    footing = box(
        e - footing_e / 2, n - footing_n / 2, e + footing_e / 2, n + footing_n / 2
    )
    low = min(grade(*p) for p in footing.exterior.coords) - 0.07
    shaft_base = z + row["pedestal_height_m"]
    cemetery.flat_box(
        stones, e, n, footing_e, footing_n, low, shaft_base, (126, 121, 104)
    )
    _, add, _, _, point, slab = cemetery.fairmount.chapter.setup_face(
        stones, (e, n - width / 2), (e, n + width / 2)
    )
    height = z + row["height_m"] - shaft_base
    crest = row["crown_profile"]
    crown = [(width * u, shaft_base + height * h) for u, h in crest]
    assert crest[0][0] == 1 and crest[-1][0] == 0
    body = (123, 127, 123)
    slab(
        Polygon([(0, shaft_base), (width, shaft_base), *crown]),
        -depth / 2,
        depth / 2,
        body,
    )
    add(
        -0.018,
        width + 0.018,
        -depth / 2 - 0.018,
        depth / 2 + 0.017,
        shaft_base,
        shaft_base + 0.04,
        (108, 112, 107),
    )
    for panel in row["inscriptions"]:
        center = width * panel["center_fraction"]
        line_z = shaft_base + height * panel["baseline_fraction"]
        for word in panel["lines"]:
            cap = panel["size_m"]
            glyph = min(cap * 0.56, width * panel["span_fraction"] / (1.23 * len(word)))
            cemetery.text_strokes(
                text,
                word,
                lambda u, v: point(center + u, depth / 2 + 0.0018, line_z + v),
                glyph,
                cap,
                (80, 87, 86),
            )
            line_z -= cap * 1.39

    if row["id"] == "renninger":
        for off in (0.18, 0.82):
            u = width * off
            root = [
                (u + dx * width, shaft_base + height * rise)
                for dx, rise in (
                    (-0.13, 0.83),
                    (-0.065, 0.91),
                    (0.005, 0.91),
                    (0.06, 0.87),
                )
            ]
            for a, b in zip(root[:-1], root[1:], strict=True):
                cemetery.beam(
                    text,
                    point(a[0], depth / 2 + 0.002, a[1]),
                    point(b[0], depth / 2 + 0.002, b[1]),
                    0.0042,
                    (102, 107, 100),
                )
        for h in (0.061, 0.192):
            cemetery.beam(
                text,
                point(0.025, depth / 2 + 0.002, shaft_base + h),
                point(width - 0.025, depth / 2 + 0.002, shaft_base + h),
                0.0038,
                (92, 99, 94),
            )
        # The seamed north edge carries the older engraved military citation.
        side_x = e + depth / 2
        side_n = n + width / 2 + 0.0019
        for index, line in enumerate(row["north_side_lines"]):
            baseline = shaft_base + 0.38 - 0.038 * index
            cemetery.text_strokes(
                text,
                line,
                lambda u, v: (e - u, side_n, baseline + v),
                min(0.015, (depth - 0.034) / (len(line) * 1.23)),
                0.026,
                (78, 87, 85),
            )
        star_center = (side_x - depth / 2, side_n, shaft_base + 0.56)
        medal_outline(
            text,
            lambda u, v: (star_center[0] + u, star_center[1], star_center[2] + v),
            0.053,
            (85, 92, 87),
        )
    if row["id"] == "gossett":
        # The inscription photograph shows an urn and sprays between the two panels.
        for line in (
            [
                (-0.053, 0.23),
                (0.053, 0.23),
                (0.042, 0.28),
                (-0.042, 0.28),
                (-0.053, 0.23),
            ],
            [(-0.042, 0.28), (-0.049, 0.36), (0.049, 0.36), (0.042, 0.28)],
            [(0, 0.36), (-0.008, 0.53), (-0.057, 0.65), (-0.063, 0.80)],
            [(0, 0.43), (0.026, 0.54), (0.058, 0.60), (0.076, 0.72)],
        ):
            path = [
                point(width / 2 + x, depth / 2 + 0.002, shaft_base + h * height)
                for x, h in line
            ]
            for a, b in zip(path[:-1], path[1:], strict=True):
                cemetery.beam(text, a, b, 0.004, (90, 96, 92))
    return footing


def medal_outline(parts, point, radius, color):
    for edges, scale, step in ((10, 1.0, 0.46), (14, 0.46, 1.0)):
        positions = []
        for i in range(edges):
            theta = -np.pi / 2 + i * 2 * np.pi / edges
            ring = radius * scale * (1 if i % 2 == 0 else step)
            positions.append(point(ring * np.cos(theta), ring * np.sin(theta)))
        for a, b in zip(positions, [*positions[1:], positions[0]], strict=True):
            cemetery.beam(parts, a, b, radius * 0.09, color)


def g370_bronze(parts, letters, row, grade):
    e, n = row["position_enu_m"]
    depth, width = row["size_east_north_m"]
    z = grade(e, n)
    panel = box(e - depth / 2, n - width / 2, e + depth / 2, n + width / 2)
    pad = panel.buffer(row["footing_margin_m"], join_style="mitre")
    pad_top = z + row["footing_exposure_m"]
    foundation = min(grade(*p) for p in pad.exterior.coords) - 0.045
    parts.append(cemetery.landscape.cap(pad, foundation, pad_top, (129, 124, 109)))
    top = pad_top + row["bronze_thickness_m"]
    parts.append(cemetery.landscape.cap(panel, pad_top, top, (79, 77, 64)))
    gold = (181, 152, 93)
    border = panel.buffer(-0.009, join_style="mitre").boundary
    for a, b in zip(border.coords[:-1], border.coords[1:], strict=True):
        cemetery.beam(letters, (*a, top + 0.0021), (*b, top + 0.0021), 0.004, gold)
    # The plaque is read from the east, with the top of the inscription toward the west.
    for line, offset, cap in row["inscriptions"]:
        cemetery.text_strokes(
            letters,
            line,
            lambda u, v: (e - offset - v, n + u, top + 0.002),
            min(cap * 0.61, (width - 0.066) / (len(line) * 1.23)),
            cap,
            gold,
        )
    medal_outline(
        letters, lambda u, v: (e - 0.113 - v, n + u, top + 0.0027), 0.024, gold
    )
    return pad


def g370_guide(parts, row, grade):
    e, n = row["position_enu_m"]
    z = grade(e, n)
    cemetery.cylinder_between(
        parts,
        (e, n, z - 0.075),
        (e - 0.034, n, z + 0.21),
        0.012,
        (106, 110, 104),
        sides=6,
    )
    shape = box(e - 0.096, n - 0.102, e + 0.060, n + 0.102)

    def top(x, _):
        return z + 0.215 - (x - e) * 0.59

    parts.append(
        cemetery.geometry.shell(shape, z + 0.165, top, (150, 172, 184), (92, 109, 112))
    )
    white = shape.buffer(-0.011, join_style="mitre")
    parts.append(
        cemetery.geometry.shell(
            white,
            z + 0.166,
            lambda x, y: top(x, y) + 0.004,
            (210, 217, 209),
            (194, 208, 213),
        )
    )
    for i, w in enumerate((0.135, 0.10, 0.118, 0.122, 0.087)):
        edge_x = e - 0.061 + i * 0.024
        cemetery.beam(
            parts,
            (edge_x, n - w / 2, top(edge_x, n) + 0.005),
            (edge_x, n + w / 2, top(edge_x, n) + 0.005),
            0.0023,
            (78, 100, 123),
        )
    return shape


def keeney_tour_plaque(parts, row, grade):
    e, n = row["position_enu_m"]
    depth, width = row["size_east_north_m"]
    plate = box(e - depth / 2, n - width / 2, e + depth / 2, n + width / 2)
    base = plate.buffer(0.012, join_style="mitre")
    seat = grade(e, n) + 0.064
    bottom = min(grade(*p) for p in base.exterior.coords) - 0.03
    top = seat + 0.018
    parts.append(cemetery.landscape.cap(base, bottom, seat, (108, 104, 89)))
    parts.append(cemetery.landscape.cap(plate, seat, top, (87, 123, 119)))
    for margin, thickness, color in (
        (0.009, 0.009, (74, 104, 99)),
        (0.022, 0.004, (129, 151, 137)),
    ):
        rim = plate.buffer(-margin, join_style="mitre").exterior
        for a, b in zip(rim.coords[:-1], rim.coords[1:], strict=True):
            cemetery.beam(parts, (*a, top + 0.002), (*b, top + 0.002), thickness, color)
    for line, offset, cap in row["inscriptions"]:
        cemetery.text_strokes(
            parts,
            line,
            lambda u, v: (e + offset + v, n - u, top + 0.002),
            min(cap * 0.57, (width - 0.07) / (len(line) * 1.23)),
            cap,
            (157, 174, 156),
        )
    return base


def granite_tour_tablet(parts, row, grade):
    e, n = row["position_enu_m"]
    depth, width = row["size_east_north_m"]
    side = 1 if row["faces"] == "east" else -1
    z = grade(e, n)
    lowered, raised = row["edge_heights_m"]
    crown = row["crown_m"]
    base_depth, base_width, ledge = row["footing_m"]
    footing = box(
        e - base_depth / 2, n - base_width / 2, e + base_depth / 2, n + base_width / 2
    )
    bottom = min(grade(*p) for p in footing.exterior.coords) - 0.042
    if ledge:
        parts.append(cemetery.landscape.cap(footing, bottom, z + ledge, (107, 107, 96)))
        bottom = z + ledge

    def top(x, y):
        rise = (raised - lowered) * (0.5 - side * (x - e) / depth)
        return z + lowered + rise + crown * (1 - ((y - n) / (width / 2)) ** 2)

    rings = []
    front, back = e + side * depth / 2, e - side * depth / 2
    for north in np.linspace(n - width / 2, n + width / 2, 7):
        rings.append(
            [
                (front, bottom, -north),
                (back, bottom, -north),
                (back, top(back, north), -north),
                (front, top(front, north), -north),
            ]
        )
    cemetery.marble_loft(parts, rings, tuple(row["stone_rgb"]))

    def face(u, h, offset):
        x, y = e - side * (offset + h), n + side * u
        return x, y, top(x, y) + 0.003

    ink = tuple(row["lettering_rgb"])
    for text, offset, cap in row["inscriptions"]:
        cemetery.text_strokes(
            parts,
            text,
            lambda u, h: face(u, h, offset),
            min(cap * 0.59, (width - 0.04) / (1.23 * len(text))),
            cap,
            ink,
        )
    if text := row.get("front_inscription"):
        cemetery.text_strokes(
            parts,
            text,
            lambda u, h: (front + 0.002 * side, n + u * side, z + ledge + 0.024 + h),
            0.024,
            0.043,
            ink,
        )
    return footing


def upright_tour_marker(parts, row, grade):
    e, n = row["position_enu_m"]
    width, depth = row["width_and_depth_m"]
    direction = 1 if row["faces"] == "east" else -1
    _, _, _, _, point, slab = cemetery.fairmount.chapter.setup_face(
        parts, (e, n - direction * width / 2), (e, n + direction * width / 2)
    )
    base_e, base_n, _ = row["base_tiers"][-1]
    footing = box(e - base_e / 2, n - base_n / 2, e + base_e / 2, n + base_n / 2)
    z = grade(e, n)
    low = min(grade(*p) for p in footing.exterior.coords) - 0.065
    tiers = row["base_tiers"]
    for tier_e, tier_n, height in reversed(tiers):
        top = z + height
        if height > 0:
            cemetery.flat_box(parts, e, n, tier_e, tier_n, low, top, (144, 146, 133))
        low = top
    color = tuple(row["stone_rgb"])
    crown = [(u * width, z + h) for u, h in row["crown_profile_m"]]
    bottom = z + tiers[0][2] if tiers[0][2] > 0 else z - 0.065
    if neck := row.get("crown_neck_m"):
        low, high, inset = neck
        assert bottom < z + low < z + high < min(h for _, h in crown)
        assert 0 < inset < min(width, depth) / 2
        slab(box(0, bottom, width, z + low), -depth / 2, depth / 2, color)
        slab(
            box(inset, z + low, width - inset, z + high),
            -depth / 2 + inset,
            depth / 2 - inset,
            color,
        )
        bottom = z + high
    slab(Polygon([(0, bottom), (width, bottom), *crown]), -depth / 2, depth / 2, color)
    face = depth / 2
    if panel := row.get("letter_panel"):
        outline = Polygon([(u * width, z + h) for u, h in panel["outline"]])
        slab(outline, face, face + 0.003, tuple(panel["stone_rgb"]))
        face += 0.003
    ink = tuple(row["lettering_rgb"])
    for line, height, cap in row["inscriptions"]:
        cemetery.text_strokes(
            parts,
            line,
            lambda u, v: point(width / 2 + u, face + 0.002, z + height + v),
            min(cap * 0.58, (width - 0.034) / (len(line) * 1.23)),
            cap,
            ink,
        )
    if arc := row.get("letter_arc"):
        title, elevation, radius, span, cap = arc
        for letter, angle in zip(
            title, np.linspace(-span / 2, span / 2, len(title)), strict=True
        ):
            c, s = cos(radians(angle)), sin(radians(angle))
            cemetery.text_strokes(
                parts,
                letter,
                lambda u, v: point(
                    width / 2 + u * c + (radius + v) * s,
                    face + 0.002,
                    z + elevation - u * s + (radius + v) * c,
                ),
                cap * 0.56,
                cap,
                ink,
            )
    relief = row["face_relief_m"]
    for line in relief:
        coords = [point(width / 2 + u, face + 0.0018, z + h) for u, h in line]
        for a, b in zip(coords[:-1], coords[1:], strict=True):
            cemetery.beam(parts, a, b, 0.004, ink)
    if emblem := row.get("oval_emblem_m"):
        height, radius = emblem
        oval = scale_plan(
            Point(width / 2, z + height).buffer(radius, quad_segs=12), yfact=1.16
        )
        slab(oval, face, face + 0.003, (101, 99, 66))
        slab(
            oval.difference(oval.buffer(-0.007)),
            face + 0.003,
            face + 0.005,
            (147, 135, 77),
        )
        medal_outline(
            parts,
            lambda u, h: point(width / 2 + u, face + 0.005, z + height + h),
            radius * 0.75,
            (132, 121, 71),
        )
    if plinth := row.get("plinth_inscription"):
        line, height, cap = plinth
        cemetery.text_strokes(
            parts,
            line,
            lambda u, v: point(width / 2 + u, tiers[0][0] / 2 + 0.002, z + height + v),
            cap * 0.64,
            cap,
            ink,
        )
    return footing


def zumwalt_tour_plot(parts, row, grade, field):
    curb = LineString(row["curb_enu_m"])
    cemetery.plot_curb(parts, field, curb, (145, 140, 125), elevation=grade)
    shapes = [curb.buffer(0.105, cap_style="flat")]
    tall_footings = []
    for stone in row["stones"]:
        e, n = stone["position_enu_m"]
        color = tuple(stone["stone_rgb"])
        width, depth, _ = stone["tiers"][0]
        footing = box(e - width / 2, n - depth / 2, e + width / 2, n + depth / 2)
        z = grade(e, n)
        bottom = min(grade(*p) for p in footing.exterior.coords) - 0.055
        for width, depth, height in stone["tiers"]:
            cemetery.flat_box(parts, e, n, width, depth, bottom, z + height, color)
            bottom = z + height
        if cap := stone.get("tapered_cap"):
            width, depth, height, top_width, top_depth = cap
            lower = box(e - width / 2, n - depth / 2, e + width / 2, n + depth / 2)
            upper = box(
                e - top_width / 2,
                n - top_depth / 2,
                e + top_width / 2,
                n + top_depth / 2,
            )
            cemetery.marble_loft(
                parts,
                [
                    [(x, level, -y) for x, y in footprint.exterior.coords[:-1]]
                    for footprint, level in ((lower, bottom), (upper, z + height))
                ],
                color,
            )
        shapes.append(footing)
        if stone.get("collision"):
            tall_footings.append(footing)
    return unary_union(shapes), tall_footings


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--stage", type=Path, required=True)
    parser.add_argument("--audit", type=Path, required=True)
    args = parser.parse_args()
    metadata = cemetery.root / "data/metadata"
    scene = cemetery.scene
    spec = cemetery.read(metadata / "pioneer-cemetery-inner-grid.json")
    base = cemetery.read(metadata / f"{cemetery.PACKAGE}.json")
    descriptor_path = scene / cemetery.PACKAGE / "site.json"
    parent = cemetery.read(descriptor_path)
    manifest = cemetery.read(scene / "manifest.json")
    field_path = scene / manifest["heightfield_url"]
    pins = spec["pinned_sources"]
    tour = spec["kincaid_dorris_tour"]
    replacements = {
        row["id"]: row["position_enu_m"] for row in tour["kincaid"]["replaces"]
    }
    tour_markers = spec["supplementary_tour_markers"]["markers"]
    restored_markers = spec.get("restored_plot_markers", [])
    additional_markers = [*tour_markers, *restored_markers]
    replacements.update(
        (row["replaces"]["id"], row["replaces"]["position_enu_m"])
        for row in additional_markers
        if "replaces" in row
    )
    assert {
        row["id"]: row["position_enu_m"]
        for row in spec["markers"]
        if row["id"] in replacements
    } == replacements
    assert cemetery.pin(descriptor_path) == spec["cemetery_descriptor_sha256"]
    assert cemetery.pin(scene / parent["url"]) == parent["sha256"]
    assert cemetery.pin(field_path) == pins["heightfield"]
    assert parent["source_presentation_sha256"] == pins["presentation"]
    assert manifest["model"]["sha256"] == pins["campus"]
    field = cemetery.read(field_path)
    navigation = scene / "navigation.json"
    assert cemetery.pin(navigation) == pins["navigation"]

    detail, ground, plants = [], [], []
    parcel = Polygon(base["parcel"]["outline_enu_m"])
    main_paths = unary_union(cemetery.named_path_footprints(base))
    stems = tree_bases(base, metadata, spec["source_context_tree_metadata_sha256"])
    prior_sections = (base, base["perimeter_refinement"], base["northwest_refinement"])
    old_edges = unary_union(
        [
            footprint(row)
            for section in prior_sections
            for row in section["grave_plot_edges"]
        ]
    )
    base_marker_rows = [
        row for section in prior_sections for row in section["marker_estimates"]
    ]
    old_markers = [
        Point(row["position_enu_m"])
        for row in base_marker_rows
        if not row.get("superseded_by")
    ]
    curbs = []
    for row in spec["curbs"]:
        line = LineString(row["points_enu_m"])
        shape = footprint(row)
        assert parcel.covers(shape) and main_paths.distance(shape) > 0.8, row["id"]
        assert all(shape.distance(o) > 0.22 for o in [old_edges, *curbs]), row["id"]
        assert all(shape.distance(o) > 0.38 for o in old_markers), row["id"]
        assert stems.distance(shape) > 0.07, row["id"]
        curbs.append(shape)
        cemetery.plot_curb(detail, field, line, (153, 146, 130))
    all_edges = unary_union([old_edges, *curbs])
    available = unary_union(
        [
            strip(base["northwest_refinement"]["short_grass_track"]),
            *(strip(row) for row in base["inner_alleys"]),
        ]
    )
    tracks = []
    for row in spec["tracks"]:
        trace = strip(row).difference(available)
        assert parcel.covers(trace) and main_paths.distance(trace) > 0.65, row["id"]
        assert all_edges.distance(trace) > 0.18, row["id"]
        assert stems.distance(trace) > 0.07, row["id"]
        cemetery.drape(ground, field, trace, (152, 154, 112), 0.079, 0.84)
        tracks.append(trace)
    trails = unary_union(tracks)

    obstacles, centers = [], list(old_markers)
    for i, row in enumerate(spec["markers"]):
        if row["id"] in replacements:
            continue
        e, n = row["position_enu_m"]
        center = Point(e, n)
        width = row["width_m"] * 0.58
        depth = max(row["depth_m"] * 0.55, row["width_m"] * 0.5)
        # The model base is wider east–west, and the upright slab spans north–south.
        bounds = box(e - width, n - depth, e + width, n + depth)
        assert parcel.covers(bounds) and main_paths.distance(bounds) > 0.6, row["id"]
        assert all(center.distance(o) > 0.82 for o in centers), row["id"]
        assert all_edges.distance(bounds) > 0.002 and trails.distance(bounds) > 0.21, (
            row["id"]
        )
        assert stems.distance(bounds) > 0.07, row["id"]
        cemetery.marker(detail, field, row, len(base_marker_rows) + i)
        centers.append(center)
        if row["height_m"] >= 0.9:
            obstacles.append(bounds.bounds)
    for row in spec["low_shrubs"]:
        center = Point(row["position_enu_m"])
        assert main_paths.distance(center) > 2.0 and trails.distance(center) > 0.7
        assert stems.distance(center) > 1.2
        low_shrub(plants, field, row)

    cover_spec = spec["northeast_ground_cover"]
    cover_outline = Polygon(cover_spec["outline_enu_m"])
    assert parcel.covers(cover_outline)
    foundation = scene / "landcover-l2/ground.glb"
    assert cemetery.pin(foundation) == cover_spec["source_sha256"]
    foundation_mesh = trimesh.load(foundation, force="mesh", process=False)
    cover, cover_area = ground_cover(
        foundation_mesh,
        cover_spec,
        cover_outline.difference(
            main_paths.buffer(0.43).union(available).union(trails)
        ),
        0.031,
    )
    monument_spec = spec["walton_family_memorial"]
    monument, inscription, monument_bounds, monument_grade = walton_memorial(
        monument_spec, cover
    )
    assert parcel.covers(monument_bounds) and main_paths.distance(monument_bounds) > 2
    assert all_edges.distance(monument_bounds) > 0.2
    assert all(monument_bounds.distance(center) > 0.65 for center in centers)
    assert stems.distance(monument_bounds) > 0.5
    obstacles.append(monument_bounds.bounds)

    shelton_spec = spec["shelton_mcmurphey_plot"]
    shelton, shelton_letters, basalt, shelton_markers = shelton_plot(
        shelton_spec, field
    )
    shelton_bounds = unary_union([*basalt, *shelton_markers])
    assert parcel.covers(shelton_bounds) and main_paths.distance(shelton_bounds) > 2
    assert (
        available.distance(shelton_bounds) > 0.5
        and trails.distance(shelton_bounds) > 0.5
    )
    assert all_edges.distance(shelton_bounds) > 0.2
    assert all(shelton_bounds.distance(center) > 0.72 for center in centers)
    assert stems.distance(shelton_bounds) > 0.05
    obstacles.extend(shape.bounds for shape in shelton_markers)

    davies_spec = spec["davies_family_plot"]
    davies, davies_letters, davies_bounds, davies_marker = davies_plot(
        davies_spec, field
    )
    assert parcel.covers(davies_bounds) and main_paths.distance(davies_bounds) > 2
    assert (
        available.distance(davies_bounds) > 0.5 and trails.distance(davies_bounds) > 0.5
    )
    assert all_edges.distance(davies_bounds) > 0.2
    assert all(davies_bounds.distance(center) > 0.4 for center in centers)
    assert stems.distance(davies_bounds) > 0.05
    obstacles.append(davies_marker.bounds)

    straub_spec = spec["straub_family_plot"]
    humphrey_spec = spec["humphrey_urn_monument"]
    straub, straub_letters, slabs = straub_plot(straub_spec, field)
    humphrey, urn_base = humphrey_monument(humphrey_spec, field)
    for record, footings in ((straub_spec, slabs), (humphrey_spec, [urn_base])):
        bounds = unary_union(footings)
        assert Polygon(record["outline_enu_m"]).covers(bounds)
        assert parcel.covers(bounds) and main_paths.distance(bounds) > 1
        assert available.distance(bounds) > 0.5 and trails.distance(bounds) > 0.5
        assert all_edges.distance(bounds) > 0.2
        assert all(bounds.distance(center) > 0.4 for center in [*centers, *old_markers])
        assert stems.distance(bounds) > 0.05
        obstacles.extend(shape.bounds for shape in footings)

    severson_spec = spec["severson_lamb_markers"]
    wiscarson_spec = spec["wiscarson_double_column"]
    plot_cover = trimesh.util.concatenate(cover)

    def plot_grade(e, n):
        for mesh in (plot_cover, foundation_mesh):
            hits, _, _ = mesh.ray.intersects_location([(e, 100, -n)], [(0, -1, 0)])
            if len(hits):
                return float(hits[:, 1].max())
        return cemetery.ground_height(field, e, n)

    lambs, lamb_text, severson_curb, lamb_feet, curb_axis = severson_plot(
        severson_spec, plot_grade
    )
    columns, column_text, column_base = wiscarson_marker(wiscarson_spec, plot_grade)
    historic_limits = unary_union([curb_axis.buffer(0.077), *lamb_feet, column_base])
    assert parcel.covers(historic_limits) and main_paths.distance(historic_limits) > 2
    assert (
        trails.distance(historic_limits) > 0.45
        and stems.distance(historic_limits) > 0.7
    )
    assert historic_limits.disjoint(old_edges)
    assert all(historic_limits.distance(c) > 0.24 for c in [*centers, *old_markers])
    obstacles.extend(shape.bounds for shape in [*lamb_feet, column_base])

    griffin_spec = spec["griffin_e170"]
    houston_spec = spec["houston_f359"]
    shaft, shaft_base = griffin_shaft(griffin_spec["shaft"], plot_grade)
    griffin_curbs, griffin_bounds, griffin_length = measured_plot_edges(
        griffin_spec, plot_grade
    )
    griffin_rails, rail_bounds, rail_length, rail_posts = griffin_ironwork(
        griffin_spec["ironwork"], plot_grade
    )
    rail_extent = unary_union(rail_bounds)
    assert griffin_bounds.buffer(0.05).covers(rail_extent)
    assert shaft_base.distance(rail_extent) > 0.8
    houston_curb, houston_bounds, houston_length = measured_plot_edges(
        houston_spec, plot_grade
    )
    assert (
        Polygon(griffin_spec["registered_lot_enu_m"])
        .buffer(0.25)
        .covers(griffin_bounds.union(shaft_base))
    )
    assert (
        Polygon(houston_spec["registered_lot_enu_m"])
        .buffer(0.46)
        .covers(houston_bounds)
    )
    assert shaft_base.distance(griffin_bounds) > 0.8
    fitted_plots = unary_union([griffin_bounds, shaft_base, houston_bounds])
    assert parcel.covers(fitted_plots) and main_paths.distance(fitted_plots) > 0.7
    assert (
        available.distance(fitted_plots) > 0.08 and trails.distance(fitted_plots) > 0.08
    )
    assert (
        stems.distance(fitted_plots) > 0.05 and all_edges.distance(fitted_plots) > 0.08
    )
    assert all(fitted_plots.distance(c) > 0.24 for c in [*centers, *old_markers])
    obstacles.append(shaft_base.bounds)

    bonnett_spec = spec["bonnett_c225"]
    zinc, zinc_letters, zinc_footing = bonnett_monument(bonnett_spec, plot_grade)
    assert Polygon(bonnett_spec["historic_lot_enu_m"]).buffer(0.3).covers(zinc_footing)
    assert parcel.covers(zinc_footing) and main_paths.distance(zinc_footing) > 0.8
    assert (
        available.distance(zinc_footing) > 0.12 and trails.distance(zinc_footing) > 0.12
    )
    assert (
        stems.distance(zinc_footing) > 0.07 and all_edges.distance(zinc_footing) > 0.1
    )
    assert all(zinc_footing.distance(c) > 0.24 for c in [*centers, *old_markers])
    obstacles.append(zinc_footing.bounds)

    kincaid, kincaid_text, kincaid_footing, tablets = kincaid_markers(
        tour["kincaid"], plot_grade
    )
    dorris, dorris_text, dorris_footing = dorris_tablet(tour["dorris"], plot_grade)
    for entry, shapes in (
        (tour["kincaid"], [kincaid_footing, *tablets]),
        (tour["dorris"], [dorris_footing]),
    ):
        bounds = unary_union(shapes)
        assert Polygon(entry["plat_enu_m"]).buffer(0.75).covers(bounds), entry["lot"]
        assert parcel.covers(bounds) and main_paths.distance(bounds) > 1.0
        assert available.distance(bounds) > 0.08 and trails.distance(bounds) > 0.08
        assert stems.distance(bounds) > 0.08 and all_edges.distance(bounds) > 0.06
        assert all(bounds.distance(c) > 0.22 for c in centers)
    roses = []
    row = tour["kincaid"]["rose"]
    rose_footprint = Point(*row["position_enu_m"]).buffer(row["radius_m"])
    assert parcel.covers(rose_footprint) and main_paths.distance(rose_footprint) > 1.0
    assert stems.distance(rose_footprint) > 0.1
    cemetery.charles_lawson_rose(roses, field, row)
    obstacles.append(kincaid_footing.bounds)

    early = spec["early_cast_zinc_plots"]
    early_zinc, early_letters = [], []
    kitchen = early["kitchen_kompp"]
    shafts = [
        kitchen_or_kompp(early_zinc, early_letters, row, plot_grade)
        for row in kitchen["shafts"]
    ]
    pillows = [
        zinc_pillow(early_zinc, early_letters, row, plot_grade)
        for row in kitchen["pillow_markers"]
    ]
    jennings_spec = early["jennings"]
    jennings = jennings_zinc(early_zinc, early_letters, jennings_spec, plot_grade)
    jennings_pillows, jennings_letters = [], []
    jennings_feet = [
        zinc_pillow(
            jennings_pillows,
            jennings_letters,
            {
                **row,
                "dimensions_m": jennings_spec["pillow_dimensions_m"],
                "glyph_width_m": 0.033,
                "glyph_height_m": 0.050,
                "face_relief_m": row.get("face_relief_m", -0.0035),
            },
            plot_grade,
        )
        for row in jennings_spec["pillow_markers"]
    ]
    for record, shapes in (
        (kitchen, [*shafts, *pillows]),
        (jennings_spec, [jennings, *jennings_feet]),
    ):
        bounds = unary_union(shapes)
        assert Polygon(record["plat_enu_m"]).covers(bounds), record["lot"]
        assert parcel.covers(bounds) and main_paths.distance(bounds) > 1.0, record[
            "lot"
        ]
        assert available.distance(bounds) > 0.12 and trails.distance(bounds) > 0.12, (
            record["lot"]
        )
        assert stems.distance(bounds) > 0.08 and all_edges.distance(bounds) > 0.06, (
            record["lot"]
        )
        assert all(bounds.distance(center) > 0.22 for center in centers), record["lot"]
    early_footings = [*shafts, jennings]
    obstacles.extend(shape.bounds for shape in early_footings)

    walton_spec = spec["walton_east"]
    walton_axis = LineString(walton_spec["grass_centerline_enu_m"])
    walton_outline = walton_axis.buffer(
        walton_spec["cover_width_m"] / 2, cap_style="flat"
    )
    assert parcel.covers(walton_outline)
    protect = unary_union(
        [
            LineString(row["centerline_enu_m"]).buffer(row["width_m"] / 2 + 0.43)
            for row in base["roads"]
            if row["name"] in {"Conger Lane", "Kelley Drive", "Risdon Lane"}
        ]
    )
    source_paving = scene / parent["url"]
    assert cemetery.pin(source_paving) == walton_spec["source_sha256"]
    paving_scene = trimesh.load(source_paving, force="scene", process=False)
    _, paving_id = paving_scene.graph.get(cemetery.GROUND)
    paving_mesh = paving_scene.geometry[paving_id]
    walton_grass, walton_area = ground_cover(
        paving_mesh,
        walton_spec,
        walton_outline.difference(protect),
        0.018,
    )
    west = spec["walton_west_openings"]
    original_walton = next(
        row for row in base["roads"] if row["name"] == "Walton Avenue"
    )
    historical_axis = LineString(original_walton["centerline_enu_m"])
    _, south, _, north = historical_axis.bounds
    west_reaches = [
        historical_axis.intersection(box(east_min, south - 1, east_max, north + 1))
        for east_min, east_max in (row["east_range_m"] for row in west["reaches"])
    ]
    assert all(reach.geom_type == "LineString" for reach in west_reaches)
    west_plan = unary_union(
        [
            reach.buffer(west["cover_width_m"] / 2, cap_style="flat")
            for reach in west_reaches
        ]
    )
    assert parcel.covers(west_plan) and west_plan.disjoint(walton_outline)
    west_grass, west_area = ground_cover(
        paving_mesh, west, west_plan.difference(protect), 0.018
    )

    west_plots = spec["walton_west_plots"]
    plot_paths = unary_union([main_paths, available, trails, west_plan, walton_outline])
    protected = unary_union(
        [plot_paths.buffer(0.6), all_edges.buffer(0.22), stems.buffer(0.07)]
        + [center.buffer(0.82) for center in centers]
        + [box(*bounds).buffer(0.22) for bounds in obstacles]
    )
    west_curb, west_markers = [], []
    west_curb_shapes, west_marker_shapes = [], []
    for row in west_plots["curbs"]:
        shape = footprint(row)
        assert parcel.covers(shape) and protected.disjoint(shape), row["id"]
        cemetery.plot_curb(
            west_curb, field, LineString(row["points_enu_m"]), (153, 146, 130)
        )
        west_curb_shapes.append(shape)
    for index, row in enumerate(west_plots["markers"]):
        e, n = row["position_enu_m"]
        half_e = 0.58 * row["width_m"]
        half_n = max(0.55 * row["depth_m"], 0.5 * row["width_m"])
        shape = box(e - half_e, n - half_n, e + half_e, n + half_n)
        assert parcel.covers(shape) and protected.disjoint(shape), row["id"]
        assert all(
            shape.distance(other) > 0.08
            for other in [*west_curb_shapes, *west_marker_shapes]
        ), row["id"]
        assert row["height_m"] < 0.9, row["id"]
        cemetery.marker(west_markers, field, row, index)
        west_marker_shapes.append(shape)
    west_stonework = unary_union([*west_curb_shapes, *west_marker_shapes])

    gar_source = metadata / "pioneer-gar-plot-landscape.json"
    gar = cemetery.read(gar_source)
    gar_stones, gar_plaque, gar_joints, gar_extent, gar_boxes, gar_paving = gar_plot(
        gar, ground, plot_grade
    )
    assert parcel.covers(gar_extent) and main_paths.distance(gar_extent) > 0.6
    gar_solid = unary_union(gar_boxes)
    assert stems.distance(gar_solid) > 0.07
    assert min(gar_solid.distance(marker) for marker in centers) > 0.65
    assert all(gar_solid.distance(box(*bounds)) > 0.1 for bounds in obstacles)
    obstacles.extend(shape.bounds for shape in gar_boxes)

    veterans = spec["spanish_american_war_e171"]
    lot = Polygon(veterans["plat_enu_m"])
    veteran_stones, veteran_tablets = [], []
    upright_shapes = [
        upright_headstone(veteran_stones, row, plot_grade)
        for row in veterans["uprights"]
    ]
    tablet_shapes = [
        low_grave_tablet(veteran_tablets, row, plot_grade)
        for row in veterans["tablets"]
    ]
    veteran_shapes = upright_shapes + tablet_shapes
    for shape in veteran_shapes:
        assert lot.covers(shape) and protected.disjoint(shape)
        assert all(
            shape.distance(other) >= 0.05
            for other in veteran_shapes
            if other is not shape
        )
    veteran_extent = unary_union(veteran_shapes)
    obstacles.extend(shape.bounds for shape in upright_shapes)

    g370 = spec["renninger_g370"]
    g370_lot = Polygon(g370["plat_enu_m"])
    g370_stone, g370_text, g370_plaque, g370_letters, g370_sign, g370_plants = (
        [],
        [],
        [],
        [],
        [],
        [],
    )
    g370_feet = [
        g370_monument(g370_stone, g370_text, row, plot_grade)
        for row in g370["monuments"]
    ]
    g370_pad = g370_bronze(g370_plaque, g370_letters, g370["bronze_tablet"], plot_grade)
    g370_guide_pad = g370_guide(g370_sign, g370["guide"], plot_grade)
    g370_curb_axis = LineString(g370["visible_curb_enu_m"])
    g370_curb = draped_plot_curb(
        g370_curb_axis, plot_grade, 0.058, 0.076, (145, 135, 109)
    )
    g370_curb_shape = g370_curb_axis.buffer(0.058, cap_style="flat")
    rose = g370["rose"]
    rose_shape = Point(*rose["position_enu_m"]).buffer(rose["radius_m"] + 0.28)
    cemetery.ruffled_heritage_rose(g370_plants, rose, plot_grade)
    mulch = []
    soil = scale_plan(
        Point(*rose["position_enu_m"]).buffer(0.46, quad_segs=8), xfact=0.8
    )
    # The rendered campus lawn sits above the foundation used for plot grades.
    cemetery.landscape.top_surface(
        mulch, soil, lambda x, y: plot_grade(x, y) + 0.034, (137, 112, 87), cell=0.21
    )
    new_solids = [*g370_feet, g370_pad, g370_guide_pad, g370_curb_shape]
    g370_extent = unary_union([*new_solids, rose_shape])
    assert g370_lot.buffer(0.15).covers(unary_union(new_solids))
    assert g370_lot.buffer(0.84).covers(rose_shape) and parcel.covers(g370_extent)
    assert plot_paths.distance(g370_extent) > 1.0 and stems.distance(g370_extent) > 0.08
    assert (
        old_edges.distance(g370_extent) > 0.06
        and all_edges.distance(g370_extent) > 0.06
    )
    assert all(g370_extent.distance(center) > 0.25 for center in centers)
    assert all(g370_extent.distance(box(*bounds)) > 0.1 for bounds in obstacles)
    for i, shape in enumerate(new_solids):
        assert all(shape.distance(other) > 0.04 for other in new_solids[:i])
    assert all(
        rose_shape.distance(other) > 0.03
        for other in [*g370_feet, g370_pad, g370_guide_pad]
    )
    # The model adds thin collisions only along the two fitted iron runs.
    obstacles.extend(shape.bounds for shape in rail_bounds)
    obstacles.extend(shape.bounds for shape in g370_feet)

    reviewed_meshes, reviewed_checks = [], {}
    for row in additional_markers:
        parts = []
        if row["kind"] == "flat":
            shape = keeney_tour_plaque(parts, row, plot_grade)
            collisions = []
        elif row["kind"] == "plot":
            shape, collisions = zumwalt_tour_plot(parts, row, plot_grade, field)
        elif row["kind"] == "granite-tablet":
            shape = granite_tour_tablet(parts, row, plot_grade)
            collisions = []
        else:
            assert row["kind"] == "upright", row["id"]
            shape = upright_tour_marker(parts, row, plot_grade)
            collisions = [shape]
        path_gap, tree_gap = plot_paths.distance(shape), stems.distance(shape)
        assert Polygon(row["plat_enu_m"]).covers(shape) and parcel.covers(shape), row[
            "id"
        ]
        assert path_gap > 0.36 and tree_gap > 0.08, (row["id"], path_gap, tree_gap)
        assert min(shape.distance(box(*bounds)) for bounds in obstacles) > 0.08, row[
            "id"
        ]
        obstacles.extend(footing.bounds for footing in collisions)
        reviewed_meshes.append((row["id"], parts, "landscape-detail"))
        reviewed_checks[row["id"]] = {
            "footprint_enu_m": shape.bounds,
            "nearest_path_m": round(path_gap, 3),
            "nearest_stem_m": round(tree_gap, 3),
        }

    links = spec["gravel_way_links"]
    walkable = {**links, "bounds_enu_m": [*links["bounds_enu_m"], gar_paving.bounds]}
    original = cemetery.read(navigation)["nodes_enu_m"]
    parent_nodes = [
        p
        for branch in parent["walkable_ground"]["paths"]
        for p in branch["points_enu_m"]
    ]
    obstacles_union = unary_union([box(*bounds) for bounds in obstacles])
    route_lengths = cemetery.branch_lengths(
        [*original, *parent_nodes],
        links["paths"],
        main_paths,
        obstacles_union,
    )
    for route in links["paths"]:
        end = [route["end_enu_m"]] if "end_enu_m" in route else []
        line = LineString([route["anchor_enu_m"], *route["points_enu_m"], *end])
        assert main_paths.buffer(0.13).covers(line), line.wkt

    args.stage.mkdir(parents=True, exist_ok=True)
    asset, descriptor = (args.stage / file for file in ("site.glb", "site.json"))
    faces = cemetery.export(
        asset,
        (GROUND, ground, "landscape-surface"),
        (DETAIL, detail, "landscape-detail"),
        (PLANTS, plants, "landscape-vegetation"),
        (NORTHEAST_COVER, cover, "landscape-surface"),
        (WALTON_GRASS, walton_grass, "landscape-surface"),
        (WALTON_WEST_GRASS, west_grass, "landscape-surface"),
        (WALTON_WEST_MARKERS, west_markers, "landscape-detail"),
        (WALTON_WEST_CURB, west_curb, "landscape-detail"),
        (WALTON_MEMORIAL, monument, "landscape-detail"),
        (WALTON_INSCRIPTION, inscription, "landscape-detail"),
        (SHELTON_STONE, shelton, "landscape-detail"),
        (SHELTON_INSCRIPTION, shelton_letters, "landscape-detail"),
        (DAVIES_DETAIL, davies, "landscape-detail"),
        (DAVIES_INSCRIPTION, davies_letters, "landscape-detail"),
        (STRAUB_DETAIL, straub, "landscape-detail"),
        (STRAUB_INSCRIPTION, straub_letters, "landscape-detail"),
        (HUMPHREY_MONUMENT, humphrey, "landscape-detail"),
        (SEVERSON_MARKERS, lambs, "landscape-detail"),
        (SEVERSON_CURB, severson_curb, "landscape-detail"),
        (WISCARSON_MARKER, columns, "landscape-detail"),
        (NORTH_INSCRIPTIONS, [*lamb_text, *column_text], "landscape-detail"),
        (GRIFFIN_SHAFT, shaft, "landscape-detail"),
        (GRIFFIN_CURBS, griffin_curbs, "landscape-detail"),
        (GRIFFIN_RAILS, griffin_rails, "landscape-detail"),
        (HOUSTON_CURB, houston_curb, "landscape-detail"),
        (BONNETT_MONUMENT, zinc, "landscape-detail"),
        (BONNETT_INSCRIPTIONS, zinc_letters, "landscape-detail"),
        (KINCAID_MARKERS, kincaid, "landscape-detail"),
        (KINCAID_ROSE, roses, "landscape-vegetation"),
        (DORRIS_MARKER, dorris, "landscape-detail"),
        (TOUR_INSCRIPTIONS, [*kincaid_text, *dorris_text], "landscape-detail"),
        (EARLY_ZINC, early_zinc, "landscape-detail"),
        (EARLY_ZINC_TEXT, early_letters, "landscape-detail"),
        (JENNINGS_PILLOWS, jennings_pillows, "landscape-detail"),
        (JENNINGS_PILLOW_TEXT, jennings_letters, "landscape-detail"),
        (GAR_STONES, gar_stones, "landscape-detail"),
        (GAR_TABLET, gar_plaque, "landscape-detail"),
        (GAR_JOINTS, gar_joints, "landscape-surface"),
        (VETERANS_E171_STONES, veteran_stones, "landscape-detail"),
        (VETERANS_E171_TABLETS, veteran_tablets, "landscape-detail"),
        (G370_MONUMENTS, g370_stone, "landscape-detail"),
        (G370_INSCRIPTIONS, g370_text, "landscape-detail"),
        (G370_PLAQUE, [*g370_plaque, *g370_letters], "landscape-detail"),
        (G370_EDGING, g370_curb, "landscape-detail"),
        (G370_GUIDE, g370_sign, "landscape-detail"),
        (G370_ROSE, g370_plants, "landscape-vegetation"),
        (G370_MULCH, mulch, "landscape-surface"),
        *reviewed_meshes,
        surface_layer=GROUND,
    )
    asset_sha = cemetery.pin(asset)
    cemetery.fairmount.write_json(
        descriptor,
        {
            "source_presentation_sha256": pins["presentation"],
            "source_base_model_sha256": pins["campus"],
            "source_heightfield_sha256": pins["heightfield"],
            "source_navigation_sha256": pins["navigation"],
            "prerequisite_site_sha256": spec["cemetery_descriptor_sha256"],
            "url": f"{PACKAGE}/site.glb",
            "ground_node": GROUND,
            "sha256": asset_sha,
            "buildings": [],
            "closed_site_boxes_enu_m": obstacles,
            "walkable_ground": walkable,
        },
        compact=True,
    )
    report = {
        "curb_traces": len(curbs),
        "curb_length_m": round(
            sum(LineString(x["points_enu_m"]).length for x in spec["curbs"]), 2
        ),
        "markers": len(spec["markers"]) - len(replacements),
        "tracks": len(tracks),
        "track_length_m": round(
            sum(LineString(x["centerline_enu_m"]).length for x in spec["tracks"]), 2
        ),
        "track_area_m2": round(sum(track.area for track in tracks), 2),
        "northeast_ground_cover_m2": round(cover_area, 2),
        "walton_east_grass_m2": round(walton_area, 2),
        "walton_west_openings_grass_m2": round(west_area, 2),
        "walton_west_openings_length_m": round(sum(r.length for r in west_reaches), 2),
        "walton_west_markers": len(west_marker_shapes),
        "walton_west_curb_length_m": round(
            sum(LineString(row["points_enu_m"]).length for row in west_plots["curbs"]),
            3,
        ),
        "walton_west_plot_path_clearance_m": round(
            plot_paths.distance(west_stonework), 3
        ),
        "walton_west_plot_stem_clearance_m": round(stems.distance(west_stonework), 3),
        "walton_monument_ground_m": round(monument_grade, 4),
        "walton_monument_clearance_to_gravel_m": round(
            main_paths.distance(monument_bounds), 3
        ),
        "shelton_basalt_sections": len(basalt),
        "shelton_basalt_length_m": round(
            sum(
                section[1]
                for run in shelton_spec["curb_runs"]
                for section in run["sections_m"]
            ),
            2,
        ),
        "shelton_clearance_to_gravel_m": round(main_paths.distance(shelton_bounds), 3),
        "shelton_marker_bounds_enu_m": [shape.bounds for shape in shelton_markers],
        "davies_curb_length_m": round(
            sum(
                LineString(row["ends_enu_m"]).length for row in davies_spec["curb_runs"]
            ),
            2,
        ),
        "davies_clearance_to_gravel_m": round(main_paths.distance(davies_bounds), 3),
        "davies_marker_bounds_enu_m": davies_marker.bounds,
        "straub_slab_area_m2": round(unary_union(slabs[:-1]).area, 3),
        "straub_footing_boxes": [shape.bounds for shape in slabs],
        "humphrey_height_m": humphrey_spec["height_m"],
        "humphrey_base_box": urn_base.bounds,
        "severson_curb_m": round(curb_axis.length, 3),
        "severson_footings": [shape.bounds for shape in lamb_feet],
        "wiscarson_footing": column_base.bounds,
        "griffin_shaft_footing": shaft_base.bounds,
        "griffin_curb_m": round(griffin_length, 3),
        "griffin_rail_length_m": round(rail_length, 3),
        "griffin_post_count": rail_posts,
        "griffin_rail_path_clearance_m": round(main_paths.distance(rail_extent), 3),
        "griffin_rail_stem_clearance_m": round(stems.distance(rail_extent), 3),
        "houston_curb_m": round(houston_length, 3),
        "fitted_plots_gravel_clearance_m": round(main_paths.distance(fitted_plots), 3),
        "fitted_plots_stem_clearance_m": round(stems.distance(fitted_plots), 3),
        "bonnett_footing": zinc_footing.bounds,
        "bonnett_gravel_clearance_m": round(main_paths.distance(zinc_footing), 3),
        "bonnett_stem_clearance_m": round(stems.distance(zinc_footing), 3),
        "kincaid_footing": kincaid_footing.bounds,
        "kincaid_tablets": [shape.bounds for shape in tablets],
        "kincaid_clearance_to_gravel_m": round(main_paths.distance(kincaid_footing), 3),
        "early_zinc_footings": [shape.bounds for shape in early_footings],
        "early_zinc_pillow_footings": [shape.bounds for shape in pillows],
        "jennings_pillow_footings": [shape.bounds for shape in jennings_feet],
        "jennings_pillow_gravel_clearance_m": round(
            main_paths.distance(unary_union(jennings_feet)), 3
        ),
        "early_zinc_clearance_to_gravel_m": round(
            main_paths.distance(unary_union(early_footings)), 3
        ),
        "dorris_footing": dorris_footing.bounds,
        "dorris_clearance_to_gravel_m": round(main_paths.distance(dorris_footing), 3),
        "gar_plot_pavement_m2": round(gar_paving.area, 3),
        "gar_plot_gravel_clearance_m": round(main_paths.distance(gar_extent), 3),
        "gar_plot_tree_stem_clearance_m": round(stems.distance(gar_solid), 3),
        "gar_plot_prior_marker_clearance_m": round(
            min(gar_solid.distance(marker) for marker in centers), 3
        ),
        "gar_plot_headstones": len(gar["headstones"]),
        "gar_plot_metadata_sha256": cemetery.pin(gar_source),
        "e171_uprights": len(upright_shapes),
        "e171_tablets": len(tablet_shapes),
        "e171_clearance_to_paths_m": round(plot_paths.distance(veteran_extent), 3),
        "e171_clearance_to_stems_m": round(stems.distance(veteran_extent), 3),
        "g370_visible_curb_m": round(g370_curb_axis.length, 3),
        "g370_rose_mulch_m2": round(soil.area, 3),
        "g370_clearance_to_path_m": round(plot_paths.distance(g370_extent), 3),
        "g370_footings": [shape.bounds for shape in g370_feet],
        "g370_bronze_footing": g370_pad.bounds,
        "supplementary_tour_markers": {
            row["id"]: reviewed_checks[row["id"]] for row in tour_markers
        },
        "restored_plot_markers": {
            row["id"]: reviewed_checks[row["id"]] for row in restored_markers
        },
        "shrubs": len(spec["low_shrubs"]),
        "collisions": len(obstacles),
        "gravel_link_edges": sum(
            len(route["points_enu_m"]) + ("end_enu_m" in route)
            for route in links["paths"]
        ),
        "gravel_link_lengths_m": route_lengths,
        "faces": faces,
        "asset_sha256": asset_sha,
        "descriptor_sha256": cemetery.pin(descriptor),
    }
    cemetery.fairmount.write_json(args.audit, report)
    print(report)


if __name__ == "__main__":
    main()
