// SPDX-License-Identifier: Apache-2.0
import { BufferAttribute, BufferGeometry } from "three";
import atlas from "../data/finish-atlas.json" with { type: "json" };
import details from "../data/uo-envelopes.json" with { type: "json" };
import { readPinnedScene } from "./pinned-scene.js";

// Payload is additive to the pinned release. It's never needed by fast overview,
// terrain, navigation, or collisions. Do not modify shared source materials.
let pending, pendingDetails;
const detailed = new Set();
const applied = new Set();
const failures = new Set();
const linear = Float32Array.from({ length: 256 }, (_, i) => {
  const v = i / 255;
  return v <= 0.04045 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4;
});
async function fetchData(base, data) {
  const response = new Response(
    await readPinnedScene(base + data.file, data.sha),
  );
  const bytes = await new Response(
    response.body.pipeThrough(new DecompressionStream("gzip")),
  ).arrayBuffer();
  if (bytes.byteLength !== data.bytes) throw Error("Incomplete finish data");
  return bytes;
}
function replacement(mesh, desc, buffer, extra, panels) {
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
  // Extend the same indexed mesh before progressive promotion. The old
  // finish offsets address the original atlas, never the appended faces.
  const count = panels ? extra.quads : 0;
  const oldTotal = vertices + split + added;
  const total = oldTotal + 4 * count;
  const startFaces = panels ? extra.offset : 0;
  const rgbOffset = offset + 4 * (removed + 2 * split);
  const color = new Uint8Array(buffer, rgbOffset, 4 * oldTotal);
  const xyz = rgbOffset + color.byteLength;
  const out = new BufferGeometry();
  if (count) out.userData.finishSourceVertices = oldTotal;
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
    if (count) {
      const at = startFaces + (field === "normal" ? count * 48 : 0);
      values.set(new Float32Array(panels, at, count * 12), oldTotal * 3);
    }
    out.setAttribute(field, new BufferAttribute(values, 3));
  }
  const old = original.attributes.color;
  const values = new old.array.constructor(total * old.itemSize);
  const factor = old.normalized ? 255 : 1;
  for (let i = 0; i < oldTotal; i++) {
    const j = i * old.itemSize;
    for (let k = 0; k < 3; k++)
      values[j + k] = old.normalized
        ? Math.round(linear[color[4 * i + k]] * 255)
        : linear[color[4 * i + k]];
    if (old.itemSize === 4) values[j + 3] = factor;
  }
  if (count) {
    const rgba = new Uint8Array(panels, startFaces + count * 96, count * 16);
    if (old.normalized && old.itemSize === 4) values.set(rgba, oldTotal * 4);
    else
      for (let i = 0; i < count * 4; i++) {
        for (let j = 0; j < old.itemSize; j++)
          values[(oldTotal + i) * old.itemSize + j] =
            (rgba[i * 4 + j] * factor) / 255;
      }
  }
  out.setAttribute(
    "color",
    new BufferAttribute(values, old.itemSize, old.normalized),
  );
  const next = new (total > 65535 ? Uint32Array : Uint16Array)(
    indices - 3 * removed + added + count * 6,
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
  for (let i = 0; i < count; i++) {
    const j = oldTotal + 4 * i;
    next[cursor++] = j;
    next[cursor++] = j + 1;
    next[cursor++] = j + 2;
    next[cursor++] = j;
    next[cursor++] = j + 2;
    next[cursor++] = j + 3;
  }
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
      pending ??= fetchData(base, atlas);
      const extra = details.buildings[id];
      const eligible =
        extra?.sha === source &&
        entry.parts.length === 1 &&
        extra.offset + 112 * extra.quads <= details.bytes;
      if (eligible)
        pendingDetails ??= fetchData(base, details).catch((error) => {
          console.warn(
            "Using existing building finishes without the optional facade and roof layer",
            error,
          );
          return null;
        });
      const buffer = await pending;
      const panels = eligible ? await pendingDetails : null;
      const node = scene.getObjectByName(id);
      const meshes = node.isMesh
        ? [node]
        : node.children.filter((m) => m.isMesh);
      if (meshes.length !== entry.parts.length)
        throw Error("Missing finish surfaces");
      const changes = meshes.map((mesh, i) =>
        replacement(mesh, entry.parts[i], buffer, extra, panels),
      );
      for (const apply of changes) apply();
      if (panels) {
        detailed.add(id);
        if (detailed.size === Object.keys(details.buildings).length)
          pendingDetails = null;
      }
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
    envelopes: [...detailed].sort(),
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
