# SPDX-License-Identifier: Apache-2.0
"""Build the registered campus tree memorial plaques."""

import argparse
from importlib import import_module
from pathlib import Path

import numpy as np
from shapely.geometry import Polygon, box

site = import_module("build-pioneer-cemetery-landscape-review")
ground = import_module("build-memorial-quad-plaques")
PACKAGE = "campus-tree-plaques-review"
NODE = "campus-tree-plaques"


def plaque(row, support):
    width, depth = row["size_m"]
    e, n = row["position_enu_m"]
    angle = np.deg2rad(row["axis_degrees"])
    axis = np.array([np.sin(angle), np.cos(angle)])
    inward = np.array([-axis[1], axis[0]])
    thickness = 0.055
    base = box(
        -width / 2 - 0.035, -depth / 2 - 0.035, width / 2 + 0.035, depth / 2 + 0.035
    )
    panel = box(-width / 2, -depth / 2, width / 2, depth / 2)
    corners = Polygon(
        [
            (-width / 2 + 0.020, -depth / 2 + 0.009),
            (width / 2 - 0.020, -depth / 2 + 0.009),
            (width / 2 - 0.009, -depth / 2 + 0.020),
            (width / 2 - 0.009, depth / 2 - 0.020),
            (width / 2 - 0.020, depth / 2 - 0.009),
            (-width / 2 + 0.020, depth / 2 - 0.009),
            (-width / 2 + 0.009, depth / 2 - 0.020),
            (-width / 2 + 0.009, -depth / 2 + 0.020),
        ]
    )
    parts = []
    site.solid(parts, base, -0.060, thickness, (141, 140, 124))
    site.solid(parts, panel, thickness, thickness + 0.006, (72, 77, 67))
    site.solid(
        parts,
        panel.difference(corners),
        thickness + 0.006,
        thickness + 0.009,
        (156, 135, 95),
    )
    row_height = (depth - 0.044) / len(row["lines"])
    for index, text in enumerate(row["lines"]):
        glyph = min(row_height * 0.48, (width - 0.060) / (1.23 * len(text)))
        baseline = depth / 2 - 0.022 - (index + 0.76) * row_height
        site.text_strokes(
            parts,
            text,
            lambda x, y: (x, baseline + y, thickness + 0.0075),
            glyph,
            min(row_height * 0.52, glyph * 1.32),
            (185, 162, 111),
        )

    # Local +north is the far edge of the plaque, with a mild upward slope.
    for part in parts:
        x, height, south = part.vertices.T.copy()
        enu = np.outer(x, axis) - np.outer(south, inward) + (e, n)
        part.vertices = np.column_stack(
            (enu[:, 0], support + height - south * 0.12, -enu[:, 1])
        )
    return parts


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--stage", type=Path, required=True)
    args = parser.parse_args()
    spec = site.read(site.root / "data/metadata/campus-tree-plaques.json")
    pins = spec["pins"]
    config = site.read(site.scene / "presentation.json")
    manifest = site.read(site.scene / "manifest.json")
    assert manifest["model"]["sha256"] == pins["model"]
    assert site.pin(site.scene / manifest["heightfield_url"]) == pins["heightfield"]
    central_path = site.scene / "central-campus-greens-review/site.json"
    assert site.pin(central_path) == pins["sites"]["central-campus-greens-review"]
    central = site.read(central_path)
    assert site.pin(site.scene / central["url"]) == central["sha256"]
    assert site.pin(site.scene / config["asset_url"]) == pins["presentation"]
    foundation = config["landcover_l2"]
    assert site.pin(site.scene / foundation["url"]) == pins["foundation"]
    supports = {
        "foundation": (
            foundation["url"],
            "Eugene terrain and land cover L2",
        ),
        "quad": (central["url"], "central-campus-greens-surface"),
        "lawn": (config["asset_url"], "landscape-lawn"),
    }
    supports = {
        key: ground.support_triangles(*source) for key, source in supports.items()
    }
    parts = []
    support_heights = {}
    for row in spec["plaques"]:
        e, n = row["position_enu_m"]
        support = ground.surface_height(supports[row["support"]], e, n)
        assert (
            0.55
            <= np.linalg.norm(np.subtract(row["tree_position_enu_m"], (e, n)))
            <= 1.65
        )
        support_heights[str(row["tree_id"])] = round(support, 5)
        parts.extend(plaque(row, support))

    args.stage.mkdir(parents=True, exist_ok=True)
    glb, descriptor = (args.stage / name for name in ("site.glb", "site.json"))
    faces = site.export(glb, (NODE, parts, "landscape-detail"))
    site.fairmount.write_json(
        descriptor,
        {
            "source_presentation_sha256": pins["presentation"],
            "source_base_model_sha256": pins["model"],
            "source_heightfield_sha256": pins["heightfield"],
            "prerequisite_site_sha256": pins["sites"]["central-campus-greens-review"],
            "url": f"{PACKAGE}/site.glb",
            "sha256": site.pin(glb),
            "ground_node": NODE,
            "buildings": [],
        },
        compact=True,
    )
    site.fairmount.write_json(
        args.stage / "audit.json",
        {
            "faces": faces,
            "support_heights_m": support_heights,
            "asset_sha256": site.pin(glb),
        },
    )


if __name__ == "__main__":
    main()
