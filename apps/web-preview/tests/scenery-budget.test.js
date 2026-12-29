// SPDX-License-Identifier: Apache-2.0
import assert from "node:assert/strict";
import test from "node:test";
import { readFile } from "node:fs/promises";
import { createHash } from "node:crypto";
import { setTimeout as delay } from "node:timers/promises";
import { PerspectiveCamera } from "three";
import {
  createSceneryStream,
  loadSceneryCatalog,
} from "../src/scenery-blocks.js";

const asset = (file) =>
  readFile(new URL("../public/scene/" + file, import.meta.url));
const digest = (bytes) => createHash("sha256").update(bytes).digest("hex");

test("a legal 265000-byte scenery tile at the front of the queue installs once and completes", async (t) => {
  const base = "https://example.invalid/scene/";
  const config = JSON.parse(await asset("presentation.json"));
  const manifest = JSON.parse(await asset("manifest.json"));
  const descriptor = config.scenery_blocks;
  const source = JSON.parse(await asset(descriptor.url));
  const block = source.blocks.reduce((a, b) => (a.bytes > b.bytes ? a : b));
  // Extend only the JSON chunk's legal space padding. The indexed mesh,
  // normals, instance data and number of faces are the real production tile.
  const raw = await asset(block.url);
  const limit = 265000,
    padding = limit - raw.length;
  const end = 20 + raw.readUInt32LE(12);
  const tile = Buffer.concat([
    raw.subarray(0, end),
    Buffer.alloc(padding, 32),
    raw.subarray(end),
  ]);
  tile.writeUInt32LE(limit, 8);
  tile.writeUInt32LE(raw.readUInt32LE(12) + padding, 12);
  const catalog = Buffer.from(
    JSON.stringify({
      ...source,
      source_faces: block.faces,
      blocks: [{ ...block, bytes: limit, sha256: digest(tile) }],
    }),
  );
  descriptor.sha256 = digest(catalog);
  const urls = [];
  t.mock.method(globalThis, "fetch", async (url) => {
    urls.push(url);
    return new Response(url === base + descriptor.url ? catalog : tile);
  });
  const tested = await loadSceneryCatalog(base, config, manifest);
  assert.ok(tested);
  const installed = [];
  let completed = 0;
  const stream = createSceneryStream({
    base,
    camera: new PerspectiveCamera(),
    catalog: tested,
    add: (meshes, progress, url) => {
      assert.ok(meshes.length);
      installed.push(url);
    },
    onComplete: () => completed++,
  });
  for (let frame = 0; frame < 180 && !stream.state().completed; frame++) {
    stream.update(frame * 17, false);
    await delay(5);
  }
  stream.update(4000, true);
  assert.equal(completed, 1);
  assert.deepEqual(installed, [block.url]);
  assert.deepEqual(urls, [base + descriptor.url, base + block.url]);
  assert.deepEqual(stream.state().failed, []);
});
