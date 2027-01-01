// SPDX-License-Identifier: Apache-2.0
import { test } from "node:test";
import assert from "node:assert/strict";
import { createHash } from "node:crypto";
import { readFileSync } from "node:fs";
import { surfaceKind } from "../src/ground-cover.js";
import { carIndex, validLayout } from "../src/campus-parking.js";
import { insidePolygon } from "../src/world.js";
import plan from "../data/ground-cover.json" with { type: "json" };

function pinned(row) {
  const bytes = readFileSync(
    new URL("../public/scene/" + row.url, import.meta.url),
  );
  assert.equal(bytes.length, row.bytes);
  assert.equal(createHash("sha256").update(bytes).digest("hex"), row.sha256);
  return bytes;
}
test("campus ground uses one lossless distance atlas per device, with local attribution and pins", () => {
  const source = JSON.parse(pinned(plan.source));
  assert.equal(source.features.length, plan.features);
  assert.match(source.attribution, /OpenStreetMap contributors/);
  assert.match(source.license, /odbl/);
  assert.ok(plan.parking >= 140 && plan.walks >= 1000 && plan.streets >= 700);
  for (const atlas of [plan.desktop, plan.mobile]) {
    const bytes = pinned(atlas);
    assert.equal(bytes.subarray(8, 16).toString(), "WEBPVP8L");
    const size = bytes.readUInt32LE(21);
    assert.equal((size & 16383) + 1, atlas.size);
    assert.equal(((size >>> 14) & 16383) + 1, atlas.size);
  }
  assert.ok(plan.mobile.size <= 2048 && plan.mobile.bytes < plan.desktop.bytes);
});
test("all inferred bays fit in surface lots and avoid double-painting surveyed parking", () => {
  const data = JSON.parse(pinned(plan.layout));
  assert.ok(validLayout(data, plan.layout));
  assert.ok(!validLayout({ ...data, bays: [] }, plan.layout));
  const features = new Map(
    JSON.parse(pinned(plan.source)).features.map(([id, t, lines]) => [
      id,
      { t, lines },
    ]),
  );
  const unique = new Set();
  for (const [ref, e, n, a, paint] of data.bays) {
    const { t, lines } = features.get(ref);
    assert.equal(t.amenity, "parking");
    assert.equal(t.parking ?? "surface", "surface");
    assert.equal(paint, 1);
    assert.ok(!["w337739321", "w83889049", "w668259057"].includes(ref));
    const k = e + "," + n;
    assert.ok(!unique.has(k));
    unique.add(k);
    const c = Math.cos(a),
      s = Math.sin(a);
    for (const u of [-1.05, 1.05])
      for (const v of [-2.365, 2.365]) {
        const x = e + c * u + s * v,
          y = n + s * u - c * v;
        assert.equal(
          lines.filter((r) => insidePolygon(x, y, r)).length % 2,
          1,
          ref,
        );
      }
  }
  assert.equal(new Set(data.bays.map((b) => b[0])).size, plan.layout.lots);
  const reuse = JSON.parse(pinned(plan.siteBays));
  assert.equal(reuse["carson-court-walks"].length, 8);
  assert.equal(reuse["clinical-dropoff-paving"].length, 8);
  assert.ok(
    reuse["clinical-dropoff-paving"].every(([e]) => e < -683 || e > -675),
  );
});
test("the supplemental material leaves registered plazas, courts and gardens intact", () => {
  const kind = (name, surface_layer) =>
    surfaceKind({ name, userData: { surface_layer } });
  assert.equal(kind("grid", "foundation"), "foundation");
  for (const name of ["campus-lawn-extension", "landscape-lawn"])
    assert.equal(kind(name), "lawn");
  for (const name of [
    "emu-green-paving",
    "carson-court-walks",
    "landscape-paving",
    "hedco-courtyard",
    "corridors-path",
    "walls",
  ])
    assert.equal(kind(name), null);
});
test("parked-car collision follows the stall angle on either side of a grid boundary", () => {
  const grid = carIndex();
  for (const yaw of [0, Math.PI / 2, Math.PI / 3]) {
    const x = 15.85,
      z = -15.87 + 50 * yaw;
    const cos = Math.cos(yaw),
      sin = Math.sin(yaw);
    grid.add({ x, z, cos, sin });
    assert.ok(grid.hit(x + 2.38 * sin, z + 2.38 * cos));
    assert.ok(grid.hit(x - 2.38 * sin, z - 2.38 * cos));
    assert.equal(grid.hit(x + 1.6 * cos, z - 1.6 * sin), false);
    assert.equal(grid.hit(x + 3.2 * sin, z + 3.2 * cos), false);
  }
});
