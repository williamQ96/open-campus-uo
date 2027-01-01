# SPDX-License-Identifier: Apache-2.0
"""Build the Old Campus and Carson open spaces in the existing UO ENU frame.

Uses NumPy, Shapely 2.1 and trimesh. Input includes only surveyed tree
attributes and authored local coordinates, not the reference photography.
"""

from pathlib import Path
import hashlib
import math
import json
import random
from collections import defaultdict
import numpy as np
import shapely as sh
from shapely import Point, LineString, Polygon, box
from shapely.affinity import rotate, scale
import trimesh

ROOT = Path(__file__).resolve().parents[1]
APP = ROOT / "apps/web-preview"
SCENE = APP / "public/scene"
OUT = SCENE / "campus-groves"
META = ROOT / "data/metadata/quad-carson-grounds.json"


def sha(b):
    return hashlib.sha256(b).hexdigest()


field = json.loads((SCENE / "heightfield.json").read_bytes())


# Match foundation-l2.js. The source LiDAR differs by up to 43 cm
# under the Old Campus lawn, enough to conceal an entire paved link.
def foundation():
    recipe = json.loads((SCENE / "presentation.json").read_bytes())["landcover_l2"]
    raw = (SCENE / recipe["url"]).read_bytes()
    if sha(raw) != recipe["sha256"]:
        raise ValueError("Unverified foundation")
    end = 20 + int.from_bytes(raw[12:16], "little")
    g = json.loads(raw[20:end])
    height = g["nodes"][0]["extras"]["heightfield_offset_m"]
    coords = g["meshes"][0]["primitives"][0]["attributes"]["POSITION"]
    src = g["accessors"][coords]
    view = g["bufferViews"][src["bufferView"]]
    xyz = np.frombuffer(
        raw,
        dtype="<f4",
        count=src["count"] * 3,
        offset=end + 8 + src.get("byteOffset", 0) + view.get("byteOffset", 0),
    ).reshape(field["ny"], field["nx"], 3)
    if not (
        np.all(np.diff(xyz[:, :, 0], axis=1) == field["spacing_m"])
        and np.all(np.diff(xyz[:, :, 2], axis=0) == -field["spacing_m"])
    ):
        raise ValueError("Unexpected terrain transform")
    return recipe["sha256"], np.round(xyz[:, :, 1].astype(float) - height, 4)


FOUNDATION, Z = foundation()


def grade(e, n):
    u, v = (
        (e - field["min_east_m"]) / field["spacing_m"],
        (n - field["min_north_m"]) / field["spacing_m"],
    )
    i, j = int(u), int(v)
    a, b = u - i, v - j
    p, q, r, s = Z[j, i], Z[j, i + 1], Z[j + 1, i], Z[j + 1, i + 1]
    return p + (q - p) * a + (s - q) * b if a >= b else p + (s - r) * a + (r - p) * b


def mix(rgb, v):
    return tuple(min(255, max(0, int(c * v))) for c in rgb)


class Mesh:
    def __init__(self):
        self.tris = []
        self.colors = []

    def tri(self, a, b, c, color):
        self.tris.append([a, b, c])
        self.colors.append(color)

    def quad(self, a, b, c, d, color):
        self.tri(a, b, c, color)
        self.tri(a, c, d, color)

    def prism(self, x, y, z, w, d, h, color, yaw=0):
        t = math.radians(yaw)
        cs, sn = math.cos(t), math.sin(t)
        corners = [
            (x + cs * u - sn * v, y + sn * u + cs * v, z)
            for u, v in [
                (-w / 2, -d / 2),
                (w / 2, -d / 2),
                (w / 2, d / 2),
                (-w / 2, d / 2),
            ]
        ]
        top = [(e, n, z + h) for e, n, _ in corners]
        self.quad(*top, color)
        for i in range(4):
            self.quad(corners[i - 1], corners[i], top[i], top[i - 1], mix(color, 0.9))

    def rings(self, x, y, z, levels, count, color, phase=0, irregular=0):
        rings = []
        for k, (dz, w, d) in enumerate(levels):
            ring = []
            for i in range(count):
                a = phase + math.tau * i / count
                factor = 1 + irregular * math.sin(i * 3.72 + k * 4 + phase)
                ring.append(
                    (x + w * factor * math.cos(a), y + d * factor * math.sin(a), z + dz)
                )
            if rings:
                prev = rings[-1]
                for i in range(count):
                    tone = mix(
                        color, 1 + irregular * 0.6 * math.cos(phase + i * 1.2 + k)
                    )
                    if w == 0:
                        self.tri(prev[i - 1], prev[i], ring[i], tone)
                    else:
                        self.quad(prev[i - 1], prev[i], ring[i], ring[i - 1], tone)
            rings.append(ring)

    def cyl(self, x, y, z, r, h, color, sides=7):
        self.rings(x, y, z, [(0, r, r), (h, r, r), (h, 0, 0)], sides, color)

    def blob(self, x, y, z, r, h, color, rng):
        self.rings(
            x,
            y,
            z,
            [
                (0, r * 0.48, r * 0.46),
                (0.31 * h, r, r * 0.93),
                (0.75 * h, r * 0.91, r * 0.78),
                (h, 0, 0),
            ],
            7,
            color,
            rng.random() * 6,
            0.15,
        )

    def render(self, name, kind):
        # Index coincident vertices of the same colour. Per-facet colours keep
        # the campus tree silhouettes faceted without a material per leaf.
        coords = np.round(np.array(self.tris).reshape(-1, 3), 4)
        coords = coords[:, [0, 2, 1]] * [1, 1, -1]
        srgb = np.asarray(self.colors) / 255
        rgb = np.rint(
            np.where(srgb < 0.04045, srgb / 12.92, ((srgb + 0.055) / 1.055) ** 2.4)
            * 255
        )
        vertices, indices = np.unique(
            np.c_[coords, rgb.repeat(3, axis=0)], axis=0, return_inverse=True
        )
        m = trimesh.Trimesh(
            vertices[:, :3],
            indices.reshape(-1, 3),
            vertex_colors=vertices[:, 3:].astype("uint8"),
            process=False,
        )
        m.update_faces(m.area_faces > 1e-6)
        m.metadata.update(asset_kind=kind, asset_id=name)
        m.vertex_normals
        return m


def surface(mesh, geom, color, lift=0.072):
    # Split every patch on the terrain's exact 5 m SW-to-NE diagonals.
    if geom.is_empty:
        return
    x0, y0, x1, y1 = geom.bounds
    sh.prepare(geom)
    for x in range(math.floor(x0 / 5) * 5, math.ceil(x1 / 5) * 5, 5):
        for y in range(math.floor(y0 / 5) * 5, math.ceil(y1 / 5) * 5, 5):
            for v in [(x + 5, y), (x, y + 5)]:
                cell = Polygon([(x, y), v, (x + 5, y + 5)])
                if not geom.intersects(cell):
                    continue
                for tri in sh.get_parts(
                    sh.constrained_delaunay_triangles(geom.intersection(cell))
                ):
                    if tri.area < 0.00004:
                        continue
                    pts = list(sh.orient_polygons(tri).exterior.coords)[:3]
                    mesh.tri(*[(a, b, grade(a, b) + lift) for a, b in pts], color)


def save(name, parts):
    scene = trimesh.Scene()
    for layer, kind, part in parts:
        obj = part.render(layer, kind)
        scene.add_geometry(obj, node_name=layer, geom_name=layer)
    content = trimesh.exchange.gltf.export_glb(scene, include_normals=True)
    digest = sha(content)
    path = OUT / f"{name}-{digest[:12]}.glb"
    path.write_bytes(content)
    return dict(
        url=path.relative_to(SCENE).as_posix(),
        sha256=digest,
        bytes=len(content),
        faces=sum(len(m.faces) for m in scene.geometry.values()),
        bounds=scene.bounds.flatten().tolist(),
    )


def tree(mesh, row):
    x, y, ident, name, kind, feet, spread, diam = row
    rng = random.Random("uo-" + str(ident))
    z = grade(x, y)
    evergreen = kind == "evgr cnf"
    h = max(4.2, min(22 if evergreen else 16.4, (feet or 28) * 0.3048))
    r = min(
        5.75 if not evergreen else 4.45, max(1.55, (spread or 20) * 0.1524), h * 0.44
    )
    radius = max(0.1, min(0.49, (diam or 11) * 0.0127))
    mesh.cyl(x, y, z - 0.14, radius, h * 0.72, (106, 85, 60))
    mesh.cyl(x, y, z - 0.21, 0.52 + radius, 0.26, (133, 111, 73), 9)
    if evergreen:
        colors = [
            (64, 100, 64),
            (71, 102, 67),
            (57, 89, 56),
            (78, 109, 62),
            (81, 110, 57),
        ]
        col = rng.choice(colors)
        for j in range(4):
            f = (1 - 0.165 * j) * rng.uniform(0.92, 1.08)
            # Stagger branch skirts to keep the firs distinct from clipped cones.
            mesh.rings(
                x,
                y,
                z + h * (0.195 + 0.146 * j),
                [
                    (0, r * f * 0.61, r * f * 0.63),
                    (0.054 * h, r * f, r * f * 0.93),
                    (0.18 * h, r * f * 0.61, r * f * 0.57),
                    (0.38 * h, 0, 0),
                ],
                7,
                mix(col, 0.92 + 0.052 * j),
                rng.random() * math.pi,
                0.187,
            )
    else:
        colors = [
            (106, 148, 67),
            (126, 155, 75),
            (86, 133, 69),
            (91, 138, 77),
            (134, 157, 84),
            (83, 124, 72),
        ]
        col = rng.choice(colors)
        if any(t in name.lower() for t in ("plum", "cherry", "magnolia")):
            col = rng.choice([(154, 160, 85), (147, 164, 99), (120, 140, 73)])
        mesh.blob(x, y, z + h * 0.35, r * 0.85, h * 0.65, col, rng)
        for j in range(3):
            a = j * math.tau / 3 + x
            mesh.blob(
                x + math.cos(a) * r * 0.48,
                y + math.sin(a) * r * 0.48,
                z + h * rng.uniform(0.26, 0.4),
                r * 0.62,
                h * rng.uniform(0.39, 0.52),
                mix(col, rng.uniform(0.89, 1.1)),
                rng,
            )


def bench(m, x, y, bearing):
    h = grade(x, y)
    yaw = math.radians(bearing)

    def part(u, v, z, w, d, t, c):
        m.prism(
            x + u * math.cos(yaw) - v * math.sin(yaw),
            y + u * math.sin(yaw) + v * math.cos(yaw),
            h + z,
            w,
            d,
            t,
            c,
            bearing,
        )

    for s in (-0.79, 0.79):
        part(s, 0, -0.06, 0.096, 0.49, 0.54, (61, 75, 69))
        part(s, 0.231, 0.39, 0.075, 0.079, 0.57, (56, 72, 69))
    for i in range(4):
        part(0, -0.194 + 0.128 * i, 0.465, 1.96, 0.11, 0.073, (177, 120 + i * 4, 72))
    for i in range(2):
        part(0, 0.23, 0.643 + i * 0.166, 1.96, 0.068, 0.13, (158, 99 + i * 12, 62))


def lamp(m, x, y):
    z = grade(x, y)
    metal = (49, 73, 65)
    m.cyl(x, y, z - 0.09, 0.19, 0.4, metal)
    m.cyl(x, y, z + 0.31, 0.084, 3.29, metal, 6)
    m.rings(
        x,
        y,
        z + 3.53,
        [(0, 0.115, 0.115), (0.17, 0.26, 0.26), (0.49, 0.23, 0.23), (0.66, 0, 0)],
        7,
        (249, 226, 176),
    )
    m.cyl(x, y, z + 3.61, 0.195, 0.09, metal)


def volleyball(ground, detail, obstacles):
    x, y = -52.4, -91.3
    sand = box(x - 10.8, y - 7.23, x + 10.8, y + 7.23)
    surface(ground, sand, (223, 203, 161))
    surface(ground, sand.buffer(0.24).difference(sand), (173, 157, 119))
    field = box(x - 8, y - 4, x + 8, y + 4)
    surface(
        ground, field.boundary.buffer(0.055, join_style="mitre"), (245, 238, 211), 0.098
    )
    z = grade(x, y)
    for dy in (-5, 5):
        a = grade(x, y + dy)
        detail.cyl(x, y + dy, a - 0.04, 0.087, z + 2.65 - a, (45, 86, 76))
        detail.cyl(x, y + dy, a, 0.129, 1.26, (56, 108, 80))
        obstacles.append([x - 0.11, y + dy - 0.11, x + 0.11, y + dy + 0.11])
    obstacles.append([x - 0.042, y - 5, x + 0.042, y + 5])
    for i in range(7):
        detail.prism(
            x,
            y,
            z + 1.47 + i * 0.16,
            0.036,
            10,
            0.057 if i == 6 else 0.022,
            (250, 245, 227) if i == 6 else (55, 76, 68),
        )
    for i in range(1, 40):
        detail.prism(x, y - 5 + i * 0.25, z + 1.47, 0.029, 0.024, 0.98, (66, 78, 68))
    return sand


def east_court(ground, detail):
    # The clinic driveway already reaches the north sidewalk. Keep its
    # original end and fan out to the rear court and a covered cycle stand.
    lot = Polygon(
        [
            (-18.7, -48.7),
            (-5.6, -48.7),
            (-5.6, -53.1),
            (7, -53.1),
            (7, -62.3),
            (-16.6, -62.3),
            (-18.7, -60.3),
        ]
    )
    surface(ground, lot, (147, 145, 132), 0.065)
    surface(ground, lot.boundary.buffer(0.118), (198, 191, 167), 0.081)
    for i in range(9):
        x = -15.6 + i * 2.66
        surface(ground, box(x, -62.15, x + 0.093, -57.6), (224, 218, 195), 0.093)
    for x in [-12.7, -7.5]:
        z = grade(x, -75)
        for dy in [-4.3, 0, 4.3]:
            detail.prism(x, -75 + dy, z - 0.3, 0.128, 0.128, 2.78, (69, 83, 76))
        detail.prism(x, -75, z + 2.45, 2.15, 10.54, 0.18, (118, 136, 130))
        for i in range(7):
            detail.prism(
                x, -79.6 + i * 1.52, z + 2.62, 2.27, 0.062, 0.065, (168, 182, 170)
            )
        for i in range(10):
            ry = -79.1 + i * 0.92
            for side in [-1, 1]:
                detail.prism(
                    x + side * 0.36, ry, z - 0.18, 0.045, 0.05, 0.92, (80, 87, 77)
                )
            detail.prism(x, ry, z + 0.73, 0.76, 0.05, 0.05, (80, 87, 77))
        surface(ground, box(x - 1.42, -80.46, x + 1.42, -69.45), (182, 176, 154))
    return lot


def beds(m, plants, rows, walk, key):
    rng = random.Random(key)
    for x, y, w, d, yaw in rows:
        bed = rotate(scale(Point(x, y).buffer(1, quad_segs=5), w, d), yaw).difference(
            walk.buffer(0.16)
        )
        surface(m, bed, (122, 96, 63), 0.068)
        surface(
            m,
            bed.boundary.buffer(0.096, quad_segs=1, join_style="bevel"),
            (158, 139, 100),
            0.088,
        )
        places = []
        for i in range(int(w * d * 22)):
            px = x + rng.uniform(-1, 1) * max(w, d)
            py = y + rng.uniform(-1, 1) * max(w, d)
            if not bed.contains(Point(px, py)) or any(
                math.dist([px, py], p) < 0.62 for p in places
            ):
                continue
            places.append([px, py])
            z = grade(px, py)
            h = rng.uniform(0.37, 0.83)
            plants.blob(
                px,
                py,
                z + 0.02,
                0.48,
                h,
                rng.choice(
                    [(96, 126, 55), (84, 119, 65), (83, 110, 57), (118, 137, 62)]
                ),
                rng,
            )
            if i % 3 == 0:
                plants.blob(
                    px + 0.04,
                    py,
                    z + h * 0.81,
                    0.21,
                    0.21,
                    rng.choice([(237, 192, 72), (221, 131, 98), (237, 222, 183)]),
                    rng,
                )


def make_site(key, site):
    for name, digest in site["sources"].items():
        if sha((SCENE / (name + "-review") / "site.glb").read_bytes()) != digest:
            raise ValueError("Re-register landscape for " + name)
    ground = Mesh()
    detail = Mesh()
    plants = Mesh()
    obs = []
    ribbons = [
        LineString(path).buffer(width / 2, quad_segs=4) for width, path in site["paths"]
    ]
    walk = (
        sh.union_all(ribbons, grid_size=0.004)
        .buffer(0.64, quad_segs=3)
        .buffer(-0.64, quad_segs=3)
        .simplify(0.028)
    )
    surface(ground, walk, (204, 192, 163) if key == "quad" else (199, 190, 166))
    # A darker aggregate border gives the pavement a visible edge in overview.
    surface(
        ground, walk.buffer(0.15, quad_segs=2).difference(walk), (167, 154, 128), 0.072
    )
    for w, path in site["paths"]:
        line = LineString(path)
        for dist in np.arange(2.25, line.length - 0.83, 3.2):
            a, b = line.interpolate(dist - 0.14), line.interpolate(dist + 0.14)
            dx, dy = (b.x - a.x) / 0.28, (b.y - a.y) / 0.28
            p = line.interpolate(dist)
            if (
                any(p.distance(q) < 0.68 for q in ribbons if not q.covers(p))
                or sum(q.covers(p) for q in ribbons) > 1
            ):
                continue
            strip = LineString(
                [
                    (p.x - dy * w * 0.482, p.y + dx * w * 0.482),
                    (p.x + dy * w * 0.482, p.y - dx * w * 0.482),
                ]
            )
            surface(
                ground, strip.buffer(0.025, cap_style="flat"), (170, 160, 139), 0.086
            )
    for x, y, a in site["benches"]:
        pad = rotate(box(x - 1.35, y - 0.76, x + 1.35, y + 0.76), a)
        nearest = sh.shortest_line(Point(x, y), walk)
        if nearest.length < 5:
            pad = sh.union_all([pad, nearest.buffer(0.79, quad_segs=2)])
        surface(ground, pad.difference(walk.buffer(0.143)), (184, 172, 148))
        bench(detail, x, y, a)
        obs.append(list(rotate(box(x - 0.98, y - 0.25, x + 0.98, y + 0.25), a).bounds))
    for x, y in site["lights"]:
        lamp(detail, x, y)
        obs.append([x - 0.11, y - 0.11, x + 0.11, y + 0.11])
    beds(ground, plants, site["beds"], walk, key)
    if key == "carson":
        volleyball(ground, detail, obs)
        east_court(ground, detail)
        for x in [-12.7, -7.5]:
            for y in [-79.3, -75, -70.7]:
                obs.append([x - 0.11, y - 0.11, x + 0.11, y + 0.11])
    for rect in obs:
        if walk.intersection(box(*rect)).area > 0.001:
            raise ValueError(("obstacle on path", rect))
    pieces = []

    def tile(part, name, kind):
        if not part.tris:
            return
        if len(part.tris) > 2050:
            center = np.array(part.tris).mean(axis=1)
            ids = np.argsort(
                center[:, np.argmax(np.ptp(center[:, :2], axis=0))], kind="stable"
            )
            for i, group in enumerate(np.array_split(ids, 2)):
                item = Mesh()
                item.tris = [part.tris[j] for j in group]
                item.colors = [part.colors[j] for j in group]
                tile(item, name + str(i), kind)
            return
        row = save(name, [(name, kind, part)])
        if row["bytes"] > 265000:
            raise ValueError("Scenery tile too large")
        pieces.append(row)

    # Keep whole trees together, even at the edge of a visible cell.
    trees = defaultdict(list)
    for row in site["trees"]:
        if walk.distance(Point(row[:2])) < 0.5:
            raise ValueError("Tree on walk")
        x, y = row[:2]
        cell = (math.floor(x / 55), math.floor(y / 55))
        trees[cell].append(row)
    for i, group in enumerate(trees.values()):
        # Partition at tree boundaries, so no partial crowns appear during loading.
        part = Mesh()
        number = 0
        trunks = []
        for row in group:
            unit = Mesh()
            tree(unit, row)
            if len(part.tris) + len(unit.tris) > 2000:
                tile(part, key + f"-grove-{i}-{number}", "vegetation")
                pieces[-1]["trunks"] = trunks
                part = Mesh()
                number += 1
                trunks = []
            trunks.append(
                [row[0], row[1], round(max(0.1, min(0.49, (row[7] or 11) * 0.0127)), 3)]
            )
            part.tris.extend(unit.tris)
            part.colors.extend(unit.colors)
        tile(part, key + f"-grove-{i}-{number}", "vegetation")
        pieces[-1]["trunks"] = trunks
    tile(plants, key + "-border-", "vegetation")
    paving = save(
        key + "-walks",
        [
            (key + "-court-walks", "landscape-surface", ground),
            (key + "-court-furniture", "landscape-detail", detail),
        ],
    )
    segments = sh.union_all([LineString(points) for _, points in site["paths"]])
    lines = []
    for segment in sh.get_parts(segments):
        if segment.length < 0.05:
            continue
        line = sh.segmentize(segment, 6)
        lines.append(np.round(line.coords, 4).tolist())
    print(
        key,
        len(site["trees"]),
        "trees",
        round(walk.area),
        "paving",
        round(segments.length),
        "m",
        len(pieces),
        "tiles",
        paving["bytes"],
        "ground",
        sum(r["bytes"] for r in pieces),
        "foliage",
        flush=True,
    )
    return dict(
        id=key,
        foundation=FOUNDATION,
        sources=list(site["sources"].values()),
        ground=paving,
        tiles=pieces,
        treeCount=len(site["trees"]),
        boxes=np.round(obs, 3).tolist(),
        lines=lines,
        anchors=site["anchors"],
    )


def main():
    OUT.mkdir(exist_ok=True)
    sites = json.loads(META.read_bytes())["sites"]
    data = [make_site(k, v) for k, v in sites.items()]
    (APP / "data/campus-groves.json").write_bytes(
        (json.dumps(data, indent=2) + "\n").encode()
    )


if __name__ == "__main__":
    main()
