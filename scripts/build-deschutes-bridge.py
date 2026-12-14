# SPDX-License-Identifier: Apache-2.0
"""Place the Deschutes pedestrian underpass and its Lewis façade context."""

import argparse
from importlib import import_module
from itertools import pairwise
from pathlib import Path

import numpy as np
from shapely.geometry import LineString, Polygon, box
from shapely.ops import unary_union

science = import_module("build-science-walk-agate")
site = science.site
PACKAGE = "deschutes-bridge-review"
METADATA = site.root / "data/metadata/deschutes-bridge.json"
FRAME = "deschutes-bridge-frame"
GLASS = "deschutes-bridge-glass"
CONTEXT = "lewis-bridge-context"
BRICK = (153, 94, 65)
CONCRETE = (147, 145, 134)
FASCIA = (77, 86, 88)
METAL = (79, 94, 101)
PANE = (52, 78, 82)


def rectangular_bands(outline):
    west, _, east, _ = outline.bounds
    northings = sorted({n for _, n in outline.exterior.coords})
    for south, north in pairwise(northings):
        center = (south + north) / 2
        strip = outline.intersection(
            LineString([(west - 1, center), (east + 1, center)])
        )
        lines = [strip] if strip.geom_type == "LineString" else strip.geoms
        for line in lines:
            left, _, right, _ = line.bounds
            yield box(left, south, right, north)


def shed_slabs(parts, shape, bottom, top, wall, roof):
    for ring in site.landscape.geometry.sections(shape):
        site.solid(parts, ring, bottom, top - 0.065, wall)
        site.solid(parts, ring, top - 0.065, top, roof)


def lewis_context(row, outline):
    parts = []
    low_west = outline.intersection(box(-75, 81, -60.76, 93.72))
    shed_slabs(
        parts, outline.difference(low_west), -1.05, row["roof_scene_m"], BRICK, CONCRETE
    )
    shed_slabs(parts, low_west, -1.05, row["west_low_roof_scene_m"], BRICK, CONCRETE)
    upper = outline.intersection(box(*row["high_roof_enu_m"]))
    shed_slabs(
        parts,
        upper,
        row["roof_scene_m"] - 0.08,
        row["high_roof_scene_m"],
        (151, 147, 138),
        (183, 181, 170),
    )
    atrium = box(*row["atrium_light_enu_m"])
    roof = row["atrium_light_scene_m"]
    shed_slabs(parts, atrium, row["roof_scene_m"], roof, FASCIA, PANE)
    for e in np.arange(-51.9, -26.7, 1.29):
        site.solid(
            parts, box(e, 96.62, e + 0.052, 103.65), roof, roof + 0.06, (145, 149, 141)
        )

    # The windows and perforated shades follow the cadence visible from Science Walk.
    south = outline.bounds[1]
    for low in (1.28, 5.2, 9.1, 13.0):
        for e in np.arange(-58.3, -6.1, 3.44):
            site.solid(
                parts,
                box(e - 0.81, south - 0.035, e + 0.81, south + 0.005),
                low,
                low + 1.67,
                PANE,
            )
            site.solid(
                parts,
                box(e - 0.88, south - 0.11, e + 0.88, south + 0.01),
                low - 0.09,
                low - 0.018,
                (162, 151, 131),
            )
            site.solid(
                parts,
                box(e - 1.04, south - 0.57, e + 1.04, south + 0.02),
                low + 1.78,
                low + 1.85,
                (143, 153, 155),
            )
    east = outline.bounds[2]
    for low in (1.24, 5.15, 9.07, 12.98):
        for n in (83.6, 86.92, 90.25, 93.58):
            site.solid(
                parts,
                box(east - 0.008, n - 0.84, east + 0.04, n + 0.84),
                low,
                low + 1.66,
                PANE,
            )
            site.solid(
                parts,
                box(east - 0.02, n - 1.04, east + 0.56, n + 1.04),
                low + 1.78,
                low + 1.85,
                (143, 153, 155),
            )
    return parts


def bridge_shell(row):
    frame, glass = [], []
    west, south, east, north = row["bounds_enu_m"]
    bottom, roof = row["soffit_scene_m"], row["roof_scene_m"]
    deck, fascia_bottom = bottom + 0.41, roof - 0.18
    outline = box(west, south, east, north)
    site.solid(frame, outline, bottom + 0.06, deck, FASCIA)
    site.solid(
        frame, outline.buffer(0.075, join_style="mitre"), fascia_bottom, roof, METAL
    )
    for n in np.arange(south + 0.20, north - 0.08, 0.25):
        site.solid(
            frame,
            box(west + 0.08, n, east - 0.08, n + 0.045),
            bottom,
            bottom + 0.068,
            (64, 72, 74),
        )
    divisions = np.linspace(south + 0.05, north - 0.05, row["bay_count"] + 1)
    high_rail = roof - 0.64
    for e in (west + 0.038, east - 0.038):
        for n in divisions:
            site.flat_box(frame, e, n, 0.105, 0.078, deck - 0.04, fascia_bottom, METAL)
        for z in (deck + 0.10, deck + 1.16, high_rail):
            site.solid(
                frame,
                box(e - 0.04, south, e + 0.04, north),
                z - 0.021,
                z + 0.022,
                METAL,
            )
        for a, b in pairwise(divisions):
            panel = box(e - 0.017, a + 0.038, e + 0.017, b - 0.038)
            site.solid(glass, panel, deck + 0.11, high_rail - 0.02, (114, 164, 183))
            site.solid(glass, panel, high_rail + 0.02, fascia_bottom, (126, 171, 181))
    for mesh in glass:
        colors = mesh.visual.vertex_colors.copy()
        colors[:, 3] = 96
        mesh.visual.vertex_colors = colors
    return frame, glass


def build(spec, stage, audit):
    pins = spec["source_pins"]
    host_package = "northeast-science-review"
    for name, digest in pins.items():
        file = site.scene / name / "site.json"
        assert site.pin(file) == digest, name
        source = site.read(file)
        assert source["sha256"] == site.pin(site.scene / source["url"]), name
    host = site.read(site.scene / host_package / "site.json")
    deschutes = next(row for row in host["buildings"] if row["id"] == "roof-0ca67b60")
    science_spec = site.read(science.METADATA)
    _, field, _, _ = science.adjacent_surfaces(science_spec, science.METADATA.parent)
    branch_routes = [
        science.route_line(x)
        for x in (science_spec["walk"], science_spec["north_fork"]["walk"])
    ]
    context_row = spec["lewis_context"]
    outline = Polygon(context_row["outline_enu_m"])
    assert outline.is_valid
    closed = list(rectangular_bands(outline))
    assert unary_union(closed).equals(outline)
    assert all(outline.distance(route) > 2 for route in branch_routes)
    row = spec["bridge"]
    envelope = box(*row["bounds_enu_m"])
    assert envelope.intersection(outline).area > 0.35
    assert envelope.intersection(Polygon(deschutes["footprint_enu_m"])).area > 0.3
    underpass = branch_routes[0].intersection(envelope)
    assert 2.63 < underpass.length < 2.72
    highest = (
        max(
            site.ground_height(
                field, *underpass.interpolate(t, normalized=True).coords[0]
            )
            for t in np.linspace(0, 1, 20)
        )
        + science.LIFT
    )
    clearance = row["soffit_scene_m"] - highest
    assert clearance > 3.6
    frame, glass = bridge_shell(row)
    context = lewis_context(context_row, outline)
    stage.mkdir(parents=True, exist_ok=True)
    glb, descriptor = stage / "site.glb", stage / "site.json"
    faces = site.export(
        glb,
        (FRAME, frame, "landscape-detail"),
        (GLASS, glass, "landscape-detail"),
        (CONTEXT, context, "landscape-detail"),
        translucent_nodes=(GLASS,),
    )
    keys = (
        "source_presentation_sha256",
        "source_base_model_sha256",
        "source_heightfield_sha256",
    )
    site.fairmount.write_json(
        descriptor,
        {
            **{key: host[key] for key in keys},
            "prerequisite_site_sha256": pins[host_package],
            "url": f"{PACKAGE}/site.glb",
            "sha256": site.pin(glb),
            "buildings": [],
            "closed_site_boxes_enu_m": [part.bounds for part in closed],
        },
        compact=True,
    )
    report = dict(
        bridge_span_m=round(envelope.bounds[3] - envelope.bounds[1], 3),
        bridge_width_m=round(envelope.bounds[2] - envelope.bounds[0], 3),
        clearance_m=round(clearance, 3),
        lewis_context_area_m2=round(outline.area, 3),
        closed_context_bands=len(closed),
        faces=faces,
        asset_sha256=site.pin(glb),
        descriptor_sha256=site.pin(descriptor),
    )
    site.fairmount.write_json(audit, report)
    print(report)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--stage", type=Path, required=True)
    parser.add_argument("--audit", type=Path, required=True)
    args = parser.parse_args()
    build(site.read(METADATA), args.stage, args.audit)


if __name__ == "__main__":
    main()
