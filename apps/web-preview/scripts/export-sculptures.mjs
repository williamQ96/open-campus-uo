// SPDX-License-Identifier: Apache-2.0
// Run from apps/web-preview with the directories of the P1 and P2 exports.
import { readFile, readdir, mkdir, writeFile } from "node:fs/promises";
import { createHash } from "node:crypto";
import { join } from "node:path";
import assert from "node:assert/strict";
import * as T from "three";
import { GLTFLoader } from "three/addons/loaders/GLTFLoader.js";
import { GLTFExporter } from "three/addons/exporters/GLTFExporter.js";
import { MeshoptSimplifier as simplify } from "meshoptimizer";
const inputs = process.argv.slice(2),
  folder = "sculptures",
  dir = "public/scene/" + folder;
const files = new Map();
for (const folder of inputs)
  for (const name of await readdir(folder)) {
    if (!name.endsWith(".glb")) continue;
    const id =
      name === "HEDCO-ensemble-study.glb"
        ? "071"
        : name.match(/^([0-9]{3})-/)?.[1];
    if (!id || (id === "071" && name !== "HEDCO-ensemble-study.glb")) continue;
    assert.ok(!files.has(id), "Duplicate export for " + id);
    files.set(id, join(folder, name));
  }
await mkdir(dir, { recursive: true });
await simplify.ready;
globalThis.FileReader = class {
  async readAsArrayBuffer(blob) {
    this.result = await blob.arrayBuffer();
    this.onloadend();
  }
};
// E, N, bearing from +X towards north, surface elevation, optional mounting
// slab [width,depth,height]. World axes and support survey in docs/uo-art.md.
const sites = {
  "021": ["Emergence", -635.2, -357.8, -152, 6.8811, [0.78, 0.69, 0.09]],
  "037": ["Life Dugout", -670.2, -453.6, 173, 7.2363],
  "042": ["New Horizons", -657.95, -347.1, 102, 7.0425, [1.28, 1.28, 0.33]],
  "045": ["Pegasus", -605.6, -243.6, -59, 20.55, [0.52, 0.52, 0.42]],
  "047": ["Prometheus", -518.4, -99.5, 164, 4.9997, [1.85, 1.05, 0.075]],
  "058": ["The Family Group", -506.2, -167.5, 5, 5.3185, [1.23, 1.02, 0.08]],
  "068": [
    "Deadfall of the Second Empire",
    -457.4,
    156.55,
    32,
    4.6023,
    [0.66, 0.66, 0.065],
  ],
  "072": [
    "Water Piece: For Michael",
    -500.2,
    -100.3,
    170,
    5.155,
    [1.68, 1, 0.42],
  ],
  "005": ["Akbar’s Garden", -286, -211.85, 44, 7.704],
  "022": ["Encounter", -479.4, -97.45, -166, 4.9202, [3.82, 1.22, 0.11]],
  "035": ["Lady", -574.8, -81.8, -63, 3.2576, [1.99, 1.68, 0.09]],
  "038": ["Luna", -226.65, -186.84, 46, 4.8241, [1.28, 0.79, 0.47]],
  "044": ["Opal Whiteley", -504.43, -201.03, 108, 7.3843],
  "049": [
    "Reflections of a Summer Day",
    -460.65,
    -95.4,
    -158,
    4.6796,
    [0.89, 0.89, 0.36],
  ],
  "070": ["Vigil", -578.21, -135.06, 90, 5.771],
  "071": ["Unity and Harmony", -624.2, -469.1, -29, 10.041],
};
const sha = (buf) => createHash("sha256").update(buf).digest("hex");
const result = [],
  outputs = [];
for (const [id, [title, e, n, yaw, ground, slab]] of Object.entries(
  sites,
).sort()) {
  assert.ok(files.has(id), "Missing local source for " + id);
  const src = await readFile(files.get(id));
  const gltf = await new GLTFLoader().parseAsync(
    src.buffer.slice(src.byteOffset, src.byteOffset + src.length),
    "",
  );
  gltf.scene.updateMatrixWorld(true);
  // The center of Pegasus is offset from the bearing at the bottom of its shaft.
  const pivot = new T.Vector3();
  if (id === "045") {
    const bearing = gltf.scene.children.find((mesh) =>
      mesh.name.includes("pivot"),
    );
    assert.ok(bearing, "Missing Pegasus bearing");
    new T.Box3().setFromObject(bearing, true).getCenter(pivot);
  }
  const height = ground + (slab?.[2] || 0),
    angle = T.MathUtils.degToRad(yaw);
  const parts = [],
    boxes = [];
  gltf.scene.traverse((m) => {
    if (!m.isMesh) return;
    const g = m.geometry.clone().applyMatrix4(m.matrixWorld);
    g.computeBoundingBox();
    let x = e,
      y = height,
      z = -n;
    if (id === "071" && parts.length) {
      [x, y, z] =
        parts.length === 1 ? [-625.55, 10.0891, 472] : [-622.6, 9.9979, 466.65];
      const center = g.boundingBox.getCenter(new T.Vector3());
      g.translate(-center.x, -g.boundingBox.min.y, -center.z);
      boxes.push([x - 0.8, -z - 0.7, x + 0.8, -z + 0.7]);
    }
    if (id === "045") g.translate(-pivot.x, 0, -pivot.z);
    g.rotateY(angle).translate(x, y, z);
    parts.push({ g, tint: m.material.color });
  });
  // Keep the existing platform, plinth, garden and gravel. Only add missing mounts.
  if (slab) {
    const [w, d, h] = slab;
    const g = (
      id === "042" || id === "068"
        ? new T.CylinderGeometry(w / 2, w / 2, h + 0.12, 24)
        : new T.BoxGeometry(w, h + 0.12, d)
    )
      .rotateY(angle)
      .translate(e, ground + (h - 0.12) / 2, -n);
    parts.push({ g, tint: new T.Color(0xbab4a4) });
  }
  // Narrow segments follow the rotated footprint without blocking nearby paths.
  const footprints = {
    "021": [0.67, 0.6],
    "037": [1.85, 0.47],
    "042": [1.16, 1.16],
    "045": null,
    "047": [1.85, 1.05],
    "058": [1.23, 1.02],
    "068": [0.66, 0.66],
    "072": [1.68, 1],

    "005": [3.93, 0.72],
    "022": [3.82, 1.22],
    "035": [1.92, 1.62],
    "038": [1.6, 0.68],
    "044": [0.62, 0.62],
    "049": [0.89, 0.89],
    "070": [0.6, 0.54],
    "071": [2.48, 0.8],
  };
  // Pegasus is on the roof of the west pavilion. Do not block paths below.
  const [w, d] = footprints[id] ?? [0, 1];
  const count = Math.ceil(w / d);
  for (let j = 0; j < count; j++) {
    const dist = w * ((j + 0.5) / count - 0.5),
      x = e + Math.cos(angle) * dist,
      y = n + Math.sin(angle) * dist;
    boxes.push(
      [x - d / 2, y - d / 2, x + d / 2, y + d / 2].map((k) => +k.toFixed(3)),
    );
  }
  const sourceFaces = parts.reduce((sum, { g }) => sum + g.index.count / 3, 0);
  const bounds = new T.Box3();
  for (const { g } of parts) {
    g.computeBoundingBox();
    bounds.union(g.boundingBox);
  }
  const rec = {
    ...(id === "045" ? { mount: "roof" } : {}),
    id,
    title,
    e,
    n,
    yaw,
    ground,
    top: +bounds.max.y.toFixed(4),
    boxes,
    source: sha(src),
  };
  for (const [tier, target] of [
    ["base", 1450],
    ["detail", 7850],
  ]) {
    const positions = [],
      colors = [],
      normals = [],
      indices = [];
    for (const { g, tint } of parts) {
      const { position: p, normal: norm, color: c } = g.attributes;
      const faces = g.index.count / 3,
        wanted = Math.min(
          faces,
          Math.max(18, Math.round((faces * target) / sourceFaces)),
        );
      const srcIndex = Uint32Array.from(g.index.array);
      if (wanted < faces && faces > 4500) {
        // Join coincident vertices at split normals before decimating the distant silhouette.
        const shared = new Map();
        for (let k = 0; k < srcIndex.length; k++) {
          const i = srcIndex[k],
            key = [p.getX(i), p.getY(i), p.getZ(i)].join(",");
          if (!shared.has(key)) shared.set(key, i);
          srcIndex[k] = shared.get(key);
        }
      }
      let idx = srcIndex;
      if (faces > wanted) {
        const used = Array.from(new Set(srcIndex)),
          compact = new Map(used.map((v, i) => [v, i]));
        const xyz = Float32Array.from(
          used.flatMap((v) => [p.getX(v), p.getY(v), p.getZ(v)]),
        );
        idx = simplify
          .simplify(
            srcIndex.map((v) => compact.get(v)),
            xyz,
            3,
            3 * wanted,
            1,
          )[0]
          .map((i) => used[i]);
      }
      const map = new Map();
      for (const i of idx) {
        if (!map.has(i)) {
          map.set(i, positions.length / 3);
          positions.push(p.getX(i), p.getY(i), p.getZ(i));
          normals.push(norm.getX(i), norm.getY(i), norm.getZ(i));
          for (const v of [
            tint.r * (c ? c.getX(i) : 1),
            tint.g * (c ? c.getY(i) : 1),
            tint.b * (c ? c.getZ(i) : 1),
          ])
            colors.push(Math.round(Math.min(1, v) * 255));
          colors.push(255);
        }
        indices.push(map.get(i));
      }
    }
    const geo = new T.BufferGeometry();
    geo.setAttribute("position", new T.Float32BufferAttribute(positions, 3));
    geo.setAttribute("normal", new T.Float32BufferAttribute(normals, 3));
    geo.setAttribute("color", new T.Uint8BufferAttribute(colors, 4, true));
    geo.setIndex(indices);
    geo.computeBoundingBox();
    const mesh = new T.Mesh(
      geo,
      new T.MeshStandardMaterial({
        vertexColors: true,
        roughness: 0.61,
        metalness: 0.21,
      }),
    );
    mesh.name = "UO-ART-" + id;
    mesh.userData = { asset_kind: "sculpture", asset_id: mesh.name };
    const bytes = Buffer.from(
      await new GLTFExporter().parseAsync(mesh, { binary: true }),
    );
    const digest = sha(bytes);
    const fname = id + "-" + tier + "-" + digest.slice(0, 10) + ".glb";
    const block = {
      x: Math.floor(e / 120),
      z: Math.floor(-n / 120),
      faces: indices.length / 3,
      bytes: bytes.length,
      bounds: [...geo.boundingBox.min, ...geo.boundingBox.max],
      url: folder + "/" + fname,
      sha256: digest,
    };
    console.log(id, tier, block.faces, block.bytes);
    assert.ok(bytes.length <= 265000);
    outputs.push([fname, bytes]);
    rec[tier] = block;
  }
  result.push(rec);
}
assert.ok(result.every((x) => x.base.faces <= 2200));
for (const [fname, bytes] of outputs) await writeFile(join(dir, fname), bytes);
await writeFile("src/uo-art.json", JSON.stringify(result, null, 2) + "\n");
