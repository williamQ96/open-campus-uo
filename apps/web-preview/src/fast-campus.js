// SPDX-License-Identifier: Apache-2.0
import * as THREE from "three";
import { MeshoptDecoder } from "three/addons/libs/meshopt_decoder.module.js";
import { read } from "three/addons/libs/ktx-parse.module.js";
import { configureMask } from "./progressive-buildings.js";

const bytes = (text) =>
  Uint8Array.fromBase64
    ? Uint8Array.fromBase64(text)
    : Uint8Array.from(atob(text), (c) => c.charCodeAt(0));
export async function decodeOverview(packet) {
  const { data, geometry, lengths, colors, facade } = packet;
  if (
    data.version !== 2 ||
    colors.length !== data.buildings.length ||
    lengths.length !== colors.length
  )
    throw Error("Invalid overview index");
  await MeshoptDecoder.ready;
  const positions = geometry.map(([count, encoded], i) => {
    if (count !== lengths.reduce((n, row) => n + row[i], 0))
      throw Error("Invalid overview mesh");
    const packed = new Int16Array(count * 4);
    MeshoptDecoder.decodeVertexBuffer(
      new Uint8Array(packed.buffer),
      count,
      8,
      bytes(encoded),
    );
    const pos = new Float32Array(count * 3);
    for (let j = 0; j < count; j++) {
      pos[j * 3] = packed[j * 4] / 20;
      pos[j * 3 + 1] = packed[j * 4 + 1] / 100;
      pos[j * 3 + 2] = packed[j * 4 + 2] / 20;
    }
    return pos;
  });
  const textures = facade.map((encoded, i) => {
    const { levels, pixelWidth, pixelHeight, vkFormat } = read(bytes(encoded));
    if (
      vkFormat !== (i ? 37 : 43) ||
      levels[0].levelData.length !== pixelWidth * pixelHeight * 4
    )
      throw Error("Invalid facade tile");
    const tile = new THREE.DataTexture(
      levels[0].levelData,
      pixelWidth,
      pixelHeight,
    );
    if (!i) tile.colorSpace = THREE.SRGBColorSpace;
    tile.wrapS = tile.wrapT = THREE.RepeatWrapping;
    tile.generateMipmaps = true;
    tile.minFilter = THREE.LinearMipmapLinearFilter;
    tile.magFilter = THREE.LinearFilter;
    tile.needsUpdate = true;
    return tile;
  });
  return { ...packet, positions, textures };
}

export function finishBuildings(roof, wall, { textures, colors, lengths }) {
  const color = new THREE.Color();
  for (const [index, mesh] of [roof, wall].entries()) {
    const { geometry, material } = mesh,
      p = geometry.attributes.position;
    const rgb = new Float32Array(3 * p.count);
    let start = 0;
    for (let i = 0; i < colors.length; i++) {
      color.setHex(colors[i][1 - index]);
      const end = start + lengths[i][index];
      while (start < end) color.toArray(rgb, 3 * start++);
    }
    geometry.setAttribute("color", new THREE.BufferAttribute(rgb, 3));
    material.color.set(0xffffff);
    material.vertexColors = true;
  }
  const p = wall.geometry.attributes.position,
    uv = new Float32Array(p.count * 2);
  for (let i = 0; i < p.count; i += 6) {
    const span = Math.max(
      1,
      Math.round(
        Math.hypot(p.getX(i) - p.getX(i + 2), p.getZ(i) - p.getZ(i + 2)) / 3.4,
      ),
    );
    const floors = Math.max(1, Math.round((p.getY(i) - p.getY(i + 1)) / 3.7));
    uv.set([0, floors, 0, 0, span, floors, span, floors, 0, 0, span, 0], 2 * i);
  }
  wall.geometry.setAttribute("uv", new THREE.BufferAttribute(uv, 2));
  [wall.material.map, wall.material.normalMap] = textures;
  wall.material.normalScale.setScalar(0.48);
  wall.material.addEventListener("dispose", () =>
    textures.forEach((t) => t.dispose()),
  );
}

// The orthographic bake is already lit. Share it between the initial grid
// and graded tiles until each authored landscape tile takes over.
export function mapSurface(geometry, map) {
  const p = geometry.attributes.position,
    uv = new Float32Array(p.count * 2);
  for (let i = 0; i < p.count; i++) {
    uv[i * 2] = 0.5 + p.getX(i) / 2000;
    uv[i * 2 + 1] = 0.5 - p.getZ(i) / 2000;
  }
  geometry.setAttribute("uv", new THREE.BufferAttribute(uv, 2));
  return new THREE.MeshBasicMaterial({ map, side: THREE.DoubleSide });
}

export function createCanopy(rows, fog, height) {
  const count = Object.values(rows).reduce((n, items) => n + items.length, 0);
  const geometry = new THREE.IcosahedronGeometry(1, 0);
  const level = new THREE.InstancedBufferAttribute(
    new Float32Array(count),
    1,
  ).setUsage(THREE.DynamicDrawUsage);
  geometry.setAttribute("campusDetail", level);
  const material = new THREE.MeshLambertMaterial({ flatShading: true });
  configureMask(material, "proxy", { value: 1 });
  fog?.apply(material);
  const mesh = new THREE.InstancedMesh(geometry, material, count);
  mesh.name = "Overview crowns";
  // A tree can contain several foliage shells. Group nearby shells for
  // trunk placement, while keeping retirement tied to their source block.
  const trunks = new THREE.CylinderGeometry(0.11, 0.19, 1, 5, 1, true);
  trunks.setAttribute("campusDetail", level);
  const wood = new THREE.InstancedMesh(trunks, material, count);
  const root = new THREE.Group();
  root.add(mesh, wood);

  const matrix = new THREE.Matrix4(),
    color = new THREE.Color(),
    groups = new Map();
  let index = 0;
  for (const [key, items] of Object.entries(rows)) {
    groups.set(key, { start: index, count: items.length });
    const stems = new Set();
    for (const [x, y, z, r, h] of items) {
      const cell = Math.round(x / 35) + "," + Math.round(z / 35);
      const base = height(x / 10, -z / 10) - 1;
      const length = stems.has(cell) ? 0 : Math.max(0, y / 10 - base);
      stems.add(cell);
      wood.setMatrixAt(
        index,
        matrix
          .makeScale(1, length, 1)
          .setPosition(x / 10, base + length / 2, z / 10),
      );
      wood.setColorAt(index, color.setHex(0x745139));
      mesh.setMatrixAt(
        index,
        matrix
          .makeScale(r / 10, h / 10, r / 10)
          .setPosition(x / 10, y / 10, z / 10),
      );
      mesh.setColorAt(
        index,
        color.setHex(
          h > r * 1.65
            ? 0x456638
            : [0x74994d, 0x97ae5c, 0x547e45, 0x658747][index % 4],
        ),
      );
      index++;
    }
  }
  const fading = new Set();
  return {
    mesh: root,
    count,
    keys: [...groups.keys()],
    retire(key, progress) {
      const group = groups.get(key);
      if (!group) return;
      group.progress = progress;
      fading.add(group);
      groups.delete(key);
    },
    update() {
      for (const g of fading) {
        level.array.fill(g.progress.value, g.start, g.start + g.count);
        level.addUpdateRange(g.start, g.count);
        level.needsUpdate = true;
        if (g.progress.value === 1) fading.delete(g);
      }
      if (!groups.size && !fading.size) {
        root.removeFromParent();
        wood.dispose();
        trunks.dispose();
        mesh.dispose();
        geometry.dispose();
        material.dispose();
        return true;
      }
    },
  };
}
