# SPDX-License-Identifier: Apache-2.0
"""Export endpoint connector coverage for surveyed walks in the southwest campus."""

import argparse
import json
from importlib import import_module
from itertools import product
from math import ceil, dist, floor
from pathlib import Path

from shapely import make_valid
from shapely.geometry import MultiPolygon, Polygon, box
from shapely.ops import unary_union

science_walk_agate = import_module("build-science-walk-agate")
cemetery = import_module("build-pioneer-cemetery-landscape-review")
cemetery_west = import_module("build-pioneer-cemetery-west-entry")
green = import_module("build-southwest-campus-green")
education = import_module("build-kincaid-education-landscape")
kendall = import_module("build-kendall-plaza-landscape")
annex = import_module("build-education-annex-landscape")
knight_north = import_module("build-knight-north-plaza")
knight_terrace = import_module("build-knight-library-terrace")
knight_museum_stair = import_module("build-knight-museum-stair")
gerlinger_south = import_module("build-gerlinger-south-connection")
plc_east = import_module("build-plc-east-court")
dropoff = import_module("build-clinical-dropoff-landscape")
east_18th_west = import_module("build-east-18th-west-approach")
frohnmayer_drive = import_module("build-frohnmayer-east-drive")
rankin_frontage = import_module("build-rankin-frontage")
wayfinding = import_module("build-northeast-campus-wayfinding")
oregon = import_module("build-oregon-hall-southeast-landscape")
science_green = import_module("build-science-green-sundial")
east_fifteenth = import_module("build-east-fifteenth-hayward")
science_green_west = import_module("build-science-green-west")
old_quad = import_module("build-old-campus-quad-landscape")
university_walk = import_module("build-university-hall-walk")
mckenzie = import_module("build-friendly-collier-mckenzie-site-review")
mckenzie_approach = import_module("build-mckenzie-campus-approach")
cascade_access = import_module("build-cascade-courtyard-access")
cascade_north = import_module("build-cascade-courtyard-north")
onyx_green = import_module("build-onyx-green-walks")
onyx_bridge = import_module("build-onyx-bridge-underpass")
price_courtyard = import_module("build-price-courtyard")
starlin = import_module("build-glenn-starlin-courtyard")
bean_stair = import_module("build-bean-south-stair")
bean_commons = import_module("build-bean-south-commons")
bean_moss = import_module("build-bean-moss-walk")
moss_junction = import_module("build-moss-fifteenth-junction")
moss_south = import_module("build-moss-south-walk")
moss_seventeenth = import_module("build-moss-seventeenth")
moss_east_seventeenth = import_module("build-moss-east-seventeenth")
root = green.site.root
scene = green.site.scene


def cemetery_coverage(spec):
    roads, approach = cemetery.named_path_footprints(spec)
    frontage, _ = cemetery.rankin_frontage_footprint(spec)
    stair = spec["east_stair"]
    half = stair["width_m"] / 2
    landing = box(
        stair["top_east_m"] - 0.72,
        stair["north_m"] - half,
        stair["bottom_east_m"] + 0.75,
        stair["north_m"] + half,
    )
    window, square, concrete = cemetery.memorial_square_surfaces(spec)
    reaches = [
        cemetery.kelley_drive_footprint(spec[key])
        for key in (
            "kelley_drive_gar_reach",
            "kelley_drive_south_reach",
            "kelley_drive_north_reach",
            "risdon_lane_north_reach",
        )
    ]
    return unary_union(
        [
            roads.difference(window.union(unary_union([w for w, _ in reaches]))),
            approach,
            frontage,
            landing,
            square,
            concrete,
            *[p for _, p in reaches],
        ]
    )


def green_coverage(spec):
    manifest, _, _ = green.east.pinned_site(scene, spec)
    buildings, _ = green.east.build_blockers(
        scene, spec, manifest, box(*spec["extent"])
    )
    _, walks, _, _ = green.surface_footprints(spec, buildings)
    return walks


def education_coverage(spec):
    manifest, _, _ = green.east.pinned_site(scene, spec)
    buildings, _ = green.east.build_blockers(
        scene, spec, manifest, box(*spec["extent"])
    )
    brick, concrete, _, _ = education.surfaces(spec, buildings)
    return brick.union(concrete)


def kendall_coverage(spec):
    manifest, _, _ = green.east.pinned_site(scene, spec)
    buildings, _ = kendall.blockers(spec, manifest)
    brick, concrete, _, _ = kendall.footprints(spec, buildings)
    south_paths, gravel_access, _, _, _ = kendall.south_lawn_footprints(spec, buildings)
    return unary_union([brick, concrete, south_paths, gravel_access])


def annex_coverage(spec):
    return unary_union(
        [
            annex.approach_walk(spec),
            box(*spec["porch_enu_m"]),
            *annex.ramp_footprints(spec),
        ]
    ).difference(box(*spec["body_enu_m"]))


def dropoff_coverage(spec):
    manifest, _, _ = green.east.pinned_site(scene, spec)
    buildings, _ = green.east.build_blockers(
        scene, spec, manifest, box(*spec["extent"])
    )
    _, sidewalks, crossings, _ = dropoff.footprints(spec, buildings)
    return sidewalks.union(crossings)


def east_18th_west_coverage(spec, metadata):
    manifest, _, _ = green.east.pinned_site(scene, spec)
    surfaces, _, _ = east_18th_west.site_footprints(spec, manifest, metadata)
    _, _, _, access, _ = surfaces
    return access


def frohnmayer_drive_coverage(spec, metadata):
    manifest, _, graph = green.east.pinned_site(scene, spec)
    drive, walks, _, _, _, _, lot = frohnmayer_drive.footprints(
        spec, manifest, metadata
    )
    drive_path = frohnmayer_drive.route_line(spec["routes"][-1]).buffer(0.76)
    return {
        **encode_coverage(
            frohnmayer_drive.PACKAGE,
            walks.union(drive.union(lot).intersection(drive_path)),
        ),
        "retired_road_segments_enu_m": frohnmayer_drive.retired_road_segments(
            spec, manifest, graph
        ),
    }


def rankin_frontage_coverage(spec, metadata):
    manifest, _, _ = green.east.pinned_site(scene, spec)
    _, _, _, _, access, _, _ = rankin_frontage.footprints(spec, manifest, metadata)
    return access


def northeast_wayfinding_coverage(spec):
    manifest, _, _ = green.east.pinned_site(scene, spec)
    blockers = wayfinding.wayfinding_blockers(scene, spec, manifest)
    paths, crossing, _ = wayfinding.footprints(spec, blockers)
    return paths.union(crossing)


def polygon_parts(shape):
    if shape.geom_type == "Polygon":
        if not shape.is_empty and shape.area > 0:
            yield shape
    elif shape.geom_type in ("MultiPolygon", "GeometryCollection"):
        for child in shape.geoms:
            yield from polygon_parts(child)


def millimetre_polygons(shape):
    return [
        [
            [[round(e, 3), round(n, 3)] for e, n in ring.coords[:-1]]
            for ring in [part.exterior, *part.interiors]
        ]
        for part in polygon_parts(shape.normalize())
    ]


def collapsed_triangle(shape):
    # An isolated thin triangle can round onto a line. Look only at the
    # adjacent lattice corners, minimizing worst displacement, then area error.
    vertices = list(shape.exterior.coords)[:-1]
    choices = [
        product(*(sorted({floor(x * 1000) / 1000, ceil(x * 1000) / 1000}) for x in v))
        for v in vertices
    ]
    candidates = []
    for points in product(*choices):
        area = Polygon(points).area
        shift = max(dist(a, b) for a, b in zip(vertices, points))
        if area > 0 and shift <= 0.001:
            candidates.append((shift, abs(area - shape.area), points))
    if candidates:
        return Polygon(min(candidates)[2])
    raise ValueError("Triangle not representable on the millimetre grid")


def repair_part(part):
    # A hole that rounds onto an exterior edge becomes a notch. GEOS
    # linework repair alone may fill it by treating the shared edge as a line.
    if any(part.exterior.intersection(h).length > 0 for h in part.interiors):
        holes = unary_union([make_valid(Polygon(h)) for h in part.interiors])
        return make_valid(Polygon(part.exterior)).difference(holes)
    return make_valid(part)


def encode_polygons(shape):
    # Check the exported coordinates, not just the shape before rounding.
    # Noding may introduce new fractional vertices. Repair individual rings
    # before dissolving overlaps, so valid narrow holes survive the union.
    rings = millimetre_polygons(shape)
    for _ in range(4):
        parts = [Polygon(p[0], p[1:]) for p in rings]
        if not parts:
            break
        if all(p.is_valid for p in parts):
            if MultiPolygon(parts).is_valid:
                return rings
            rings = millimetre_polygons(unary_union(parts))
        else:
            rings = [
                polygon
                for part in parts
                for polygon in millimetre_polygons(repair_part(part))
            ]
            if (
                not rings
                and shape.geom_type == "Polygon"
                and len(shape.exterior.coords) == 4
                and not shape.interiors
                and shape.area >= 0.0000005
            ):
                rings = millimetre_polygons(collapsed_triangle(shape))
    raise ValueError("Invalid or empty coverage after millimetre rounding")


def encode_coverage(package, footprint, registration_tolerance=0.13):
    descriptor = green.site.read(scene / package / "site.json")
    assert green.site.pin(scene / package / "site.glb") == descriptor["sha256"]
    # The 13 cm registration tolerance matches the route export checks. The
    # simplified shape keeps sub-centimetre rounding out of shipped coordinates.
    shape = make_valid(
        footprint.buffer(registration_tolerance, quad_segs=2).simplify(0.015)
    )
    polygons = encode_polygons(shape)
    return {
        "package": package,
        "sha256": descriptor["sha256"],
        "polygons_enu_m": polygons,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    metadata = root / "data/metadata"
    rows = [
        encode_coverage(
            cemetery_west.PACKAGE,
            cemetery_west.route_coverage(
                green.site.read(metadata / "pioneer-cemetery-west-entry.json")
            ),
            registration_tolerance=-0.05,
        ),
        encode_coverage(
            plc_east.PACKAGE,
            plc_east.paving_footprint(
                green.site.read(metadata / "plc-east-court.json")
            ),
        ),
        encode_coverage(
            knight_north.PACKAGE,
            knight_north.paving_footprint(
                green.site.read(metadata / "knight-north-plaza.json")
            ),
        ),
        encode_coverage(
            cemetery.PACKAGE,
            cemetery_coverage(green.site.read(metadata / f"{cemetery.PACKAGE}.json")),
        ),
        encode_coverage(
            green.PACKAGE,
            green_coverage(green.site.read(metadata / "southwest-campus-green.json")),
        ),
        encode_coverage(
            education.PACKAGE,
            education_coverage(
                green.site.read(metadata / "kincaid-education-landscape.json")
            ),
        ),
        encode_coverage(
            kendall.PACKAGE,
            kendall_coverage(
                green.site.read(metadata / "kendall-plaza-landscape.json")
            ),
        ),
        encode_coverage(
            annex.PACKAGE,
            annex_coverage(
                green.site.read(metadata / "education-annex-landscape.json")
            ),
        ),
        encode_coverage(
            dropoff.PACKAGE,
            dropoff_coverage(
                green.site.read(metadata / "clinical-dropoff-landscape.json")
            ),
        ),
        encode_coverage(
            east_18th_west.PACKAGE,
            east_18th_west_coverage(
                green.site.read(metadata / "east-18th-west-approach.json"), metadata
            ),
        ),
        frohnmayer_drive_coverage(
            green.site.read(metadata / "frohnmayer-east-drive.json"), metadata
        ),
        encode_coverage(
            rankin_frontage.PACKAGE,
            rankin_frontage_coverage(
                green.site.read(metadata / "rankin-frontage.json"), metadata
            ),
        ),
        encode_coverage(
            cascade_access.PACKAGE,
            cascade_access.route_coverage(
                green.site.read(metadata / "cascade-courtyard-access.json")
            ),
        ),
        encode_coverage(
            cascade_north.PACKAGE,
            cascade_north.route_coverage(
                green.site.read(metadata / "cascade-courtyard-north.json")
            ),
        ),
        encode_coverage(
            onyx_green.PACKAGE,
            onyx_green.route_coverage(
                green.site.read(metadata / "onyx-green-walks.json")
            ),
        ),
        encode_coverage(
            onyx_bridge.PACKAGE,
            onyx_bridge.route_coverage(
                green.site.read(metadata / "onyx-bridge-underpass.json")
            ),
        ),
        encode_coverage(
            price_courtyard.PACKAGE,
            price_courtyard.route_coverage(
                green.site.read(metadata / "price-courtyard.json")
            ),
        ),
        encode_coverage(
            science_green.PACKAGE,
            science_green.route_coverage(
                green.site.read(metadata / "science-green-sundial.json")
            ),
        ),
        encode_coverage(
            science_green_west.PACKAGE,
            science_green_west.route_coverage(
                green.site.read(metadata / "science-green-west.json")
            ),
        ),
        encode_coverage(
            old_quad.PACKAGE,
            old_quad.route_coverage(
                green.site.read(metadata / "old-campus-quad-landscape.json")
            ),
        ),
        encode_coverage(
            oregon.PACKAGE,
            oregon.route_coverage(
                green.site.read(metadata / "oregon-hall-southeast-landscape.json"),
                metadata,
            ),
        ),
        encode_coverage(
            wayfinding.PACKAGE,
            northeast_wayfinding_coverage(
                green.site.read(metadata / "northeast-campus-wayfinding.json")
            ),
        ),
    ]
    rows.extend(
        [
            encode_coverage(
                knight_terrace.PACKAGE,
                knight_terrace.paving_footprint(
                    green.site.read(metadata / "knight-north-plaza.json"),
                    green.site.read(metadata / "knight-library-terrace.json"),
                ),
            ),
            encode_coverage(
                knight_museum_stair.PACKAGE,
                knight_museum_stair.route_coverage(
                    green.site.read(knight_museum_stair.METADATA)
                ),
            ),
            encode_coverage(
                gerlinger_south.PACKAGE,
                gerlinger_south.route_coverage(
                    green.site.read(gerlinger_south.METADATA)
                ),
            ),
        ]
    )
    rows.append(
        encode_coverage(
            starlin.PACKAGE,
            starlin.route_coverage(green.site.read(starlin.SPEC)),
            registration_tolerance=-0.03,
        )
    )
    rows.append(
        encode_coverage(
            university_walk.PACKAGE,
            university_walk.route_coverage(green.site.read(university_walk.SPEC)),
        )
    )
    court = green.site.read(mckenzie.SPEC)["models"]["030"]
    if "east_garden" in court:
        footprint = mckenzie.garden_areas(court)[-1]
        stair = court.get("garden_stair")
        if stair:
            stair_footprint = mckenzie.garden_stair_footprint(stair)
            scope = encode_coverage(
                mckenzie.DIRECTORY, stair_footprint, registration_tolerance=0.0
            )["polygons_enu_m"]
            footprint = footprint.union(stair_footprint)
        profile = encode_coverage(
            mckenzie.DIRECTORY, footprint, registration_tolerance=0.0
        )
        if stair:
            profile["strict_attachment_polygons_enu_m"] = scope
        rows.append(profile)
    if (scene / mckenzie_approach.PACKAGE / "site.json").exists():
        approach = green.site.read(mckenzie_approach.METADATA)
        _, _, _, coverage = mckenzie_approach.approach_areas(approach)
        profile = encode_coverage(
            mckenzie_approach.PACKAGE, coverage, registration_tolerance=0.0
        )
        profile["strict_attachment_polygons_enu_m"] = profile["polygons_enu_m"]
        rows.append(profile)
    src = green.site.read(metadata / "east-fifteenth-hayward.json")
    profile = encode_coverage(
        east_fifteenth.PACKAGE,
        east_fifteenth.porch_route_coverage(src),
        registration_tolerance=0.0,
    )
    profile["strict_attachment_polygons_enu_m"] = profile["polygons_enu_m"]
    rows.append(profile)
    if (scene / bean_stair.PACKAGE / "site.json").exists():
        profile = encode_coverage(
            bean_stair.PACKAGE,
            bean_stair.route_coverage(green.site.read(bean_stair.SPEC)),
            registration_tolerance=0.0,
        )
        profile["strict_attachment_polygons_enu_m"] = profile["polygons_enu_m"]
        rows.append(profile)
    if (scene / bean_commons.PACKAGE / "site.json").exists():
        profile = encode_coverage(
            bean_commons.PACKAGE,
            bean_commons.route_coverage(green.site.read(bean_commons.SPEC)),
            registration_tolerance=0.0,
        )
        profile["strict_attachment_polygons_enu_m"] = profile["polygons_enu_m"]
        rows.append(profile)
    if (scene / bean_moss.PACKAGE / "site.json").exists():
        profile = encode_coverage(
            bean_moss.PACKAGE,
            bean_moss.route_coverage(green.site.read(bean_moss.SPEC)),
            registration_tolerance=0.0,
        )
        profile["strict_attachment_polygons_enu_m"] = profile["polygons_enu_m"]
        rows.append(profile)
    if (scene / moss_junction.PACKAGE / "site.json").exists():
        profile = encode_coverage(
            moss_junction.PACKAGE,
            moss_junction.route_coverage(green.site.read(moss_junction.SPEC)),
            registration_tolerance=0.0,
        )
        profile["strict_attachment_polygons_enu_m"] = profile["polygons_enu_m"]
        rows.append(profile)
    if (scene / moss_south.PACKAGE / "site.json").exists():
        profile = encode_coverage(
            moss_south.PACKAGE,
            moss_south.route_coverage(green.site.read(moss_south.SPEC)),
            registration_tolerance=0.0,
        )
        profile["strict_attachment_polygons_enu_m"] = profile["polygons_enu_m"]
        rows.append(profile)
    if (scene / moss_seventeenth.PACKAGE / "site.json").exists():
        profile = encode_coverage(
            moss_seventeenth.PACKAGE,
            moss_seventeenth.route_coverage(green.site.read(moss_seventeenth.SPEC)),
            registration_tolerance=0.0,
        )
        profile["strict_attachment_polygons_enu_m"] = profile["polygons_enu_m"]
        rows.append(profile)
    if (scene / moss_east_seventeenth.PACKAGE / "site.json").exists():
        profile = encode_coverage(
            moss_east_seventeenth.PACKAGE,
            moss_east_seventeenth.route_coverage(
                green.site.read(moss_east_seventeenth.SPEC)
            ),
            registration_tolerance=0.0,
        )
        profile["strict_attachment_polygons_enu_m"] = profile["polygons_enu_m"]
        rows.append(profile)
    rows.append(
        encode_coverage(
            science_walk_agate.PACKAGE,
            science_walk_agate.route_coverage(
                green.site.read(science_walk_agate.METADATA)
            ),
        )
    )
    args.output.write_bytes((json.dumps(rows, separators=(",", ":")) + "\n").encode())


if __name__ == "__main__":
    main()
