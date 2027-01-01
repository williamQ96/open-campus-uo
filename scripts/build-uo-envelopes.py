# SPDX-License-Identifier: Apache-2.0
"""Fit additive facade and roof details to the eight UO site meshes.

Run with Python 3.12, NumPy and Shapely 2.1. Coordinates stay in metres
east/north/up until export. No site mesh, finish overlay or path is rewritten.
"""

from pathlib import Path
from collections import defaultdict, Counter
import gzip
import hashlib
import json
import math
import numpy as np
import shapely as sh

APP = Path(__file__).resolve().parents[1] / "apps/web-preview"
SCENE = APP / "public/scene"
DATA = APP / "data"
SITES = {
    "knight": ("knight-library-terrace", "roof-6684e091"),
    "annex": ("gerlinger-site", "roof-f0b575d6"),
    "museum": ("museum-exterior", "roof-16751515"),
    "music": ("frohnmayer-exterior", "roof-e4a5429f"),
    "ess": ("athletic-exterior", "roof-a5ff3d5a"),
    "rec": ("athletic-exterior", "roof-af9a4442"),
    "tennis": ("campus-frontage", "roof-a55aea46"),
    "emu": ("emu-green", "roof-266f13fd"),
}
WALLS = {
    "knight": [(116, 56, 40), (124, 41, 23), (85, 28, 19)],
    "annex": [(57, 22, 17), (58, 23, 18)],
    "museum": [(74, 24, 14), (50, 18, 13), (52, 18, 10)],
    "music": [(86, 31, 21)],
    "ess": [(166, 167, 156)],
    "rec": [(148, 82, 63)],
    "tennis": [(97, 104, 91)],
    "emu": [(124, 67, 52), (149, 89, 69)],
}


def read(p):
    return json.loads(p.read_bytes())


def sha(data):
    return hashlib.sha256(data).hexdigest()


def mesh(key):
    site, bid = SITES[key]
    path = SCENE / (site + "-review")
    f = (path / "site.glb").read_bytes()
    meta = read(path / "site.json")
    if (
        sha(f) != meta["sha256"]
        or sha(f) != read(DATA / "finish-atlas.json")["buildings"][bid]["sha"]
    ):
        raise ValueError("Site changed: " + bid)
    record = next(
        b for b in meta.get("buildings", [meta.get("building")]) if b["id"] == bid
    )
    end = 20 + int.from_bytes(f[12:16], "little")
    g = json.loads(f[20:end])

    def val(i):
        ac = g["accessors"][i]
        v = g["bufferViews"][ac["bufferView"]]
        return np.frombuffer(
            f,
            offset=end + 8 + v.get("byteOffset", 0) + ac.get("byteOffset", 0),
            dtype={5126: "<f4", 5123: "<u2", 5125: "<u4", 5121: "u1"}[
                ac["componentType"]
            ],
            count=ac["count"] * {"VEC3": 3, "VEC4": 4, "SCALAR": 1}[ac["type"]],
        ).reshape(ac["count"], -1)

    pr = next(i for i in g["meshes"] if i["name"] == bid)["primitives"][0]
    faces = val(pr["indices"]).reshape(-1, 3)
    points = val(pr["attributes"]["POSITION"]).astype(float)
    a = points[faces][:, :, [0, 2, 1]] * [1, -1, 1]
    cl = val(pr["attributes"]["COLOR_0"])[faces[:, 0], :3]
    n = np.cross(a[:, 1] - a[:, 0], a[:, 2] - a[:, 0])
    ar = np.linalg.norm(n, axis=1)
    n /= np.maximum(1e-18, ar[:, None])
    return a, cl, n, ar / 2, record


def ground(field, points):
    uv = (points - [field["min_east_m"], field["min_north_m"]]) / field["spacing_m"]
    x, y = uv.astype(int).T
    u, v = (uv % 1).T
    z = field["array"]
    return (z[y, x] * (1 - u) + z[y, x + 1] * u) * (1 - v) + (
        z[y + 1, x] * (1 - u) + z[y + 1, x + 1] * u
    ) * v


class Surfaces:
    def __init__(self, meshes):
        self.field = read(SCENE / "heightfield.json")
        self.field["array"] = np.array(self.field["heights_m"]).reshape(
            self.field["ny"], -1
        )
        self.triangles = np.concatenate(
            [a[(n[:, 2] > 0.25) & (ar > 1)] for a, c, n, ar, r in meshes.values()]
        )
        self.index = sh.STRtree(sh.polygons(self.triangles[:, :, :2]))

    def grade(self, points):
        heights = ground(self.field, points)
        i, j = self.index.query(sh.points(points), predicate="intersects")
        np.maximum.at(heights, i, self.triangles[j, :, 2].max(axis=1))
        return heights


def wall_runs(key, source, surfaces):
    # Sample beside each true mesh edge, clipping off attached wings,
    # windows, masonry screens, entrance canopies and neighbouring terraces.
    tris, rgb, norm, areas, record = source
    body = np.logical_or.reduce([(rgb == color).all(1) for color in WALLS[key]])
    planes = defaultdict(list)
    for i in np.flatnonzero(body & (np.abs(norm[:, 2]) < 0.001) & (areas > 0.5)):
        angle = round(math.atan2(norm[i, 1], norm[i, 0]), 5)
        outward = np.array([math.cos(angle), math.sin(angle)])
        planes[angle, round(tris[i, 0, :2] @ outward, 2)].append(i)
    center = tris.mean(1)
    for (angle, d), ix in planes.items():
        if sum(areas[ix]) < 14:
            continue
        outward = np.array([math.cos(angle), math.sin(angle)])
        right = np.array([-outward[1], outward[0]])
        verts = tris[ix]
        proj = np.stack((verts[:, :, :2] @ right, verts[:, :, 2]), axis=-1)
        wall = sh.union_all(sh.polygons(proj), grid_size=0.005)
        depth = center[:, :2] @ outward - d
        trim = (
            (depth > 0.002)
            & (depth < 0.86)
            & (np.abs(norm[:, 2]) < 0.4)
            & (~body)
            & (areas > 0.035)
        )
        obstacles = tris[trim]
        os = obstacles[:, :, :2] @ right
        for patch in sh.get_parts(wall):
            if patch.area < 15:
                continue
            start, bottom, end, top = patch.bounds
            if end - start < 3.4:
                continue
            count = math.ceil((end - start) / 0.26)
            edges = np.linspace(start, end, count + 1)
            u = (edges[:-1] + edges[1:]) / 2
            points = u[:, None] * right + outward * d
            base = np.maximum(surfaces.grade(points + outward * 0.34), bottom)
            # A wall may have several roof heights, or a sawtooth gable.
            lines = sh.linestrings(
                np.stack(
                    [
                        np.stack([u, u * 0 + y], axis=1)
                        for y in [bottom - 0.1, top + 0.1]
                    ],
                    axis=1,
                )
            )
            cuts = sh.bounds(sh.intersection(lines, patch))
            base = np.maximum(base, cuts[:, 1])
            heights = cuts[:, 3]
            if key == "tennis":
                heights = np.minimum(heights, 17.91)
            blocked = (heights - base < 2.5) | ~np.isfinite(heights)
            if key != "tennis":
                for left, r, low, hi in zip(
                    os.min(1),
                    os.max(1),
                    obstacles[:, :, 2].min(1),
                    obstacles[:, :, 2].max(1),
                ):
                    if hi - low < 0.32 or r - left > 14:
                        continue
                    blocked |= (
                        (u >= left - 0.12)
                        & (u <= r + 0.12)
                        & (base < hi)
                        & (heights > low)
                    )
            for door in record.get("entrances", []):
                pos = np.array(door["position_enu_m"])
                if abs(pos @ outward - d) < 1.5:
                    blocked |= (
                        abs(u - pos @ right) < door.get("width_m", 2.4) / 2 + 0.65
                    )
            cells = np.stack(
                [
                    blocked,
                    np.round(heights, 1),
                    np.where(
                        base > ground(surfaces.field, points) + 1.8,
                        np.round(base, 1),
                        -1,
                    ),
                ],
                axis=1,
            )
            breaks = np.flatnonzero(np.any(np.diff(cells, axis=0) != 0, axis=1)) + 1
            for seg in np.split(np.arange(count), breaks):
                i = seg[0]
                j = seg[-1] + 1
                if blocked[i] or edges[j] - edges[i] < 3.6:
                    continue
                low = base[seg].max()
                high = heights[seg].min()
                if high - low < 2.65:
                    continue
                yield (
                    right * edges[i] + outward * d,
                    right * edges[j] + outward * d,
                    low,
                    high,
                )


# Each detail uses outward-facing quads. Reveal sides, sloped caps and
# recessed lights are real surfaces so silhouettes survive an oblique view.
STONE = (218, 202, 174)
CAP = (206, 199, 182)
SAND = (185, 168, 141)
DARK = (62, 66, 61)
BRONZE = (108, 94, 74)
SLATE = (91, 104, 105)
ZINC = (168, 175, 171)
SHADOW = (53, 61, 58)
GLASS = [(54, 88, 94), (62, 100, 106), (71, 105, 108), (58, 91, 99), (74, 110, 113)]
UP = np.array([0.0, 0.0, 1.0])


class Kit:
    def __init__(self):
        self.faces = []
        self.colors = []
        self.counts = Counter()

    def quad(self, a, b, c, d, color):
        self.faces.append((a, b, c, d))
        self.colors.append(color)

    def encode(self):
        # Convert ENU to the viewer's right-handed Y-up coordinates.
        v = np.asarray(self.faces)[:, :, [0, 2, 1]] * [1, 1, -1]
        v = np.round(v, 4).astype("<f4")
        n = np.cross(v[:, 1] - v[:, 0], v[:, 3] - v[:, 0])
        if not np.isfinite(v).all() or np.any(np.linalg.norm(n, axis=1) < 0.00001):
            raise ValueError("Unsupported or degenerate panel")
        n /= np.linalg.norm(n, axis=1, keepdims=True)
        srgb = np.asarray(self.colors) / 255
        rgb = np.rint(
            255
            * np.where(srgb <= 0.04045, srgb / 12.92, ((srgb + 0.055) / 1.055) ** 2.4)
        )
        rgba = np.c_[rgb, np.full(len(rgb), 255)].astype("u1")
        return (
            v.tobytes()
            + n.repeat(4, axis=0).tobytes()
            + rgba.repeat(4, axis=0).tobytes()
        )


class Plane:
    def __init__(self, kit, origin, x, y=UP):
        self.kit = kit
        self.o = np.asarray(origin)
        self.x = x
        self.y = y
        self.normal = np.cross(x, y)

    def rect(self, u, v, w, h, z, tint, back=None, edge=None):
        a = self.o + u * self.x + v * self.y + z * self.normal
        b = a + w * self.x
        c = b + h * self.y
        d = a + h * self.y
        self.kit.quad(a, b, c, d, tint)
        if back is None:
            return
        shift = (back - z) * self.normal
        for start, end in [(a, b), (b, c), (c, d), (d, a)]:
            self.kit.quad(
                start + shift, end + shift, end, start, tint if edge is None else edge
            )


def window(w, u, z, width, height, frame, tone, divisions=2, lintel=False):
    r = w.rect
    # Narrow shadow joint, stone sill, inset glass, transoms and mullions.
    r(u - 0.075, z - 0.065, width + 0.15, height + 0.16, 0.022, SHADOW)
    r(u, z, width, height, 0.05, GLASS[tone % len(GLASS)])
    r(u, z + height * 0.72, width, height * 0.28, 0.056, GLASS[(tone + 2) % len(GLASS)])
    for x in [u - 0.04, u + width - 0.035]:
        r(x, z, 0.075, height, 0.115, frame)
    for i in range(1, divisions):
        r(u + width * i / divisions - 0.032, z, 0.064, height, 0.091, frame)
    r(u, z + 0.72 * height - 0.034, width, 0.068, 0.096, frame)
    r(u - 0.11, z - 0.1, width + 0.22, 0.12, 0.198, frame, -0.015)
    r(
        u - 0.09,
        z + height - 0.015,
        width + 0.18,
        0.16 if lintel else 0.075,
        0.133,
        frame,
        -0.015 if lintel else None,
    )
    w.kit.counts["lights"] += 1


def library(w, length, foot, head):
    # Side stacks: paired punched lights, string courses, vertical brick
    # piers. The existing monumental front and garden glazing stay intact.
    r = w.rect
    h = head - foot
    floors = max(1, round((h - 0.6) / 4.2))
    rise = (h - 0.72) / floors
    cols = max(1, round(length / 3.95))
    span = length / cols
    r(0.03, head - 0.42, length - 0.06, 0.25, 0.21, STONE, -0.012)
    r(0.05, head - 0.66, length - 0.1, 0.15, 0.112, (136, 83, 60), -0.01)
    for i in range(floors):
        z = head - 0.72 - (i + 1) * rise
        if i < floors - 1:
            r(0.04, z - 0.13, length - 0.08, 0.19, 0.111, SAND, -0.01)
        for j in range(cols):
            width = min(2.38, span * 0.6)
            window(
                w,
                span * (j + 0.5) - width * 0.5,
                z + 0.18 * rise,
                width,
                0.66 * rise,
                STONE,
                2 * j + i,
                3 if width > 2.22 else 2,
                True,
            )
    for j in range(1, cols, 2):
        x = span * j
        r(x - 0.2, foot + 0.05, 0.4, h - 0.62, 0.185, (172, 100, 73), -0.01)
        r(x - 0.246, head - 0.89, 0.492, 0.28, 0.208, SAND, 0.1)


def gym(w, length, foot, head, key):
    r = w.rect
    h = head - foot
    annex = key == "annex"
    rec = key == "rec"
    metal = key == "tennis"
    cols = max(1, round(length / (6.25 if rec else 5.4)))
    span = length / cols
    pier = (
        (135, 79, 61)
        if annex
        else (181, 172, 153)
        if key == "ess"
        else (187, 111, 84)
        if rec
        else (133, 143, 131)
    )
    trim = STONE if annex else ZINC
    r(0.03, head - 0.49, length - 0.06, 0.37, 0.2, trim, -0.014)
    r(0.04, head - 0.68, length - 0.08, 0.14, 0.093, SLATE, -0.01)
    if h > 5:
        r(
            0.04,
            foot + 0.07,
            length - 0.08,
            0.46,
            0.119,
            SAND if annex else ZINC,
            -0.015,
        )
    glazed = min(2.12 if annex else 2.65, h * 0.36)
    sill = head - 0.96 - glazed
    for i in range(cols):
        mid = span * (i + 0.5)
        width = span * (0.66 if annex else 0.84)
        if metal:
            # Corrugated metal already runs up the twin gables. Keep the court
            # faces quiet and carry a continuous eaves gutter on all four sides.
            r(
                mid - span * 0.445,
                head - 1.68,
                span * 0.89,
                0.81,
                0.144,
                (99, 119, 115),
                0.06,
            )
            if h > 5:
                r(
                    mid - span * 0.453,
                    foot + 0.75,
                    span * 0.906,
                    h - 2.69,
                    0.083,
                    (160 + i % 3 * 3, 164 + i % 3 * 3, 146),
                )
                for j in range(1, 7):
                    r(
                        mid - span * 0.45 + j * span * 0.129,
                        foot + 0.75,
                        0.045,
                        h - 2.68,
                        0.126,
                        (132, 141, 128),
                    )
            for j in range(3):
                r(
                    mid - span * 0.44,
                    head - 1.54 + j * 0.215,
                    span * 0.88,
                    0.063,
                    0.169,
                    ZINC,
                )
        else:
            window(
                w, mid - width / 2, sill, width, glazed, trim if annex else SLATE, i, 4
            )
        if h > 6.4 and not metal:
            r(mid - span * 0.5 + 0.1, sill - 0.38, span - 0.2, 0.18, 0.12, pier, -0.01)
            if rec and h > 8.6:
                window(
                    w,
                    mid - width / 2,
                    foot + 1.13,
                    width,
                    min(3.76, sill - foot - 2.1),
                    SLATE,
                    i + 3,
                    4,
                )
            elif key == "ess" and h > 7.5:
                window(w, mid - span * 0.26, foot + 1.26, span * 0.52, 2.18, CAP, i, 3)
            elif annex:
                # Blind masonry panels between projecting brick piers.
                r(
                    mid - span * 0.43,
                    foot + 0.62,
                    span * 0.86,
                    sill - foot - 1.14,
                    0.022,
                    (122 + 4 * (i % 2), 72, 59),
                )
                for j in range(2):
                    r(
                        mid - span * 0.425,
                        foot + 1.04 + j * 0.17,
                        span * 0.85,
                        0.06,
                        0.054,
                        (155, 96, 74),
                    )
                if h > 10:
                    for side in [-1, 1]:
                        r(
                            mid + side * span * 0.38 - 0.053,
                            foot + 1.54,
                            0.106,
                            sill - foot - 2.41,
                            0.115,
                            (147, 87, 65),
                            0.018,
                        )
                    r(
                        mid - span * 0.42,
                        foot + 2.42,
                        span * 0.84,
                        0.18,
                        0.182,
                        (171, 124, 95),
                        0.022,
                    )
    for j in range(cols + 1):
        x = min(length - 0.18, max(0.18, span * j))
        width = 0.25 if metal else 0.335
        r(x - width / 2, foot + 0.03, width, h - 0.49, 0.218, pier, -0.016)
        if not metal:
            r(x - width * 0.53, head - 0.94, width * 1.06, 0.34, 0.225, trim, 0.135)


def gallery(w, length, foot, head):
    # Blind recessed brick bays rather than vision glass into the galleries.
    h = head - foot
    r = w.rect
    cols = max(1, round(length / 4.35))
    step = length / cols
    r(0.04, head - 0.38, length - 0.08, 0.31, 0.224, SAND, -0.01)
    r(0.03, head - 0.6, length - 0.06, 0.13, 0.148, (111, 54, 41), -0.014)
    r(0.04, foot + 0.09, length - 0.08, 0.33, 0.16, SAND, -0.014)
    for i in range(cols):
        mid = (i + 0.5) * step
        width = step - 0.68
        r(mid - width / 2, foot + 0.55, width, h - 1.34, 0.024, (137, 67, 48))
        for side in [-1, 1]:
            r(
                mid + side * (width * 0.5 + 0.085) - 0.08,
                foot + 0.44,
                0.16,
                h - 0.97,
                0.159,
                (153, 74, 48),
                -0.016,
            )
        if h > 4.8:
            r(mid - width * 0.5, head - 2.75, width, 0.16, 0.11, SAND, -0.015)
            r(mid - width * 0.5, head - 2.91, width, 0.1, 0.096, (104, 54, 39))
            for dx in [-0.32, 0, 0.32]:
                center = (
                    w.o
                    + w.x * (mid + width * dx)
                    + UP * (head - 1.74)
                    + w.normal * 0.069
                )
                for k, color in [
                    (1, SAND),
                    (0.72, (103, 50, 36)),
                    (0.46, (188, 109, 70)),
                ]:
                    c = center + w.normal * ((1 - k) * 0.045)
                    x = w.x * min(width * 0.147, 0.52) * k
                    z = UP * 0.68 * k
                    w.kit.quad(c - z, c + x, c + z, c - x, color)
            for j in range(1, int((h - 3.6) / 0.82)):
                r(
                    mid - width * 0.5,
                    foot + 0.62 + j * 0.82,
                    width,
                    0.048,
                    0.055,
                    (161, 87, 65),
                )
    w.kit.counts["blind_bays"] += cols


def studios(w, length, foot, head, key):
    r = w.rect
    h = head - foot
    union = key == "emu"
    frame = ZINC if union else STONE
    levels = max(1, round((h - 0.55) / (4.05 if union else 3.82)))
    rise = (h - 0.6) / levels
    cols = max(1, round(length / (4.65 if union else 3.33)))
    step = length / cols
    r(0.03, head - 0.31, length - 0.06, 0.246, 0.176, frame, -0.02)
    r(0.03, head - 0.47, length - 0.06, 0.124, 0.128, BRONZE, -0.02)
    for i in range(levels):
        z = head - 0.61 - rise * (i + 1)
        if union:
            r(0.03, z + 0.11, length - 0.06, 0.17, 0.127, frame, -0.012)
        for j in range(cols):
            mid = step * (j + 0.5)
            width = step * (0.76 if union else 0.53)
            window(
                w,
                mid - width / 2,
                z + 0.2 * rise,
                width,
                rise * 0.6,
                frame,
                j + 2 * i,
                3 if union else 2,
            )
            if not union:
                r(
                    mid - width * 0.5 - 0.125,
                    z + rise * 0.8 + 0.092,
                    width + 0.25,
                    0.17,
                    0.136,
                    (128, 64, 49),
                    -0.01,
                )
            if union and i == 0:
                r(
                    mid - width * 0.5 - 0.09,
                    z + 0.8 * rise + 0.135,
                    width + 0.18,
                    0.08,
                    0.45,
                    SLATE,
                    -0.01,
                )


# Original vertex colours identify roof membranes, keeping terraces and
# historic ornamental roofs separate even where they share an elevation.
ROOFS = {
    "knight": ["afaea9"],
    "annex": ["7a796f", "565547", "736d56"],
    "museum": ["7c7668"],
    "music": ["797363", "342924"],
    "ess": ["606464", "d1d3d0"],
    "rec": ["b7b9b4"],
    "tennis": ["7d826f"],
    "emu": ["babbb3"],
}
ROOF_TONES = {
    "knight": (168, 164, 151),
    "annex": (162, 159, 143),
    "museum": (169, 158, 139),
    "music": (168, 156, 141),
    "ess": (155, 160, 155),
    "rec": (186, 187, 180),
    "tennis": (158, 165, 150),
    "emu": (183, 184, 176),
}


def service_bank(w, x, y, width, height, lights):
    # Paired low curbs. Individual dividers and hood edges make the height
    # legible at walking distance without filling the roofs with large plant.
    r = w.rect
    r(x - 0.18, y - 0.18, width + 0.36, height + 0.36, 0.079, (119, 117, 107))
    r(x, y, width, height, 0.335, CAP, 0.035, SLATE)
    if lights:
        r(
            x + 0.11,
            y + 0.11,
            width - 0.22,
            height - 0.22,
            0.424,
            (98, 135, 140),
            0.329,
            BRONZE,
        )
        count = max(2, round(width / 1.54))
        for i in range(1, count):
            r(x + width * i / count - 0.058, y, 0.116, height, 0.472, CAP, 0.421)
        r(x, y + height * 0.5 - 0.05, width, 0.1, 0.451, ZINC, 0.413)
    else:
        r(
            x + 0.05,
            y + 0.05,
            width - 0.1,
            height - 0.1,
            0.81,
            ZINC,
            0.33,
            (113, 123, 118),
        )
        r(
            x - 0.04,
            y - 0.04,
            width + 0.08,
            height + 0.08,
            0.879,
            (185, 190, 184),
            0.808,
        )
        count = max(1, round(width / 2.05))
        for i in range(count):
            x0 = x + (i + 0.07) * width / count
            r(x0, y + 0.17, 0.86 * width / count, height - 0.34, 0.898, SLATE)
            for j in range(1, 5):
                r(
                    x0,
                    y + 0.17 + j * (height - 0.34) / 5,
                    0.86 * width / count,
                    0.076,
                    0.927,
                    (142, 153, 145),
                )
    w.kit.counts["roof_groups"] += 1


def roof_field(kit, key, plane, poly, pitched):
    # All measurements are in the plane of the surface, including gables.
    if poly.area < 31:
        return
    kit.counts["roof_fields"] += 1
    rect = plane.rect
    tint = np.array(ROOF_TONES[key]) + int(round(plane.o[2] * 5) % 11) - 5
    if pitched and key == "music":
        tint = np.array([135, 100, 79])
    inset = sh.buffer(poly, -0.32, join_style="mitre")
    if inset.is_empty:
        return
    # Inset the field, preserving the outer cap. Subdivide the triangulation
    # at edge midpoints to avoid coincident diagonals and degenerate quads.
    for triangle in sh.get_parts(sh.constrained_delaunay_triangles(inset)):
        if triangle.area < 0.013:
            continue
        xyz = np.array(sh.orient_polygons(triangle).exterior.coords)[:3]
        q = (
            plane.o
            + xyz[:, 0, None] * plane.x
            + xyz[:, 1, None] * plane.y
            + 0.046 * plane.normal
        )
        center = q.mean(0)
        for i, a in enumerate(q):
            kit.quad(
                a, (a + q[(i + 1) % 3]) * 0.5, center, (a + q[(i - 1) % 3]) * 0.5, tint
            )
    if not pitched:
        for ring in [poly.exterior, *poly.interiors]:
            for a, b in zip(ring.coords, list(ring.coords)[1:]):
                delta = np.subtract(b, a)
                length = np.linalg.norm(delta)
                if length < 1.4:
                    continue
                vector = (plane.x * delta[0] + plane.y * delta[1]) / length
                p = Plane(
                    kit,
                    plane.o + a[0] * plane.x + a[1] * plane.y,
                    vector,
                    np.cross(plane.normal, vector),
                )
                p.rect(0, -0.095, length, 0.31, 0.25, tint + 20, -0.04, tint - 28)
    x0, y0, x1, y1 = poly.bounds
    pitch = 2.12 if pitched else 5.65
    seam = tint - (32 if pitched else 19)
    for axis in [0] if pitched else [0, 1]:
        start, end = (y0, y1) if axis else (x0, x1)
        positions = np.arange(start + pitch, end - 0.5, pitch if not axis else 9.8)
        for v in positions:
            line = sh.LineString([(x0, v), (x1, v)] if axis else [(v, y0), (v, y1)])
            for item in sh.get_parts(line.intersection(inset)):
                if item.length < 2.3:
                    continue
                xx, yy, xx1, yy1 = item.bounds
                rect(xx, yy, xx1 - xx or 0.081, yy1 - yy or 0.082, 0.069, seam)
    if pitched or poly.area < 255:
        return
    # Keep features clear of holes, stair towers and the perimeter.
    width = 7.2 if poly.area > 410 else 4.25
    depth = 2.45
    room = poly.buffer(-1.1)
    slots = []
    for cx in np.arange(x0 + width / 2 + 1.45, x1 - width / 2, 2.5):
        for cy in np.arange(y0 + depth / 2 + 1.45, y1 - depth / 2, 2.5):
            if room.contains(
                sh.box(cx - width / 2, cy - depth / 2, cx + width / 2, cy + depth / 2)
            ):
                slots.append((cx, cy))
    if not slots:
        return
    target = (x0 * 0.6 + x1 * 0.4, y0 * 0.38 + y1 * 0.62)
    first = min(slots, key=lambda xy: math.dist(xy, target))
    light = key in ("emu", "knight", "music", "rec")
    service_bank(plane, first[0] - width / 2, first[1] - depth / 2, width, depth, light)
    if poly.area > 970:
        second = max(slots, key=lambda xy: math.dist(first, xy))
        if math.dist(first, second) > 13:
            service_bank(
                plane,
                second[0] - width / 2,
                second[1] - depth / 2,
                width * 0.84,
                depth,
                False,
            )
    if poly.area > 1550:
        for dy in [-5, 5]:
            cx, cy = first[0], first[1] + dy
            if room.contains(
                sh.box(cx - width / 2, cy - depth / 2, cx + width / 2, cy + depth / 2)
            ):
                service_bank(plane, cx - width / 2, cy - depth / 2, width, depth, light)
                break


def roofs(kit, key, source):
    a, c, n, ar, _ = source
    body = np.logical_or.reduce(
        [(c == list(bytes.fromhex(col))).all(1) for col in ROOFS[key]]
    )
    groups = defaultdict(list)
    for i in np.flatnonzero(body & (n[:, 2] > 0.79) & (ar > 0.005)):
        normal = n[i]
        groups[
            (
                *np.round(normal, 3),
                round(a[i, 0, 2] - a[i, 0, :2] @ (-normal[:2] / normal[2]), 1)
                if normal[2] < 0.9999
                else round(a[i, 0, 2], 2),
            )
        ].append(i)
    for ix in groups.values():
        if sum(ar[ix]) < 31:
            continue
        j = max(ix, key=lambda i: ar[i])
        normal = n[j]
        pitched = normal[2] < 0.9999
        x = np.array([1.0, 0.0, -normal[0] / normal[2]])
        x /= np.linalg.norm(x)
        y = np.cross(normal, x)
        plane = Plane(kit, a[j, 0], x, y)

        def local(tris):
            v = tris - plane.o
            return np.stack((v @ x, v @ y), axis=-1)

        coords = local(a[ix])
        field = sh.union_all(sh.polygons(coords), grid_size=0.004)
        if not pitched:
            # Clip the lower fields against the next storey, skylights and roof plant.
            above = a[
                (a[:, :, 2].max(1) > plane.o[2] + 0.16) & (n[:, 2] > 0.15) & (ar > 0.08)
            ]
            if len(above):
                covers = sh.union_all(sh.polygons(local(above)), grid_size=0.004)
                field = field.difference(covers.buffer(0.15))
        for poly in sh.get_parts(field.simplify(0.06)):
            if poly.geom_type == "Polygon":
                roof_field(kit, key, plane, sh.orient_polygons(poly), pitched)


def accents(kit, key, record):
    # Short segments and solid walls below an existing clerestory are not
    # candidates for the full-height wall pass.
    def side(a, b):
        delta = np.subtract(b, a)
        length = np.linalg.norm(delta)
        return Plane(kit, np.r_[a, 0], np.r_[delta / length, 0]), length

    if key == "knight":
        # Follow the small facets of the west reading-room pavilion.
        ring = record["footprint_enu_m"]
        for a, b in zip(ring, ring[1:]):
            if max(a[0], b[0]) > -599 or min(a[1], b[1]) < -248.81:
                continue
            w, length = side(b, a)
            if length >= 3.6:
                continue
            for z in (6.36, 10.74, 15.82):
                w.rect(0.01, z, length - 0.02, 0.215, 0.155, STONE, -0.025)
            if length > 1.67:
                for z in (6.95, 11.56):
                    width = min(1.63, length - 0.6)
                    window(w, (length - width) * 0.5, z, width, 3.25, STONE, 1, 2)

    if key == "music":
        # Opaque performance volume: fluted brick pilasters, alternating
        # recessed piers and two courses of precast stone below the high lights.
        for a, b, count in [
            ((-562.531, -439.98), (-562.572, -460.25), 6),
            ((-546.35, -440.091), (-562.531, -439.98), 5),
        ]:
            w, length = side(a, b)
            step = length / count
            w.rect(0.02, 12.15, length - 0.04, 0.53, 0.18, SAND, -0.014)
            w.rect(0.02, 20.82, length - 0.04, 0.22, 0.19, STONE, -0.014)
            for i in range(count):
                x = i * step
                w.rect(x + 0.16, 12.71, step - 0.32, 8.1, 0.036, (145, 79, 60))
                for j in range(3):
                    w.rect(
                        x + 0.28,
                        13.25 + 0.19 * j,
                        step - 0.56,
                        0.082,
                        0.066,
                        (183, 117, 88),
                    )
                for dx in [-0.22, 0, 0.22]:
                    w.rect(
                        x + step * 0.5 + dx - 0.055,
                        16.27,
                        0.11,
                        3.54 - abs(dx) * 4,
                        0.096,
                        (181, 104, 75),
                        0.03,
                    )
            for x in np.linspace(0.14, length - 0.14, count + 1):
                w.rect(x - 0.14, 12.68, 0.28, 8.17, 0.2, (166, 95, 64), -0.012)
                w.rect(x - 0.18, 20.54, 0.36, 0.29, 0.229, SAND, 0.04)

    if key == "museum":
        # Short returns of the existing diamond relief on the quad facade.
        for a, b in [
            ((-510.25, -106.72), (-521.55, -106.72)),
            ((-521.55, -163.28), (-510.25, -163.28)),
        ]:
            w, length = side(a, b)
            for i in range(5):
                center = w.o + (i + 0.5) * length / 5 * w.x + UP * 15.91
                for s in (1, 0.82):
                    p = center + w.normal * (0.105 + (1 - s) * 0.082)
                    dx = s * w.x * 0.96
                    dy = UP * 1.47 * s
                    kit.quad(
                        p - dy,
                        p + dx,
                        p + dy,
                        p - dx,
                        (115, 54, 36) if s == 1 else (164, 91, 62),
                    )
            for z in (7.14, 7.44, 12.1, 18.34):
                w.rect(0.03, z, length - 0.06, 0.129, 0.123, (185, 113, 76), -0.018)
            for i in range(22):
                w.rect(
                    i * 0.5 + 0.16, 18.51, 0.235, 0.45, 0.174, (187, 111, 74), -0.014
                )


def build(key, source, surfaces):
    kit = Kit()
    used = []
    for a, b, low, high in sorted(
        wall_runs(key, source, surfaces), key=lambda r: r[2] - r[3]
    ):
        delta = b - a
        length = np.linalg.norm(delta)
        path = sh.LineString([a, b])
        if any(
            min(top, high) - max(bottom, low) > 1
            and path.intersection(other).length > 1
            for other, bottom, top in used
        ):
            continue
        used.append((path.buffer(0.065, cap_style="flat"), low, high))
        plane = Plane(kit, np.r_[a, 0], np.r_[delta / length, 0])
        kit.counts["walls"] += 1
        if key == "knight":
            library(plane, length, low, high)
        elif key == "museum":
            gallery(plane, length, low, high)
        elif key in ("music", "emu"):
            studios(plane, length, low, high, key)
        else:
            gym(plane, length, low, high, key)
    accents(kit, key, source[-1])
    roofs(kit, key, source)
    return kit


def main():
    stopped = read(DATA / "building-scope.json")["backgroundOnly"]
    sources = {k: mesh(k) for k, (_, bid) in SITES.items() if bid not in stopped}
    surfaces = Surfaces(sources)
    records = {}
    binary = bytearray()
    for key, source in sources.items():
        site, bid = SITES[key]
        kit = build(key, source, surfaces)
        print(key, len(kit.faces), dict(kit.counts))
        records[bid] = dict(
            sha=read(SCENE / (site + "-review/site.json"))["sha256"],
            offset=len(binary),
            quads=len(kit.faces),
            **kit.counts,
        )
        binary.extend(kit.encode())
    data = gzip.compress(bytes(binary), compresslevel=9, mtime=0)
    path = "uo-envelopes-" + sha(data)[:12] + ".bin"
    print("packed", len(data))
    (SCENE / path).write_bytes(data)
    desc = dict(file=path, sha=sha(data), bytes=len(binary), buildings=records)
    (DATA / "uo-envelopes.json").write_bytes(
        (json.dumps(desc, indent=2) + "\n").encode()
    )


if __name__ == "__main__":
    main()
