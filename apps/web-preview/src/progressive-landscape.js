// SPDX-License-Identifier: Apache-2.0
import * as THREE from "three";
import { mapSurface } from "./fast-campus.js";
import { configureMask } from "./progressive-buildings.js";

export const BLOCK_METRES = 200;
const FADE_MS = 260;

function distanceToView(camera, center, frustum) {
  const distance = camera.position.distanceToSquared(center);
  return (frustum.containsPoint(center) ? 0 : 1e8) + distance;
}

function tileGeometry(source, field, tile) {
  const { nx } = field;
  const { left, bottom, columns, rows } = tile;
  const width = columns + 1,
    count = width * (rows + 1);
  const geometry = new THREE.BufferGeometry();
  for (const name of ["position", "normal", "color"]) {
    const original = source.getAttribute(name);
    if (!original) continue;
    if (original.isInterleavedBufferAttribute) {
      geometry.dispose();
      return null;
    }
    const stride = original.itemSize;
    const data = new original.array.constructor(count * stride);
    for (let j = 0; j <= rows; j++) {
      const start = ((bottom + j) * nx + left) * stride;
      data.set(
        original.array.subarray(start, start + width * stride),
        j * width * stride,
      );
    }
    geometry.setAttribute(
      name,
      new THREE.BufferAttribute(data, stride, original.normalized),
    );
  }
  const sourceIndex = source.index.array;
  const index = new Uint16Array(columns * rows * 6);
  let i = 0;
  for (let j = 0; j < rows; j++) {
    const start = ((bottom + j) * (nx - 1) + left) * 6;
    for (let k = start; k < start + columns * 6; k++) {
      const id = sourceIndex[k];
      const y = Math.floor(id / nx) - bottom,
        x = (id % nx) - left;
      if (y < 0 || y > rows || x < 0 || x > columns) {
        geometry.dispose();
        return null;
      }
      index[i++] = y * width + x;
    }
  }
  geometry.setIndex(new THREE.BufferAttribute(index, 1));
  geometry.computeBoundingSphere();
  return geometry;
}

export function createProgressiveTerrain(
  root,
  proxy,
  ranges,
  overview,
  contextFog,
) {
  const attribute = new THREE.BufferAttribute(
    new Float32Array(proxy.geometry.attributes.position.count),
    1,
  ).setUsage(THREE.DynamicDrawUsage);
  proxy.geometry.setAttribute("campusDetail", attribute);
  configureMask(proxy.material, "proxy", { value: 1 });
  const tiles = new THREE.Group();
  root.add(tiles);
  const waiting = [],
    active = [];
  const previewTiles = new Map();
  const frustum = new THREE.Frustum(),
    matrix = new THREE.Matrix4();
  let source,
    field,
    disposed = false,
    added = 0,
    total = 0,
    firstTileMs = null;

  function revealProxy(key, value) {
    for (const [first, count] of ranges.get(key) ?? []) {
      attribute.array.fill(value, first, first + count);
      attribute.addUpdateRange(first, count);
    }
    attribute.needsUpdate = true;
  }

  return {
    prepare({ scene, grade }) {
      if (source || disposed) return;
      const ground = scene.getObjectByName("Eugene_terrain_and_land_cover_L2");
      const [east, north, coarseSpacing] = overview.terrain;
      const { min_east_m, min_north_m, nx, ny, spacing_m } = grade;
      if (
        !ground?.geometry.index ||
        min_east_m !== east ||
        min_north_m !== north ||
        BLOCK_METRES % spacing_m ||
        BLOCK_METRES % coarseSpacing
      )
        return;
      const blocks = BLOCK_METRES / spacing_m;
      field = grade;
      source = new THREE.BufferGeometry();
      for (const [name, attribute] of Object.entries(
        ground.geometry.attributes,
      ))
        source.setAttribute(name, attribute);
      source.setIndex(ground.geometry.index);
      for (let y = 0; y < ny - 1; y += blocks) {
        for (let x = 0; x < nx - 1; x += blocks) {
          const columns = Math.min(blocks, nx - 1 - x),
            rows = Math.min(blocks, ny - 1 - y);
          waiting.push({
            key: `${x / blocks},${y / blocks}`,
            left: x,
            bottom: y,
            columns,
            rows,
            center: new THREE.Vector3(
              east + (x + columns / 2) * spacing_m,
              8,
              -(north + (y + rows / 2) * spacing_m),
            ),
          });
        }
      }
      total = waiting.length;
    },
    update(now, camera, reduced) {
      if (disposed || !source) return;
      for (let i = active.length - 1; i >= 0; i--) {
        const tile = active[i];
        const value = reduced ? 1 : Math.min((now - tile.start) / FADE_MS, 1);
        tile.progress.value = value;
        revealProxy(tile.key, value);
        if (value === 1) active.splice(i, 1);
      }
      if (!waiting.length) return;
      frustum.setFromProjectionMatrix(
        matrix.multiplyMatrices(
          camera.projectionMatrix,
          camera.matrixWorldInverse,
        ),
      );
      let best = 0;
      for (let i = 1; i < waiting.length; i++) {
        if (
          distanceToView(camera, waiting[i].center, frustum) <
          distanceToView(camera, waiting[best].center, frustum)
        )
          best = i;
      }
      const [tile] = waiting.splice(best, 1);
      const geometry = tileGeometry(source, field, tile);
      if (!geometry) return;
      const material = proxy.material.map
        ? mapSurface(geometry, proxy.material.map)
        : new THREE.MeshLambertMaterial({
            vertexColors: true,
            side: THREE.DoubleSide,
          });
      const progress = { value: reduced ? 1 : 0 };
      contextFog?.apply(material);
      configureMask(material, "in", progress);
      const mesh = new THREE.Mesh(geometry, material);
      mesh.onAfterRender = () => {
        if (!progress.value) return;
        firstTileMs ??= performance.now();
        mesh.onAfterRender = () => {};
      };
      tiles.add(mesh);
      previewTiles.set(tile.key, mesh);
      if (reduced) revealProxy(tile.key, 1);
      else active.push({ key: tile.key, start: now, progress });
      added++;
    },
    handoff(world) {
      // Retain visible terrain until its final tiles can replace it.
      world.add(proxy, tiles);
      waiting.length = active.length = 0;
    },
    cover(x, z) {
      const [east, north] = overview.terrain;
      const key = `${x - east / BLOCK_METRES},${-z - 1 - north / BLOCK_METRES}`;
      revealProxy(key, 1);
      const preview = previewTiles.get(key);
      if (preview) preview.visible = false;
    },
    state: () => ({ total, added, firstTileMs }),
    dispose() {
      disposed = true;
      source?.dispose();
      proxy.removeFromParent();
      proxy.geometry.dispose();
      proxy.material.dispose();
      tiles.removeFromParent();
      previewTiles.clear();
      waiting.length = active.length = 0;
      const retired = [...tiles.children];
      function release() {
        for (const tile of retired.splice(0, 8)) {
          tile.geometry.dispose();
          tile.material.dispose();
        }
        if (retired.length) requestAnimationFrame(release);
      }
      requestAnimationFrame(release);
    },
  };
}

export async function revealLandscape(
  root,
  camera,
  reduced,
  terrain,
  yieldFrame,
) {
  if (reduced) return null;
  const foundation =
    terrain && root.getObjectByName("Eugene_terrain_and_land_cover_L2");
  const names = [
    "pilot-trees-wood",
    "pilot-trees-foliage",
    "context-trees-rebuilt",
    "understory-rebuilt",
    "understory-planting-beds",
  ];
  const batches = new Map(),
    assembling = new Set();
  const groundKeys = new Set();
  const vegetationKeys = new Set();
  for (const mesh of [
    foundation,
    ...names.map((name) => root.getObjectByName(name)),
  ]) {
    if (!mesh?.visible || !mesh.geometry.index) continue;
    await new Promise((resolve) => setTimeout(resolve, 0));
    // Use the centroid on the grid so boundary triangles stay in their block.
    const ground = mesh === foundation;
    const { geometry } = mesh,
      positions = geometry.attributes.position,
      index = geometry.index;
    const byTile = new Map();
    let deadline = performance.now() + 5;
    const { start, count } = geometry.drawRange;
    for (let i = start; i < Math.min(index.count, start + count); i += 3) {
      if (
        yieldFrame &&
        (i - start) % 24576 === 0 &&
        performance.now() >= deadline
      ) {
        await yieldFrame();
        deadline = performance.now() + 5;
      }
      const id = index.array[i];
      const a = index.array[i + 1],
        b = index.array[i + 2];
      const x = Math.floor(
        (ground
          ? (positions.getX(id) + positions.getX(a) + positions.getX(b)) / 3
          : positions.getX(id)) / BLOCK_METRES,
      );
      const z = Math.floor(
        (ground
          ? (positions.getZ(id) + positions.getZ(a) + positions.getZ(b)) / 3
          : positions.getZ(id)) / BLOCK_METRES,
      );
      const key = `${x},${z}`;
      if (!byTile.has(key)) byTile.set(key, []);
      byTile.get(key).push(id, a, b);
    }
    if (!byTile.size) continue;
    const owner = { mesh, start, count, remaining: byTile.size, blocks: [] };
    assembling.add(owner);
    const point = new THREE.Vector3();
    for (const [key, indices] of byTile) {
      if (yieldFrame && performance.now() >= deadline) {
        await yieldFrame();
        deadline = performance.now() + 5;
      }
      const part = new THREE.BufferGeometry();
      for (const [attributeName, attribute] of Object.entries(
        geometry.attributes,
      ))
        part.setAttribute(attributeName, attribute);
      part.setIndex(
        new THREE.BufferAttribute(new index.array.constructor(indices), 1),
      );
      const bounds = new THREE.Box3();
      for (const id of indices)
        bounds.expandByPoint(point.fromBufferAttribute(positions, id));
      part.boundingSphere = bounds.getBoundingSphere(new THREE.Sphere());
      const block = new THREE.Mesh(part, mesh.material);
      block.castShadow = mesh.castShadow;
      block.receiveShadow = mesh.receiveShadow;
      block.customDepthMaterial = mesh.customDepthMaterial;
      block.visible = false;
      mesh.add(block);
      owner.blocks.push(block);
      if (ground) groundKeys.add(key);
      else vegetationKeys.add(key);
      if (!batches.has(key)) {
        const [x, z] = key.split(",").map(Number);
        batches.set(key, {
          key,
          center: new THREE.Vector3(
            (x + 0.5) * BLOCK_METRES,
            8,
            (z + 0.5) * BLOCK_METRES,
          ),
          parts: [],
          groundBounds: ground ? [x, z] : null,
        });
      }
      batches.get(key).parts.push({ block, owner });
    }
    geometry.setDrawRange(0, 0);
  }
  const waiting = [...batches.values()];
  let groundRemaining = groundKeys.size;
  let vegetationRemaining = vegetationKeys.size;
  let previousFrame;
  const frustum = new THREE.Frustum(),
    matrix = new THREE.Matrix4();
  return {
    keepTerrain: groundRemaining > 0,
    get shadowsPending() {
      return vegetationRemaining > 0;
    },
    update(now) {
      if (!waiting.length) return;
      for (const { mesh, blocks } of assembling)
        for (const block of blocks) block.material = mesh.material;
      // Keep steady progress when the browser already renders at a low rate.
      const limit =
        previousFrame === undefined
          ? 2
          : THREE.MathUtils.clamp(Math.ceil((now - previousFrame) / 40), 2, 8);
      previousFrame = now;
      frustum.setFromProjectionMatrix(
        matrix.multiplyMatrices(
          camera.projectionMatrix,
          camera.matrixWorldInverse,
        ),
      );
      waiting.sort(
        (a, b) =>
          distanceToView(camera, a.center, frustum) -
          distanceToView(camera, b.center, frustum),
      );
      for (let i = 0; i < limit && waiting.length; i++) {
        const batch = waiting.shift();
        for (const { block, owner } of batch.parts) {
          block.visible = true;
          if (--owner.remaining) continue;
          const { mesh, start, count, blocks } = owner;
          mesh.geometry.setDrawRange(start, count);
          for (const part of blocks) {
            // The original mesh still uses the vertex buffers.
            for (const name of Object.keys(part.geometry.attributes))
              part.geometry.deleteAttribute(name);
            part.geometry.dispose();
            part.removeFromParent();
          }
          assembling.delete(owner);
        }
        if (vegetationKeys.has(batch.key)) vegetationRemaining--;
        if (batch.groundBounds) {
          terrain.cover(...batch.groundBounds);
          if (!--groundRemaining) terrain.dispose();
        }
      }
    },
    state: () => ({
      total: batches.size,
      shown: batches.size - waiting.length,
      ground: groundKeys.size - groundRemaining,
      groundTotal: groundKeys.size,
      vegetation: vegetationKeys.size - vegetationRemaining,
      vegetationTotal: vegetationKeys.size,
    }),
  };
}
