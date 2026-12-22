import assert from "node:assert/strict";
import { createHash } from "node:crypto";
import { readFileSync, readdirSync } from "node:fs";
import test from "node:test";
import { visibleStudies } from "../studies/scope.js";

const file = (name) => readFileSync(new URL("../" + name, import.meta.url));
const json = (name) => JSON.parse(file(name));
test("UO study catalog references verified local GLBs and excludes background buildings", () => {
  const entries = json("public/studies/catalog.json");
  const { backgroundOnly } = json("data/building-scope.json");
  const visible = new Set(visibleStudies(entries));
  const ids = new Set();
  for (const entry of entries) {
    assert.match(entry.id, /^[a-z0-9-]+$/);
    assert.ok(!ids.has(entry.id), entry.id);
    ids.add(entry.id);
    if (entry.buildingId == null)
      assert.equal(entry.building, "Campus grounds");
    assert.equal(
      visible.has(entry),
      entry.buildingId == null ||
        !Object.hasOwn(backgroundOnly, entry.buildingId),
      entry.id,
    );
    const bytes = file("public/studies/models/" + entry.id + ".glb");
    assert.equal(bytes.length, entry.bytes);
    assert.equal(
      createHash("sha256").update(bytes).digest("hex"),
      entry.sha256,
    );
    assert.equal(bytes.toString("ascii", 0, 4), "glTF");
    assert.equal(bytes.readUInt32LE(4), 2);
    assert.equal(bytes.readUInt32LE(8), bytes.length);
    const data = JSON.parse(
      bytes.toString("utf8", 20, 20 + bytes.readUInt32LE(12)),
    );
    assert.ok(
      data.meshes.length &&
        data.buffers.every((b) => !b.uri) &&
        (data.images ?? []).every(
          (image) =>
            !image.uri &&
            Number.isInteger(image.bufferView) &&
            image.mimeType === "image/png" &&
            data.bufferViews[image.bufferView]?.byteLength > 0,
        ),
      entry.id,
    );
  }
  assert.equal(
    ids.size,
    readdirSync(new URL("../public/studies/models/", import.meta.url)).length,
  );
  assert.ok(
    json("public/viewer-profile.json").source_links.some(
      (link) => link.url === "./studies/",
    ),
  );
});
