// SPDX-License-Identifier: Apache-2.0
import assert from "node:assert/strict";
import test from "node:test";
import { createHash } from "node:crypto";
import { readFileSync } from "node:fs";
import { gunzipSync } from "node:zlib";
import { createCampusOverview } from "../src/campus-overview.js";
import { createCanopy, decodeOverview } from "../src/fast-campus.js";
import pins from "../data/fast-campus.json" with { type: "json" };

const read = (path) =>
  readFileSync(new URL("../public/scene/" + path, import.meta.url));
function unpack(name, pin) {
  const bytes = read(name);
  assert.equal(createHash("sha256").update(bytes).digest("hex"), pin);
  return JSON.parse(gunzipSync(bytes));
}
test("fast campus has the same IDs, measured colors, facade tiles and collision inputs as the published world", async () => {
  const packet = unpack("campus-fast.bin", pins.overview);
  const walk = unpack("campus-walk.bin", pins.walk);
  assert.equal(pins.model, JSON.parse(read("manifest.json")).model.sha256);
  assert.equal(
    pins.catalog,
    JSON.parse(read("presentation.json")).scenery_blocks.sha256,
  );
  // Compare the canonical serialized form, which normalizes negative zero.
  assert.equal(
    JSON.stringify(packet.data),
    JSON.stringify(JSON.parse(read("campus-overview.json"))),
  );
  assert.deepEqual(
    new Set(walk.buildings.map((b) => b.id)),
    new Set(packet.data.buildings.map(([id]) => id)),
  );
  assert.equal(walk.field.heights_m.length, walk.field.nx * walk.field.ny);
  assert.ok(walk.boxes.length > 1000);
  assert.ok(new Set(packet.colors.map(([wall]) => wall)).size > 100);
  const catalog = new Set(
    JSON.parse(read("scenery-blocks/blocks.json")).blocks.map((b) => b.url),
  );
  for (const key of Object.keys(packet.trees))
    assert.ok(key === "static" || catalog.has(key));
  const fast = await decodeOverview(packet);
  const overview = createCampusOverview(packet.data, null, fast);
  const [roof, wall] = overview.buildings.root.children[0].children;
  assert.equal(wall.material.map.image.width, 32);
  assert.equal(wall.material.normalMap.image.width, 32);
  assert.equal(
    wall.geometry.attributes.uv.count,
    wall.geometry.attributes.position.count,
  );
  assert.equal(
    roof.geometry.attributes.position.count,
    roof.geometry.attributes.color.count,
  );
  const reference = createCampusOverview(packet.data);
  for (const [
    i,
    batch,
  ] of reference.buildings.root.children[0].children.entries()) {
    const raw = batch.geometry.attributes.position.array;
    assert.equal(raw.length, fast.positions[i].length);
    assert.ok(raw.every((x, j) => Math.abs(x - fast.positions[i][j]) < 0.026));
  }
});
test("trees retire only with their own block and failed blocks retain their proxy", () => {
  const tree = [[0, 70, 0, 30, 40]];
  const canopy = createCanopy({ A: tree, B: tree }, null, () => 0);
  const fade = { value: 0.35 };
  canopy.retire("A", fade);
  canopy.update();
  for (const mesh of canopy.mesh.children) {
    const attr = mesh.geometry.attributes.campusDetail;
    assert.ok(Math.abs(attr.getX(0) - 0.35) < 0.001);
    assert.equal(attr.getX(1), 0);
  }
  fade.value = 1;
  assert.ok(!canopy.update());
  canopy.retire("B", { value: 1 });
  assert.equal(canopy.update(), true);
});
