// SPDX-License-Identifier: Apache-2.0
import test from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { createHash } from "node:crypto";
const load = (n) => readFileSync(new URL("../" + n, import.meta.url));
test("accepted facade work maps to exact current models and registered sites", () => {
  const rows = JSON.parse(load("data/approved-facades.json"));
  const catalog = new Map(
    JSON.parse(load("public/studies/catalog.json")).map((r) => [r.id, r]),
  );
  const { backgroundOnly } = JSON.parse(load("data/building-scope.json"));
  const cards = new Set(),
    sites = new Map();
  for (const r of rows) {
    const original = catalog.get(r.id);
    assert.equal(original.buildingId, r.buildingId);
    assert.equal(original.sha256, r.sha256);
    assert.ok(!Object.hasOwn(backgroundOnly, r.buildingId));
    for (const input of r.inputs) {
      assert.ok(!cards.has(input.card));
      cards.add(input.card);
      assert.match(input.sha256, /^[a-f0-9]{64}$/);
    }
    if (!r.mount) {
      assert.ok(r.unplaced);
      continue;
    }
    const m = r.mount;
    assert.ok(
      [...m.center, ...m.position, m.yaw, ...m.scale].every(Number.isFinite),
    );
    assert.ok(m.scale.every((n) => n > 0));
    if (!sites.has(m.site))
      sites.set(
        m.site,
        createHash("sha256")
          .update(load("public/scene/" + m.site))
          .digest("hex"),
      );
    assert.equal(m.siteSha, sites.get(m.site));
    const desc = JSON.parse(
      load("public/scene/" + m.site.replace(/glb$/, "json")),
    );
    const b = [desc.building, ...(desc.buildings || [])].find(
      (b) => b?.id === r.buildingId,
    );
    assert.ok(b);
    if (!["pair", "pane"].includes(m.anchor))
      assert.ok(
        b.entrances.some((en) => en.gate === m.anchor && !en.estimated),
      );
  }
  assert.equal(new Set(rows.map((r) => r.id)).size, 307);
  assert.equal(cards.size, 200);
  assert.equal(rows.filter((r) => r.mount).length, 254);
});
test("release receipts cover the 2026-12-21 facade and distance assets without double-counting", () => {
  const { models } = JSON.parse(load("data/facade-release-1221.json"));
  const catalog = new Map(
    JSON.parse(load("public/studies/catalog.json")).map((r) => [r.id, r]),
  );
  const releases = JSON.parse(
    load("data/exterior-release-1223.json"),
  ).components;
  const updates = new Map(releases.map((r) => [r.id, r]));
  assert.equal(updates.size, 83);
  const receipts = new Set(),
    sha = (b) => createHash("sha256").update(b).digest("hex");
  let count = 0,
    members = 0;
  assert.equal(new Set(models.map((r) => r.id)).size, 305);
  for (const row of models) {
    const entry = catalog.get(row.id);
    const next = updates.get(row.id);
    assert.equal(row.published, next?.previous ?? entry.sha256);
    if (next) {
      assert.equal(next.sha256, entry.sha256);
      assert.notEqual(next.previous, next.sha256);
      updates.delete(row.id);
    }
    assert.notEqual(row.old, entry.sha256);
    members += row.members;
    for (const [id, queue, input] of row.tasks) {
      assert.ok(!receipts.has(id));
      receipts.add(id);
      assert.ok(queue);
      assert.match(input, /^[a-f0-9]{64}$/);
    }
    const near = load("public/studies/models/" + entry.id + ".glb");
    const parsed = JSON.parse(
      near.toString("utf8", 20, 20 + near.readUInt32LE(12)),
    );
    for (const name of row.materials) {
      const found = parsed.materials.filter((m) => m.name === name);
      assert.ok(found.length > 0);
      assert.ok(
        found.every(
          (m) =>
            m.normalTexture && m.pbrMetallicRoughness.metallicRoughnessTexture,
        ),
      );
    }
    if (!entry.distance) continue;
    count++;
    const file = load("public/studies/distance/" + row.id + ".glb");
    assert.equal(sha(file), entry.distance.sha256);
    assert.equal(file.length, entry.distance.bytes);
    const data = JSON.parse(
      file.toString("utf8", 20, 20 + file.readUInt32LE(12)),
    );
    assert.equal(data.images.length, 2);
    assert.ok(
      data.images.every(
        (i) => !i.uri && data.bufferViews[i.bufferView]?.byteLength > 0,
      ),
    );
    assert.ok(data.buffers.every((b) => !b.uri));
    assert.deepEqual(data.materials.map((m) => m.alphaMode).sort(), [
      "BLEND",
      "MASK",
    ]);
    assert.equal(data.meshes.length, 2);
    for (const m of data.meshes)
      assert.equal(data.accessors[m.primitives[0].indices].count, 6);
  }
  assert.equal(count, 300);
  assert.equal(receipts.size, 4594);
  assert.equal(updates.size, 0);
  for (const update of releases)
    for (const key of update.cards) {
      assert.ok(!receipts.has(key));
      receipts.add(key);
    }
  assert.equal(receipts.size, 4594 + 144);
  assert.equal(members, 7984);
});
