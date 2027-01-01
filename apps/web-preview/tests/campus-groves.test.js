// SPDX-License-Identifier: Apache-2.0
import test from "node:test";
import assert from "node:assert/strict";
import { createHash } from "node:crypto";
import { readFileSync, readdirSync } from "node:fs";
import { appendGroves } from "../src/campus-groves.js";
import { segmentHitsBoxes } from "../src/collision-supplement.js";
import areas from "../data/campus-groves.json" with { type: "json" };
const asset = (p) =>
  readFileSync(new URL("../public/scene/" + p, import.meta.url));
const data = JSON.parse(
  readFileSync(
    new URL("../../../data/metadata/quad-carson-grounds.json", import.meta.url),
  ),
);

test("campus groves use registered neighbours, an intact surface and bounded nonduplicated tree blocks", () => {
  const files = new Set();
  for (const plan of areas) {
    const source = data.sites[plan.id];
    const pins = Object.keys(source.sources).map(
      (k) => JSON.parse(asset(k + "-review/site.json")).sha256,
    );
    assert.deepEqual(plan.sources, pins);
    assert.equal(
      plan.foundation,
      JSON.parse(asset("presentation.json")).landcover_l2.sha256,
    );
    const trunks = plan.tiles.flatMap((t) => t.trunks ?? []);
    assert.equal(plan.treeCount, trunks.length);
    assert.deepEqual(
      trunks.map((t) => t.slice(0, 2).join("/")).sort(),
      source.trees.map((t) => t.slice(0, 2).join("/")).sort(),
    );
    assert.equal(new Set(source.trees.map((t) => t[2])).size, plan.treeCount);
    for (const entry of [plan.ground, ...plan.tiles]) {
      assert.match(entry.url, /^campus-groves\/[a-z0-9-]+\.glb$/);
      assert.ok(!files.has(entry.url));
      files.add(entry.url);
      const file = asset(entry.url);
      assert.equal(
        createHash("sha256").update(file).digest("hex"),
        entry.sha256,
      );
      assert.equal(file.length, entry.bytes);
      const gltf = JSON.parse(
        file.toString("utf8", 20, 20 + file.readUInt32LE(12)),
      );
      assert.equal(
        gltf.meshes.reduce(
          (t, m) => t + gltf.accessors[m.primitives[0].indices].count / 3,
          0,
        ),
        entry.faces,
      );
      if (entry === plan.ground) {
        assert.deepEqual(
          gltf.meshes.map((m) => m.extras.asset_kind),
          ["landscape-surface", "landscape-detail"],
        );
      } else {
        assert.ok(entry.bytes <= 265000 && entry.faces <= 2200);
        assert.equal(gltf.meshes[0].extras.asset_kind, "vegetation");
      }
    }
  }
  assert.equal(
    files.size,
    readdirSync(new URL("../public/scene/campus-groves/", import.meta.url))
      .length,
  );
});
test("both path networks meet the prior walks and clear every fixture and trunk", () => {
  for (const plan of areas) {
    const old = { version: 1, nodes_enu_m: plan.anchors, edges: [] };
    const copy = structuredClone(plan);
    const boxes = [
      ...plan.boxes,
      ...plan.tiles
        .flatMap((b) => b.trunks ?? [])
        .map(([x, y, r]) => [x - r, y - r, x + r, y + r]),
    ];
    const joined = appendGroves(
      old,
      [copy],
      (p, q) => !segmentHitsBoxes(p, q, boxes, 0.5),
    );
    assert.equal(
      joined.edges.length,
      plan.lines.reduce((n, l) => n + l.length - 1, 0),
    );
    assert.equal(old.edges.length, 0);
    const pairs = new Set();
    for (const [a, b, d, kind] of joined.edges) {
      assert.equal(kind, "path");
      assert.ok(d > 0 && d < 6.01);
      const pair = [Math.min(a, b), Math.max(a, b)].join("/");
      assert.ok(!pairs.has(pair));
      pairs.add(pair);
    }
    assert.equal(
      appendGroves({ ...old, nodes_enu_m: [] }, [copy], () => true).edges
        .length,
      0,
    );
    assert.equal(appendGroves(old, [copy], () => false).edges.length, 0);
    assert.equal(
      appendGroves(old, [], () => true),
      old,
    );
  }
});
