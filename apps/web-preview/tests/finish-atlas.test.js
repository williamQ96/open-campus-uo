// SPDX-License-Identifier: Apache-2.0
import test from "node:test";
import assert from "node:assert/strict";
import { createHash } from "node:crypto";
import { readFileSync } from "node:fs";
import { gunzipSync } from "node:zlib";
const file = (p) => readFileSync(new URL("../" + p, import.meta.url));
const json = (p) => JSON.parse(file(p));
test("exterior release keeps face edits in bounds and excludes background buildings", () => {
  const atlas = json("data/finish-atlas.json");
  const { backgroundOnly } = json("data/building-scope.json");
  const gz = file("public/scene/" + atlas.file);
  assert.equal(createHash("sha256").update(gz).digest("hex"), atlas.sha);
  const data = gunzipSync(gz);
  assert.equal(data.length, atlas.bytes);
  let end = 0,
    cards = 0;
  for (const [id, entry] of Object.entries(atlas.buildings)) {
    assert.ok(!Object.hasOwn(backgroundOnly, id));
    cards += entry.cards;
    for (const {
      vertices,
      indices,
      offset,
      removed,
      split,
      added,
      roughness,
    } of entry.parts) {
      assert.equal(offset, end);
      assert.ok(roughness >= 0 && roughness <= 1);
      assert.equal(added, removed * 27);
      let prev = -1;
      for (let i = 0; i < removed; i++) {
        const face = data.readUInt32LE(end);
        end += 4;
        assert.ok(face > prev && face * 3 < indices);
        prev = face;
      }
      for (let i = 0; i < split; i++) {
        assert.ok(data.readUInt32LE(end) < indices - 3 * removed);
        assert.ok(data.readUInt32LE(end + 4) < vertices);
        end += 8;
      }
      end += 4 * (vertices + split + added);
      for (let i = 0; i < 6 * added; i++) {
        assert.ok(Number.isFinite(data.readFloatLE(end)));
        end += 4;
      }
    }
  }
  assert.equal(end, data.length);
  const audit = file("data/finish-audit.csv")
    .toString()
    .trim()
    .split(/\r?\n/)
    .slice(1);
  assert.equal(audit.length, cards);
  assert.equal(new Set(audit.map((x) => x.split(",")[0])).size, cards);
});

test("December exterior update retains prior finishes and excludes replaced stair faces", () => {
  const prior = json("data/exterior-release-1224.json");
  const receipt = json("data/exterior-review-1226.json");
  const atlas = json("data/finish-atlas.json");
  assert.equal(prior.payload_sha256, receipt.source_sha256);
  assert.equal(prior.active, receipt.previous_cards);
  assert.equal(
    createHash("sha256")
      .update(
        file(
          "public/scene/finish-" + prior.source_sha256.slice(0, 12) + ".bin",
        ),
      )
      .digest("hex"),
    prior.source_sha256,
  );
  assert.equal(receipt.payload_sha256, atlas.sha);
  assert.equal(
    createHash("sha256")
      .update(
        file(
          "public/scene/finish-" + receipt.source_sha256.slice(0, 12) + ".bin",
        ),
      )
      .digest("hex"),
    receipt.source_sha256,
  );
  const added = Object.values(receipt.incorporated).reduce((a, b) => a + b, 0);
  assert.equal(added + receipt.superseded.length, receipt.reviewed);
  assert.equal(receipt.previous_cards + added, receipt.active);
  const rows = file("data/finish-audit.csv")
    .toString()
    .trim()
    .split(/\r?\n/)
    .slice(1);
  const ids = new Set(rows.map((r) => r.split(",")[0]));
  assert.equal(ids.size, receipt.active);
  const counts = new Map();
  for (const row of rows) {
    const [, id] = row.split(",");
    counts.set(id, (counts.get(id) ?? 0) + 1);
  }
  assert.equal(counts.size, Object.keys(atlas.buildings).length);
  for (const [id, entry] of Object.entries(atlas.buildings))
    assert.equal(counts.get(id), entry.cards);
  for (const item of [...prior.superseded, ...receipt.superseded]) {
    assert.equal(item.building, "roof-906c030e");
    assert.ok(!ids.has(item.card));
  }
});
