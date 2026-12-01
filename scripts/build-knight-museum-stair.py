# SPDX-License-Identifier: Apache-2.0
"""Fit the curved garden stair and join its two landings to the east garden path."""

import argparse
from importlib import import_module
from pathlib import Path

import numpy as np
from scipy.interpolate import (
    CubicHermiteSpline,
    PchipInterpolator,
    RegularGridInterpolator,
)
from shapely import constrained_delaunay_triangles
from shapely.geometry import LineString, Point, Polygon, box
from shapely.geometry.polygon import orient
from shapely.ops import unary_union
import trimesh

terrace = import_module("build-knight-library-terrace")
paving_corridors = import_module("build-paving-corridors-l2")
understory = import_module("build-understory-l2")
site = terrace.site
PACKAGE = "knight-museum-stair-review"
METADATA = site.root / "data/metadata/knight-museum-stair.json"
SOUTH_METADATA = site.root / "data/metadata/knight-museum-south-walk.json"
GROUND = "knight-museum-stair-terrain"
WALK = "knight-museum-stair-walk"
DETAILS = "knight-museum-stair-stonework"
LOW_RETURN = "knight-museum-north-low-return"
RETAINING = "knight-museum-west-retaining-wall"
LAWN_REMAINDER = "knight-museum-stair-lawn-remainder"
CONCRETE = (167, 159, 144)
NOSING = (176, 167, 153)
STONE = (145, 141, 129)
COPING = (168, 160, 145)


def nose(spec, e, step):
    center, north = spec["crest_enu_m"]
    return (
        north - spec["curvature_per_m"] * (e - center) ** 2 - step * spec["tread_run_m"]
    )


def trace(spec, step, offset=0):
    last = spec["riser_count"] - 1
    west, east = [
        limits[0] + (limits[1] - limits[0]) * step / last
        for limits in (spec["west_easting_range_m"], spec["east_easting_range_m"])
    ]
    return [
        (float(e), nose(spec, float(e), step))
        for e in np.linspace(west + offset, east + offset, 33)
    ]


def outlines(spec):
    flight = spec["flight"]
    noses = [trace(flight, i) for i in range(flight["riser_count"])]
    treads = [Polygon(front + back[::-1]) for front, back in zip(noses, noses[1:])]
    lower = Polygon([*noses[0][::-1], *spec["north_apron_enu_m"]])
    upper = Polygon([*noses[-1], *spec["south_apron_enu_m"]])
    low_return_apron = Polygon(spec["low_return"]["apron_outline_enu_m"])
    assert low_return_apron.is_valid and low_return_apron.intersects(lower)
    assert all(low_return_apron.intersection(tread).area < 1e-8 for tread in treads)
    lower = lower.union(low_return_apron)
    assert lower.geom_type == "Polygon"
    assert all(part.is_valid for part in (lower, upper, *treads))
    return lower, treads, upper, noses


def route_coverage(spec):
    lower, treads, upper, _ = outlines(spec)
    south = south_outlines(site.read(SOUTH_METADATA))
    return unary_union([lower, *treads, upper, south[0], *south[1], south[2]])


def south_toe(spec):
    north, east = np.array(spec["toe_trace_north_east_m"]).T
    return PchipInterpolator(
        north + spec["north_registration_m"], east + spec["east_registration_m"]
    )


def south_pitch(spec, north):
    # East-west spacing widens smoothly as the noses turn past the ends of
    # the flight. Do not turn small variations in the aerial trace into kinks.
    north_turn = np.maximum(0, (north + 218.7) / 3.4)
    south_turn = np.maximum(0, (-north - 220.7) / 2.7)
    return spec["nominal_run_m"] * (1 + 0.52 * north_turn**2 + 0.22 * south_turn**2)


def south_outlines(spec):
    flight = spec["flight"]
    toe = south_toe(flight)
    noses = []
    count = flight["riser_count"]
    for step in range(count):
        fraction = step / (count - 1)
        limits = [
            a + fraction * (b - a)
            for a, b in (flight["south_end_range_m"], flight["north_end_range_m"])
        ]
        n = np.linspace(*limits, 65)
        e = toe(n) - step * south_pitch(flight, n)
        noses.append(list(zip(e.tolist(), n.tolist(), strict=True)))
    treads = [Polygon(a + b[::-1]) for a, b in zip(noses, noses[1:])]
    lower = Polygon([*noses[0], *spec["lower_east_boundary_enu_m"]])
    upper = Polygon([*noses[-1], *spec["upper_west_boundary_enu_m"]])
    assert all(part.is_valid for part in (lower, upper, *treads))
    return lower, treads, upper, noses


def south_paving(parts, spec, north_coverage, north_upper):
    lower, treads, upper, noses = south_outlines(spec)
    flight = spec["flight"]
    toe = south_toe(flight)
    rise = flight["riser_m"]
    count = flight["riser_count"]
    e0, n0 = flight["grade_control_enu_m"]
    grade = flight["lower_grade_m"]
    low, high = [
        PchipInterpolator(*np.array(spec[key]).T)
        for key in (
            "lower_approach_profile_north_up_m",
            "upper_approach_profile_north_up_m",
        )
    ]

    def stair_base(e, n):
        return (
            grade
            + (n - n0) * flight["north_crossfall"]
            + (e - e0) * flight["east_grade"]
        )

    def lower_grade(e, n):
        blend = float(np.clip((n + 204.2) / 2, 0, 1))
        approach = float(low(n)) + 0.01 * (e - e0)
        front = float(np.clip((-n - 214.5) / 3.5, 0, 1))
        value = approach + front * (stair_base(e, n) - approach)
        return value + blend * (north_upper(e, n) - value)

    def upper_grade(e, n):
        terrace = float(high(n)) + 0.003 * (e - e0)
        front = float(np.clip((n + 224) / 2.4, 0, 1))
        return terrace + front * (stair_base(e, n) + count * rise - terrace)

    add_paving(parts, lower.difference(north_coverage), lower_grade, CONCRETE)
    add_paving(parts, upper, upper_grade, CONCRETE)
    for index, shape in enumerate(treads, 1):

        def tread(e, n):
            return stair_base(e, n) + index * rise

        parts.append(site.geometry.shell(orient(shape), 7.2, tread, STONE, NOSING))
    vertices = []
    for (e0_, n0_), (e1, n1) in zip(noses[-1], noses[-1][1:]):
        y0, y1 = upper_grade(e0_, n0_), upper_grade(e1, n1)
        a, b = (e0_, y0 - rise, -n0_), (e1, y1 - rise, -n1)
        c, d = (e0_, y0, -n0_), (e1, y1, -n1)
        vertices.extend((a, d, c, a, b, d))
    parts.append(
        terrace.mesh_with_colors(
            vertices,
            np.arange(len(vertices)).reshape(-1, 3),
            [(*STONE, 255)] * len(vertices),
        )
    )

    def terrain_ceiling(e, n):
        if n >= -202.22 and north_coverage.covers(Point(e, n)):
            return north_upper(e, n)
        if n < flight["south_end_range_m"][0] or upper.covers(Point(e, n)):
            return upper_grade(e, n)
        if n > flight["north_end_range_m"][0] or lower.covers(Point(e, n)):
            return lower_grade(e, n)
        along = (toe(n) - e) / south_pitch(flight, n)
        return stair_base(e, n) + float(np.clip(along + 0.45, 0, count)) * rise

    return unary_union([lower, *treads, upper]), terrain_ceiling


def foot_height(spec, e):
    return (
        spec["lower_grade_m"]
        + (e - spec["grade_control_enu_m"][0]) * spec["crossfall_per_m"]
    )


def paving_levels(spec, field):
    last = spec["riser_count"] - 1
    rise = spec["riser_m"]

    def terrace_grade(e, n):
        return site.ground_height(field, e, n) + terrace.plaza.APRON_LIFT

    def lower(e, n):
        depth = max(0, n - nose(spec, e, 0))
        weight = max(0, 1 - depth / 3.4) * np.clip((e + 496.1) / 4.6, 0, 1)
        original = terrace_grade(e, n)
        return float(original + weight * (foot_height(spec, e) - original))

    def upper(e, n):
        high = foot_height(spec, e) + (last + 1) * rise
        depth = max(0, nose(spec, e, last) - n)
        weight = np.clip((depth - 1.25) / 3.45, 0, 1)
        return float(high + weight * (terrace_grade(e, n) - high))

    return lower, upper


def add_paving(parts, region, height, tint):
    site.landscape.top_surface(parts, region, height, tint, cell=0.24)


def add_treads(parts, shapes, upper, spec):
    # The next landing supplies the last riser's upper surface.
    for index, shape in enumerate(shapes):
        step = index + 1

        def top(e, n):
            return foot_height(spec, e) + step * spec["riser_m"]

        parts.append(site.geometry.shell(orient(shape), 6.4, top, STONE, NOSING))
    last = trace(spec, spec["riser_count"] - 1)
    vertices = []
    for (e0, n0), (e1, n1) in zip(last, last[1:]):
        y0, y1 = upper(e0, n0), upper(e1, n1)
        a, b = (e0, y0 - spec["riser_m"], -n0), (e1, y1 - spec["riser_m"], -n1)
        c, d = (e0, y0, -n0), (e1, y1, -n1)
        vertices.extend((a, c, d, a, d, b))
    parts.append(
        terrace.mesh_with_colors(
            vertices,
            np.arange(len(vertices)).reshape(-1, 3),
            [(*STONE, 255)] * len(vertices),
        )
    )


def wall_band(a, b, width):
    # Width is transverse to the walking direction at each measured nose endpoint.
    return Polygon([a, b, (b[0] + width, b[1]), (a[0] + width, a[1])])


def add_stonework(parts, spec, noses, junction):
    boxes = add_west_stair_junction(parts, spec, noses, junction)
    rise = spec["riser_m"]
    width = spec["east_coping_thickness_m"]
    line = [row[-1] for row in noses]
    for i, (a, b) in enumerate(zip(line, line[1:])):
        shape = wall_band(a, b, width)
        centerline = LineString([a, b])

        def cap(e, n):
            t = centerline.project(Point(e - width / 2, n), normalized=True)
            return foot_height(spec, e) + (i + 1 + t) * rise + 0.24

        parts.append(site.geometry.shell(orient(shape), 6.35, cap, STONE, COPING))
        boxes.append(shape.bounds)
    return boxes


def add_west_stair_junction(parts, flight, noses, spec):
    half = flight["west_wall_thickness_m"] / 2
    pier = Point(spec["tall_pier_enu_m"])
    west_noses = [row[0] for row in noses]
    line = LineString([pier.coords[0], *((e - half, n) for e, n in west_noses)])
    upper_east = west_noses[-1][0]
    upper_cap = (
        foot_height(flight, upper_east)
        + flight["riser_count"] * flight["riser_m"]
        + 0.74
    )
    openings = spec["slit_ranges_m"]
    knots = sorted(
        {
            *(line.project(Point(e, n)) for e, n in line.coords),
            *(d for opening in openings for d in opening),
        }
    )
    boxes = []

    def section(distance):
        p = np.asarray(line.interpolate(distance).coords[0])
        before = np.asarray(line.interpolate(max(0, distance - 0.04)).coords[0])
        after = np.asarray(
            line.interpolate(min(line.length, distance + 0.04)).coords[0]
        )
        de, dn = after - before
        normal = np.array([-dn, de]) / np.hypot(de, dn)
        # Meet the east-west section of the long retaining wall at the upper nose.
        blend = min(1, (line.length - distance) / 0.18)
        offset = half * (blend * normal + (1 - blend) * np.array([1, 0]))
        return p - offset, p + offset

    def coping(e, n):
        t = line.project(Point(e, n), normalized=True)
        return spec["high_wall_top_m"] + (upper_cap - spec["high_wall_top_m"]) * t

    for first, last in zip(knots, knots[1:]):
        west_a, east_a = section(first)
        west_b, east_b = section(last)
        shape = orient(Polygon([west_a, west_b, east_b, east_a]))
        midpoint = (first + last) / 2
        if any(left < midpoint < right for left, right in openings):
            site.solid(parts, shape, 6.35, spec["slit_footing_m"], STONE)
            bottom = spec["slit_lintel_m"]
        else:
            bottom = 6.35
        parts.append(site.geometry.shell(shape, bottom, coping, STONE, COPING))
        boxes.append(shape.bounds)

    post = pier.buffer(spec["pier_radius_m"], quad_segs=8)
    cap = pier.buffer(spec["pier_cap_radius_m"], quad_segs=8)
    crown = spec["pier_top_m"] - spec["pier_cap_depth_m"]
    site.solid(parts, post, spec["pier_footing_m"], crown, STONE)
    site.solid(parts, cap, crown, spec["pier_top_m"], COPING)
    boxes.append(cap.bounds)
    return boxes


def add_low_return(parts, spec, field):
    controls = np.asarray(spec["crest_enu_top_m"])
    line = LineString(controls[:, :2])
    stations = [line.project(Point(p)) for p in controls[:, :2]]
    ranges = [spec["through_slot_m"], *spec["recess_slots_m"]]
    knots = sorted({*stations, *(edge for interval in ranges for edge in interval)})
    assert all(0 < a < b < line.length for a, b in ranges)
    body = spec["wall_width_m"] / 2
    lip = spec["coping_width_m"] / 2
    cap_depth = spec["coping_depth_m"]

    def cross(d, lateral):
        e, n = line.interpolate(d).coords[0]
        before = np.asarray(line.interpolate(max(0, d - 0.04)).coords[0])
        after = np.asarray(line.interpolate(min(line.length, d + 0.04)).coords[0])
        de, dn = after - before
        return np.array([e, n]) + lateral * np.array([dn, -de]) / np.hypot(de, dn)

    def band(start, end, inner, outer):
        return orient(
            Polygon(
                [
                    cross(start, inner),
                    cross(end, inner),
                    cross(end, outer),
                    cross(start, outer),
                ]
            )
        )

    def surface(e, n):
        return float(np.interp(line.project(Point(e, n)), stations, controls[:, 2]))

    def shell(outline, bottom, top, color):
        parts.append(site.geometry.shell(outline, bottom, top, color, color))

    def wall_top(e, n):
        return surface(e, n) - cap_depth

    boxes = []
    for a, b in zip(knots, knots[1:]):
        midpoint = (a + b) / 2
        center = line.interpolate(midpoint)
        grade = site.ground_height(field, center.x, center.y)
        footing = grade - 0.12
        crest = band(a, b, -lip, lip)
        outline = band(a, b, -body, body)
        coping = site.geometry.shell(crest, -cap_depth, lambda *_: 0.0, COPING, COPING)
        coping.vertices[:, 1] += [surface(e, -z) for e, _, z in coping.vertices]
        parts.append(coping)
        crosses_slot = ranges[0][0] < midpoint < ranges[0][1]
        recessed = any(start < midpoint < end for start, end in ranges[1:])
        lintel = surface(center.x, center.y) - spec["slot_top_below_coping_m"]
        if crosses_slot:
            site.solid(parts, outline, footing, grade + 0.035, STONE)
            shell(outline, lintel, wall_top, STONE)
        elif recessed:
            recess = body - spec["recess_depth_m"]
            shell(band(a, b, -body, recess), footing, wall_top, STONE)
            shell(band(a, b, recess, body), lintel, wall_top, STONE)
        else:
            shell(outline, footing, wall_top, STONE)
        boxes.append(crest.bounds)

    light = spec["fixture"]
    station, width = light["center_distance_m"], light["width_m"]
    e, n = line.interpolate(station).coords[0]
    lamp_bottom = surface(e, n) - light["below_coping_m"]
    for inset, depth, color in (
        (0, 0.016, (135, 128, 111)),
        (0.023, 0.02, (77, 82, 77)),
    ):
        a, b = station - width / 2 + inset, station + width / 2 - inset
        face = band(a, b, body, body + depth)
        site.solid(
            parts,
            face,
            lamp_bottom + inset,
            lamp_bottom + light["height_m"] - inset,
            color,
        )

    pier = Point(controls[-1, :2])
    cap = pier.buffer(spec["pier_cap_radius_m"], quad_segs=8)
    cap_top = spec["pier_cap_top_m"]
    cap_base = cap_top - spec["pier_cap_depth_m"]
    site.solid(
        parts,
        pier.buffer(spec["pier_radius_m"], quad_segs=8),
        spec["pier_footing_m"],
        cap_base,
        STONE,
    )
    site.solid(parts, cap, cap_base, cap_top, COPING)
    boxes.append(cap.bounds)
    return boxes, line.length


def retaining_wall(spec, field, flight, upper_nose):
    controls = np.asarray(spec["controls_enu_top_m"])
    east, north = upper_nose[0]
    west_thickness = flight["west_wall_thickness_m"]
    expected = (
        east - west_thickness / 2,
        north,
        foot_height(flight, east) + flight["riser_count"] * flight["riser_m"] + 0.74,
    )
    assert np.allclose(controls[0], expected, atol=0.00001, rtol=0)
    assert np.all(np.diff(controls[:, 1]) < 0)
    northings = np.linspace(north, controls[-1, 1], 37)
    profile_curve = PchipInterpolator(controls[::-1, 1], controls[::-1, (0, 2)], axis=0)
    center, cap = profile_curve(northings).T
    south_controls = np.asarray(spec["south_controls_enu_top_m"])
    south = np.vstack([controls[-1], south_controls])[::-1]
    assert np.all(np.diff(south[:, 1]) > 0)
    south_northings = south[:, 1]
    south_profile = south[:, (0, 2)]
    south_slopes = PchipInterpolator(
        south_northings, south_profile, axis=0
    ).derivative()(south_northings)
    south_slopes[-1] = profile_curve.derivative()(northings[-1])
    continuation = CubicHermiteSpline(
        south_northings, south_profile, south_slopes, axis=0
    )
    extension_northings = np.linspace(northings[-1], south_northings[0], 39)[1:]
    extension_center, extension_cap = continuation(extension_northings).T
    northings = np.concatenate([northings, extension_northings])
    center = np.concatenate([center, extension_center])
    cap = np.concatenate([cap, extension_cap])
    half_width = spec["width_m"] / 2
    half_coping = spec["coping_width_m"] / 2
    ledge_depth = spec["coping_depth_m"]
    rings, collision = [], []
    for e, n, z in zip(center, northings, cap):
        footing = min(
            site.ground_height(field, e + x, n) for x in (-half_width, half_width)
        )
        bottom = footing - 0.15
        ledge = z - ledge_depth
        # Reduce the cap overhang at the top tread to match the earlier wall end.
        overhang = min(1.0, (north - n) / 0.45) * (half_coping - half_width)
        width = half_width + max(0.001, overhang)
        profile = [
            (e - half_width, bottom),
            (e + half_width, bottom),
            (e + half_width, ledge),
            (e + width, ledge),
            (e + width, z),
            (e - width, z),
            (e - width, ledge),
            (e - half_width, ledge),
        ]
        rings.append(np.asarray([(x, h, -n) for x, h in profile]))
        collision.append((e - width, n, e + width, n))
    boxes = [
        (min(a[0], b[0]), b[1], max(a[2], b[2]), a[1])
        for a, b in zip(collision, collision[1:])
    ]
    vertices, colors = [], []

    def triangle(points, color):
        vertices.extend(points)
        colors.extend([(*color, 255)] * 3)

    for a, b in zip(rings, rings[1:]):
        for i in range(len(a)):
            j = (i + 1) % len(a)
            color = COPING if 2 <= i <= 6 else STONE
            triangle((a[i], a[j], b[j]), color)
            triangle((a[i], b[j], b[i]), color)
    for ring, reverse in ((rings[0], True), (rings[-1], False)):
        points = ring[:, :2]
        for facet in constrained_delaunay_triangles(Polygon(points)).geoms:
            ordered = list(orient(facet).exterior.coords)[:3]
            if reverse:
                ordered.reverse()
            triangle([(x, z, ring[0, 2]) for x, z in ordered], STONE)
    faces = np.arange(len(vertices)).reshape(-1, 3)
    mesh = trimesh.Trimesh(vertices, faces, process=False, vertex_colors=colors)
    solid = trimesh.Trimesh(vertices, faces, process=True)
    if solid.volume < 0:
        solid.invert()
        mesh.invert()
    assert solid.is_volume
    return mesh, boxes


def grade_cells(
    parts,
    field,
    foundation,
    cells,
    coverage,
    walking_height,
    *,
    cell=0.24,
    blend_width=0.65,
):
    region = unary_union([box(e, n, e + 5, n + 5) for e, n in cells])
    (raw,) = trimesh.load_scene(foundation, process=False).geometry.values()
    rgb = raw.visual.vertex_attributes["color"]
    grid = tuple(
        field[f"min_{axis}_m"] + 5 * np.arange(field[size])
        for axis, size in (("north", "ny"), ("east", "nx"))
    )
    color = RegularGridInterpolator(grid, rgb.reshape(field["ny"], field["nx"], 3))
    boundary = region.boundary

    def elevation(e, n):
        original = site.ground_height(field, e, n) + 0.018
        point = Point(e, n)
        weight = min(1, point.distance(boundary) / 0.68) * max(
            0, 1 - point.distance(coverage) / blend_width
        )
        return original - weight * max(0, original - walking_height(e, n) + 0.105)

    for e, n in cells:
        site.landscape.top_surface(
            parts, box(e, n, e + 5, n + 5), elevation, CONCRETE, cell=cell
        )
    for mesh in parts:
        e, _, z = mesh.vertices.T
        mesh.visual.vertex_colors = np.rint(
            np.column_stack((color(np.column_stack((-z, e))), np.ones(len(e)))) * 255
        ).astype(np.uint8)
    return region


def garden_understory_clip(laurels, wall_contact):
    metadata = site.root / "data/metadata"
    replaced = laurels["replaced_understory"]
    source = site.read(metadata / "understory-l2.json")
    layer, index = replaced["source_layer"], replaced["source_index"]
    patch = next(
        plant
        for plant in source["plants"]
        if plant["layer"] == layer and plant["index"] == index
    )
    position = next(
        tree["enu_m"]
        for tree in laurels["trees"]
        if tree["inventory_id"] == replaced["inventory_id"]
    )
    old_e, _, old_s = patch["anchor_gltf_m"]
    assert patch["anchor_gltf_m"] == replaced["source_anchor_gltf_m"]
    assert np.hypot(position[0] - old_e, position[1] + old_s) < 0.35
    wall_index = wall_contact["source_index"]
    wall_plant = next(
        plant
        for plant in source["plants"]
        if plant["layer"] == layer and plant["index"] == wall_index
    )
    assert wall_plant["anchor_gltf_m"] == wall_contact["source_anchor_gltf_m"]
    replaced_indices = sorted([index, wall_index])
    assert replaced_indices[0] < replaced_indices[1]
    count, stride, indices = source["source_ranges"][layer]
    return {
        layer: {
            "vertices": count * stride,
            "removed_indices": len(replaced_indices) * indices,
            "ranges": [
                [slot * stride, (slot + 1) * stride] for slot in replaced_indices
            ],
        }
    }


def west_bed_laurels(spec, field, paving, existing_boxes):
    retained = spec["retained_pilot_tree"]
    registered = site.read(site.root / "data/metadata/registered-pilot-trees.json")
    fitted = next(
        tree for tree in registered["trees"] if tree["index"] == retained["pilot_index"]
    )
    assert (
        str(fitted["observed_tree_number"]) == retained["inventory_id"]
        and fitted["new_enu_m"] == retained["registered_enu_m"]
    )
    height = spec["recorded_height_ft"] * 0.3048
    spread = spec["recorded_spread_ft"] * 0.3048
    half_spread = spread / 2
    stonework = unary_union([box(*bounds) for bounds in existing_boxes])
    plants, collisions, clearance = [], [], []
    for index, record in enumerate(spec["trees"]):
        e, n = record["enu_m"]
        envelope = box(
            e - half_spread, n - half_spread, e + half_spread, n + half_spread
        )
        clearance.append(envelope.distance(paving))
        assert clearance[-1] > 1.5 and envelope.distance(stonework) > 0.30
        # The L2 foundation and the local patch share this undisturbed grade.
        ground = site.ground_height(field, e, n) + 0.018
        plant = understory.make_plant(
            {
                "anchor_gltf_m": [e, ground, -n],
                "size_m": [spread, height, spread],
                "form": "mounded",
                "tone": 0 if index % 2 == 0 else 2,
            },
            index,
            ground,
        )
        name = f"museum-laurel-{record['inventory_id']}"
        plant.metadata.update(
            asset_id=name,
            asset_kind="landscape-detail",
            tree_inventory_id=record["inventory_id"],
        )
        plants.append((name, plant))
        collisions.append(box(e - 0.30, n - 0.30, e + 0.30, n + 0.30).bounds)
    return plants, collisions, min(clearance)


def graded_terrain(parts, field, foundation, cells, coverage, spec, levels):
    lower, upper = levels
    last, rise = spec["riser_count"] - 1, spec["riser_m"]

    def walking_height(e, n):
        along = (nose(spec, e, 0) - n) / spec["tread_run_m"]
        if along <= 0:
            return lower(e, n)
        if along >= last:
            return upper(e, n)
        return foot_height(spec, e) + (along + 0.40) * rise

    return grade_cells(parts, field, foundation, cells, coverage, walking_height)


def cut_legacy_lawn(coverage, presentation_sha):
    config = site.read(site.scene / "presentation.json")
    model = site.scene / config["asset_url"]
    assert site.pin(model) == presentation_sha
    document, binary = paving_corridors.gltf(model)
    border, cut = paving_corridors.quad_cut(
        document, binary, "landscape-lawn", coverage
    )
    _, triangles = paving_corridors.source.mesh_arrays(
        document, binary, paving_corridors.locate(document, "landscape-lawn")
    )
    removed = [face for start, end in cut["remove"] for face in range(start, end)]
    quad_pin = config["paving_corridors_l2"]
    quad_source = site.scene / quad_pin["url"]
    assert site.pin(quad_source) == quad_pin["sha256"]
    quad = next(
        row for row in site.read(quad_source)["quad_cuts"] if row["name"] == cut["name"]
    )
    assert not any(
        start <= face < end for face in removed for start, end in quad["remove"]
    )
    border.metadata.update(asset_id=LAWN_REMAINDER, asset_kind="landscape-surface")
    return border, {
        "source_vertices": cut["vertices"],
        "source_triangles": cut["triangles"],
        "faces": [[face, triangles[face].tolist()] for face in removed],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--stage", type=Path, required=True)
    parser.add_argument("--audit", type=Path, required=True)
    args = parser.parse_args()
    args.stage.mkdir(parents=True, exist_ok=True)
    spec = site.read(METADATA)
    south_spec = site.read(SOUTH_METADATA)
    flight = spec["flight"]
    predecessor = site.scene / terrace.PACKAGE / "site.json"
    foundation = site.scene / "landcover-l2/ground.glb"
    assert site.pin(predecessor) == spec["source_terrace_sha256"]
    assert site.pin(foundation) == spec["foundation_sha256"]
    prior = site.read(predecessor)
    pilot_tree_clip = spec["pilot_tree_clip"]
    assert (
        pilot_tree_clip["source_legacy_sha256"] == prior["source_presentation_sha256"]
    )
    assert pilot_tree_clip["source_refined_sha256"] == site.pin(
        site.scene / "pilot-trees-l2/trees.glb"
    )
    source = site.read(site.root / "data/metadata/knight-north-plaza.json")
    _, field, graph = terrace.plaza.green.east.pinned_site(site.scene, source)
    old_paving = terrace.paving_footprint(
        source, site.read(site.root / "data/metadata/knight-library-terrace.json")
    )
    lower, treads, upper, noses = outlines(spec)
    north_coverage = unary_union([lower, *treads, upper])
    new_lower = lower.difference(old_paving)
    route = spec["route"]
    south_route = south_spec["route"]
    paths = [*prior["walkable_ground"]["paths"], route, south_route]
    terrain, paving, fittings = [], [], []
    levels = paving_levels(flight, field)
    add_paving(paving, new_lower, levels[0], CONCRETE)
    add_treads(paving, treads, levels[1], flight)
    add_paving(paving, upper, levels[1], CONCRETE)
    boxes = add_stonework(fittings, flight, noses, spec["west_stair_junction"])
    assert (
        spec["low_return"]["crest_enu_top_m"][0][:2]
        == spec["west_stair_junction"]["tall_pier_enu_m"]
    )
    low_return = []
    return_boxes, return_length = add_low_return(low_return, spec["low_return"], field)
    boxes.extend(return_boxes)
    west_wall, wall_boxes = retaining_wall(
        spec["west_retaining_wall"], field, flight, noses[-1]
    )
    boxes.extend(wall_boxes)
    terrain_region = graded_terrain(
        terrain,
        field,
        foundation,
        spec["terrain_cells_enu_m"],
        north_coverage,
        flight,
        levels,
    )
    south_coverage, terrain_ceiling = south_paving(
        paving, south_spec, north_coverage, levels[1]
    )
    coverage = north_coverage.union(south_coverage)
    w, s, e, n = south_coverage.bounds
    occupied = {tuple(point) for point in spec["terrain_cells_enu_m"]}
    south_cells = [
        (e0, n0)
        for e0 in range(5 * int(np.floor(w / 5)), 5 * int(np.ceil(e / 5)), 5)
        for n0 in range(5 * int(np.floor(s / 5)), 5 * int(np.ceil(n / 5)), 5)
        if (e0, n0) not in occupied
        and south_coverage.intersection(box(e0, n0, e0 + 5, n0 + 5)).area > 0.1
    ]
    south_terrain = []
    terrain_region = terrain_region.union(
        grade_cells(
            south_terrain, field, foundation, south_cells, coverage, terrain_ceiling
        )
    )
    terrain.extend(south_terrain)
    laurels, laurel_boxes, laurel_paving_clearance = west_bed_laurels(
        spec["west_bed_laurels"], field, old_paving.union(coverage), boxes
    )
    understory_clip = garden_understory_clip(
        spec["west_bed_laurels"], spec["wall_contact_understory"]
    )
    boxes.extend(laurel_boxes)
    clearance = LineString([route["anchor_enu_m"], *route["points_enu_m"]]).distance(
        unary_union([box(*b) for b in boxes])
    )
    assert clearance > 0.75
    terrace.plaza.green.west.check_routes(
        graph,
        paths,
        old_paving.union(coverage),
        unary_union([box(*b) for b in (*prior["closed_site_boxes_enu_m"], *boxes)]),
    )
    scene = trimesh.Scene()
    triangles = {}
    for name, parts, kind in (
        (GROUND, terrain, "landscape-surface"),
        (WALK, paving, "landscape-surface"),
        (DETAILS, fittings, "landscape-detail"),
        (LOW_RETURN, low_return, "landscape-detail"),
        (RETAINING, [west_wall], "landscape-detail"),
    ):
        geometry = site.landscape.ordered_mesh(trimesh.util.concatenate(parts))
        if name != GROUND:
            geometry = terrace.linearize(geometry)
        geometry.metadata.update(asset_id=name, asset_kind=kind, surface_layer=name)
        scene.add_geometry(geometry, node_name=name, geom_name=name)
        triangles[name] = len(geometry.faces)
    for name, plant in laurels:
        scene.add_geometry(plant, node_name=name, geom_name=name)
        triangles[name] = len(plant.faces)
    border, lawn_cut = cut_legacy_lawn(coverage, prior["source_presentation_sha256"])
    scene.add_geometry(border, node_name=LAWN_REMAINDER, geom_name=LAWN_REMAINDER)
    model = args.stage / "site.glb"
    model.write_bytes(trimesh.exchange.gltf.export_glb(scene, include_normals=True))
    payload = {
        **{
            key: prior[key]
            for key in (
                "source_presentation_sha256",
                "source_base_model_sha256",
                "source_heightfield_sha256",
                "source_navigation_sha256",
            )
        },
        "ground_node": GROUND,
        "url": f"{PACKAGE}/site.glb",
        "sha256": site.pin(model),
        "buildings": [],
        "walkable_ground": {
            "bounds_enu_m": [list(coverage.bounds)],
            "paths": [route, south_route],
        },
        "terrain_grid_cut": {
            "cells_enu_m": [*spec["terrain_cells_enu_m"], *south_cells],
            "source_foundation_sha256": spec["foundation_sha256"],
        },
        "pilot_lawn_cut": lawn_cut,
        "pilot_tree_clip": pilot_tree_clip,
        "pilot_understory_clip": understory_clip,
        "closed_site_boxes_enu_m": boxes,
    }
    site.fairmount.write_json(args.stage / "site.json", payload, compact=True)
    result = dict(
        risers=flight["riser_count"],
        rise_m=flight["riser_count"] * flight["riser_m"],
        paving_m2=round(coverage.difference(old_paving).area, 3),
        terrain_m2=terrain_region.area,
        route_edges=len(route["points_enu_m"]) + len(south_route["points_enu_m"]),
        south_risers=south_spec["flight"]["riser_count"],
        south_rise_m=south_spec["flight"]["riser_count"]
        * south_spec["flight"]["riser_m"],
        minimum_route_clearance_m=clearance,
        collision_boxes=len(boxes),
        north_low_return_m=round(return_length, 3),
        north_low_return_boxes=len(return_boxes),
        west_bed_laurels=len(laurels),
        minimum_laurel_paving_clearance_m=laurel_paving_clearance,
        retired_unregistered_pilot_trees=len(pilot_tree_clip["tree_indices"]),
        clipped_lawn_faces=len(lawn_cut["faces"]),
        retained_lawn_faces=len(border.faces),
        triangles=triangles,
        model_sha256=site.pin(model),
    )
    site.fairmount.write_json(args.audit, result)
    print(result)


if __name__ == "__main__":
    main()
