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
  assert.equal(new Set(rows.map((r) => r.id)).size, 184);
  assert.equal(cards.size, 200);
  assert.equal(rows.filter((r) => r.mount).length, 173);
});
