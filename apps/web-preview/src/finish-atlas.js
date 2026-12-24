// SPDX-License-Identifier: Apache-2.0
import { BufferAttribute, BufferGeometry } from "three";
import atlas from "../data/finish-atlas.json" with { type: "json" };
import { readPinnedScene } from "./pinned-scene.js";

// Payload is additive to the pinned release. It's never needed by fast overview,
// terrain, navigation, or collisions. Do not modify shared source materials.
let pending;
const applied = new Set();
const failures = new Set();
const linear = Float32Array.from({ length: 256 }, (_, i) => {
  const v = i / 255;
  return v <= 0.04045 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4;
});
async function fetchData(base) {
  const response = new Response(
    await readPinnedScene(base + atlas.file, atlas.sha),
  );
  const bytes = await new Response(
    response.body.pipeThrough(new DecompressionStream("gzip")),
  ).arrayBuffer();
  if (bytes.byteLength !== atlas.bytes) throw Error("Incomplete finish data");
  return bytes;
}
function replacement(mesh, desc, buffer) {
  const { offset, vertices, indices, removed, split, added, roughness } = desc;
  const original = mesh.geometry;
  if (
    original.index?.count !== indices ||
    original.attributes.position.count !== vertices ||
    Object.keys(original.attributes).some(
      (key) => !["position", "normal", "color"].includes(key),
    ) ||
    added !== removed * 27
  )
    throw Error("Finish source mismatch");
  const omitted = new Uint32Array(buffer, offset, removed);
  const edits = new Uint32Array(buffer, offset + 4 * removed, split * 2);
  const total = vertices + split + added;
  const rgbOffset = offset + 4 * (removed + 2 * split);
  const color = new Uint8Array(buffer, rgbOffset, 4 * total);
  const xyz = rgbOffset + color.byteLength;
  const out = new BufferGeometry();
  for (const [field, start] of [
    ["position", xyz],
    ["normal", xyz + added * 12],
  ]) {
    const values = new Float32Array(total * 3);
    values.set(original.attributes[field].array);
    for (let i = 0; i < split; i++) {
      const src = edits[2 * i + 1] * 3;
      values.copyWithin((vertices + i) * 3, src, src + 3);
    }
    values.set(
      new Float32Array(buffer, start, added * 3),
      (vertices + split) * 3,
    );
    out.setAttribute(field, new BufferAttribute(values, 3));
  }
  const old = original.attributes.color;
  const values = new old.array.constructor(total * old.itemSize);
  const factor = old.normalized ? 255 : 1;
  for (let i = 0; i < total; i++) {
    const j = i * old.itemSize;
    for (let k = 0; k < 3; k++)
      values[j + k] = old.normalized
        ? Math.round(linear[color[4 * i + k]] * 255)
        : linear[color[4 * i + k]];
    if (old.itemSize === 4) values[j + 3] = factor;
  }
  out.setAttribute(
    "color",
    new BufferAttribute(values, old.itemSize, old.normalized),
  );
  const next = new (total > 65535 ? Uint32Array : Uint16Array)(
    indices - 3 * removed + added,
  );
  let cursor = 0,
    skip = 0;
  for (let i = 0; i < indices; i += 3) {
    if (i / 3 === omitted[skip]) {
      skip++;
      continue;
    }
    for (let j = 0; j < 3; j++) next[cursor++] = original.index.array[i + j];
  }
  if (skip !== removed) throw Error("Invalid finish indices");
  for (let j = 0; j < split; j++) next[edits[2 * j]] = vertices + j;
  for (let i = 0; i < added; i++) next[cursor++] = vertices + split + i;
  out.setIndex(new BufferAttribute(next, 1));
  const material = mesh.material.clone();
  material.color.setRGB(1, 1, 1);
  material.roughness = roughness;
  return () => {
    mesh.geometry = out;
    mesh.material = material;
  };
}
export async function applyFinishes(scene, base, source) {
  for (const [id, entry] of Object.entries(atlas.buildings)) {
    if (entry.sha !== source) continue;
    try {
      pending ??= fetchData(base);
      const buffer = await pending;
      const node = scene.getObjectByName(id);
      const meshes = node.isMesh
        ? [node]
        : node.children.filter((m) => m.isMesh);
      if (meshes.length !== entry.parts.length)
        throw Error("Missing finish surfaces");
      const changes = meshes.map((mesh, i) =>
        replacement(mesh, entry.parts[i], buffer),
      );
      for (const apply of changes) apply();
      applied.add(id);
      if (applied.size === Object.keys(atlas.buildings).length) pending = null;
    } catch (error) {
      if (!failures.size) console.warn("Using original campus finishes", error);
      failures.add(id);
    }
  }
}
export function finishState() {
  return {
    applied: applied.size,
    release: atlas.sha,
    cards: Object.values(atlas.buildings).reduce(
      (sum, item) => sum + item.cards,
      0,
    ),
    expected: Object.keys(atlas.buildings).length,
    failed: [...failures],
    missing: Object.keys(atlas.buildings).filter((id) => !applied.has(id)),
  };
}
