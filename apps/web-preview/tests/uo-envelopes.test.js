// SPDX-License-Identifier: Apache-2.0
import test from "node:test";
import assert from "node:assert/strict";
import { createHash } from "node:crypto";
import { readFileSync } from "node:fs";
import { gunzipSync } from "node:zlib";
import { Vector3, Triangle } from "three";

const file = (p) => readFileSync(new URL("../" + p, import.meta.url));
const json = (p) => JSON.parse(file(p));
const release = json("data/uo-envelopes.json");

test("UO elevations are additive to the right tracked sites and fit the lightweight layer budget", () => {
  const { backgroundOnly } = json("data/building-scope.json");
  const { buildings } = json("data/finish-atlas.json");
  const expected = {
    "roof-6684e091": "knight-library-terrace",
    "roof-f0b575d6": "gerlinger-site",
    "roof-16751515": "museum-exterior",
    "roof-e4a5429f": "frohnmayer-exterior",
    "roof-a5ff3d5a": "athletic-exterior",
    "roof-af9a4442": "athletic-exterior",
    "roof-a55aea46": "campus-frontage",
    "roof-266f13fd": "emu-green",
  };
  assert.deepEqual(
    Object.keys(release.buildings).sort(),
    Object.keys(expected).sort(),
  );
  let offset = 0;
  for (const [id, item] of Object.entries(release.buildings)) {
    assert.equal(item.offset, offset);
    assert.ok(!Object.hasOwn(backgroundOnly, id));
    assert.equal(item.sha, buildings[id].sha);
    assert.equal(buildings[id].parts.length, 1);
    const site = json("public/scene/" + expected[id] + "-review/site.json");
    assert.equal(item.sha, site.sha256);
    assert.ok(item.walls > 0 && item.roof_fields > 0 && item.quads > 0);
    offset += item.quads * 112;
  }
  assert.equal(release.bytes, offset);
  assert.ok((2 * offset) / 112 < 80000);
  assert.ok(release.buildings["roof-16751515"].blind_bays > 0);
  assert.equal(release.buildings["roof-16751515"].lights, undefined);
});

test("roof and facade geometry has finite placements, opaque colours and outward triangle winding", () => {
  const data = file("public/scene/" + release.file);
  assert.equal(createHash("sha256").update(data).digest("hex"), release.sha);
  assert.ok(data.length < 512 * 1024);
  const unpacked = gunzipSync(data);
  assert.equal(unpacked.length, release.bytes);
  const points = Array.from({ length: 4 }, () => new Vector3());
  const normal = new Vector3(),
    expected = new Vector3();
  for (const [id, { offset, quads }] of Object.entries(release.buildings)) {
    const xyz = new Float32Array(
      unpacked.buffer,
      unpacked.byteOffset + offset,
      quads * 12,
    );
    const normals = new Float32Array(
      unpacked.buffer,
      unpacked.byteOffset + offset + quads * 48,
      quads * 12,
    );
    const rgba = unpacked.subarray(offset + quads * 96, offset + 112 * quads);
    for (let i = 0; i < quads; i++) {
      expected.fromArray(normals, 12 * i);
      assert.ok(Math.abs(expected.lengthSq() - 1) < 0.001, id);
      for (let j = 0; j < 4; j++) {
        points[j].fromArray(xyz, 12 * i + j * 3);
        assert.ok(
          points[j].y > 0 && points[j].y < 31 && points[j].length() < 1000,
          id,
        );
        assert.equal(rgba[16 * i + 4 * j + 3], 255);
      }
      for (let j = 1; j <= 2; j++) {
        Triangle.getNormal(points[0], points[j], points[j + 1], normal);
        assert.ok(normal.dot(expected) > 0.995, id);
      }
    }
  }
});
