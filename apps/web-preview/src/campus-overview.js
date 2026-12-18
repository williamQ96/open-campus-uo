// SPDX-License-Identifier: Apache-2.0
import * as THREE from "three";
import { finishBuildings, mapSurface, createCanopy } from "./fast-campus.js";
import { insidePolygon } from "./world.js";
import { createProgressiveBuildings } from "./progressive-buildings.js";
import {
  BLOCK_METRES,
  createProgressiveTerrain,
} from "./progressive-landscape.js";

function mesh(positions, color) {
  const geometry = new THREE.BufferGeometry();
  geometry.setAttribute(
    "position",
    new THREE.Float32BufferAttribute(positions, 3),
  );
  geometry.computeVertexNormals();
  return new THREE.Mesh(
    geometry,
    new THREE.MeshLambertMaterial({ color, side: THREE.DoubleSide }),
  );
}

function appendBuilding(ring, base, top, height, roofs, walls) {
  const outline = ring.map(([e, n]) => new THREE.Vector2(e, n));
  const roof = ([e, n]) => [e, top, -n];
  const foot = ([e, n]) => [e, Math.min(base, height(e, n)), -n];
  for (const triangle of THREE.ShapeUtils.triangulateShape(outline, []))
    for (const i of triangle) roofs.push(...roof(ring[i]));
  for (let i = 0; i < ring.length; i++) {
    const a = ring[i],
      b = ring[(i + 1) % ring.length];
    walls.push(
      ...roof(a),
      ...foot(a),
      ...roof(b),
      ...roof(b),
      ...foot(a),
      ...foot(b),
    );
  }
}

export function createCampusOverview(data, contextFog, fast) {
  if (data?.version !== 2) throw new Error("Unsupported campus overview.");
  const [east, north, spacing, width, rows, heights] = data.terrain;
  const land = [],
    roads = [],
    roofs = fast?.positions[0] ?? [],
    walls = fast?.positions[1] ?? [];
  const ground = (x, n, i, j) => [
    east + (x + i) * spacing,
    heights[(n + j) * width + x + i],
    -(north + (n + j) * spacing),
  ];
  const height = (x, n) => {
    const [u, v] = [
      THREE.MathUtils.clamp((x - east) / spacing, 0, width - 1),
      THREE.MathUtils.clamp((n - north) / spacing, 0, rows - 1),
    ];
    const i = Math.min(Math.floor(u), width - 2),
      j = Math.min(Math.floor(v), rows - 2),
      a = u - i,
      b = v - j;
    const h = (dx, dy) => heights[(j + dy) * width + i + dx];
    return a + b <= 1
      ? h(0, 0) + a * (h(1, 0) - h(0, 0)) + b * (h(0, 1) - h(0, 0))
      : h(1, 1) + (1 - a) * (h(0, 1) - h(1, 1)) + (1 - b) * (h(1, 0) - h(1, 1));
  };
  for (let j = 0; j < rows - 1; j++) {
    for (let i = 0; i < width - 1; i++) {
      const a = ground(i, j, 0, 0),
        b = ground(i, j, 1, 0),
        c = ground(i, j, 0, 1),
        d = ground(i, j, 1, 1);
      land.push(...a, ...b, ...c, ...c, ...b, ...d);
    }
  }
  if (!fast?.map)
    for (const [roadWidth, points] of data.roads) {
      for (let i = 1; i < points.length; i++) {
        const [x, n] = points[i - 1],
          [dx, dn] = [points[i][0] - x, points[i][1] - n],
          length = Math.hypot(dx, dn);
        if (length < 0.01) continue;
        const steps = Math.ceil(length / 9),
          nx = (dn * roadWidth) / (2 * length),
          nn = (-dx * roadWidth) / (2 * length);
        const at = (t, side) => {
          const e = x + dx * t + nx * side,
            y = n + dn * t + nn * side;
          return [e, height(e, y) + 0.78, -y];
        };
        for (let j = 0; j < steps; j++) {
          const a = at(j / steps, -1),
            b = at(j / steps, 1),
            c = at((j + 1) / steps, -1),
            d = at((j + 1) / steps, 1);
          roads.push(...a, ...b, ...c, ...c, ...b, ...d);
        }
      }
    }
  const slots = new Map();
  if (fast) {
    let r = 0,
      w = 0;
    for (const [i, [id]] of data.buildings.entries()) {
      const [nr, nw] = fast.lengths[i];
      slots.set(id, [r, nr, w, nw]);
      r += nr;
      w += nw;
    }
  } else
    for (const [id, base, top, ring] of data.buildings) {
      const roofFirst = roofs.length / 3,
        wallFirst = walls.length / 3;
      appendBuilding(ring, base, top, height, roofs, walls);
      slots.set(id, [
        roofFirst,
        roofs.length / 3 - roofFirst,
        wallFirst,
        walls.length / 3 - wallFirst,
      ]);
    }
  const root = new THREE.Group();
  root.name = "First-frame campus geometry";
  const roof = mesh(roofs, 0xe7e3db),
    wall = mesh(walls, 0xd9d6ce);
  if (fast) finishBuildings(roof, wall, fast);
  const proxies = new THREE.Group();
  proxies.add(roof, wall);
  const ranges = new Map(
    Array.from(slots, ([id, [r, nr, w, nw]]) => [
      id,
      [
        [roof, r, nr],
        [wall, w, nw],
      ],
    ]),
  );
  const buildings = createProgressiveBuildings(proxies, [roof, wall], ranges);
  const groundMesh = mesh(land, 0xa4ae87);
  root.add(groundMesh, buildings.root);
  if (fast?.map) {
    groundMesh.material.dispose();
    groundMesh.material = mapSurface(groundMesh.geometry, fast.map);
    const texture = fast.map;
    groundMesh.material.addEventListener("dispose", () => texture.dispose());
  } else root.add(mesh(roads, 0x7c817c));
  const canopy = fast ? createCanopy(fast.trees, contextFog, height) : null;
  if (canopy) root.add(canopy.mesh);
  root.traverse((object) => {
    if (object.isMesh) contextFog?.apply(object.material);
  });
  const groundRanges = new Map(),
    cells = BLOCK_METRES / spacing;
  if (Number.isInteger(cells)) {
    for (let row = 0; row < rows - 1; row++) {
      for (let x = 0; x < width - 1; x += cells) {
        const key = `${x / cells},${Math.floor(row / cells)}`;
        if (!groundRanges.has(key)) groundRanges.set(key, []);
        groundRanges
          .get(key)
          .push([
            (row * (width - 1) + x) * 6,
            Math.min(cells, width - 1 - x) * 6,
          ]);
      }
    }
  }
  return {
    root,
    canopy,
    buildings,
    terrain: createProgressiveTerrain(
      root,
      groundMesh,
      groundRanges,
      data,
      contextFog,
    ),
  };
}

export function missingOverviewBuildings(data, records) {
  if (!data) return [];
  const retainedIds = new Set(records.map(({ id }) => id));
  return data.buildings.flatMap(([id, base, top, ring]) => {
    if (retainedIds.has(id)) return [];
    // A failed identity replacement can leave its predecessor in the scene.
    // Sample inside the outline to avoid drawing a second mesh over that model.
    const east = ring.reduce((sum, [e]) => sum + e, 0) / ring.length;
    const north = ring.reduce((sum, [, n]) => sum + n, 0) / ring.length;
    const overlaps = records.some(({ footprint_enu_m: previous }) =>
      ring.every(([e, n]) =>
        insidePolygon((e + east) / 2, (n + north) / 2, previous),
      ),
    );
    if (overlaps) return [];
    return [
      {
        id,
        base_z_m: base,
        roof_z_m: top,
        height_m: top - base,
        footprint_enu_m: ring,
      },
    ];
  });
}

export function createOverviewFallback(record, height) {
  const faces = [];
  appendBuilding(
    record.footprint_enu_m,
    record.base_z_m,
    record.roof_z_m,
    height,
    faces,
    faces,
  );
  const building = mesh(faces, 0xc5bca9);
  building.name = record.id;
  building.userData = { asset_kind: "building", asset_id: record.id };
  building.castShadow = true;
  building.receiveShadow = true;
  return building;
}

export function createReviewPriority(camera, locations, buildings = []) {
  const frustum = new THREE.Frustum(),
    matrix = new THREE.Matrix4(),
    previous = new THREE.Matrix4(),
    point = new THREE.Vector3(),
    sphere = new THREE.Sphere();
  const boundsById = new Map(
    buildings.map(([id, base, top, ring]) => {
      const box = new THREE.Box3();
      for (const [east, north] of ring) {
        box.expandByPoint(point.set(east, base, -north));
        box.expandByPoint(point.set(east, top, -north));
      }
      return [id, box];
    }),
  );
  const areas = new Map();
  function area(id) {
    if (areas.has(id)) return areas.get(id);
    const box = boundsById.get(id);
    let value = 0;
    if (box && frustum.intersectsBox(box)) {
      let minX = 1,
        minY = 1,
        maxX = -1,
        maxY = -1;
      for (const x of [box.min.x, box.max.x])
        for (const y of [box.min.y, box.max.y])
          for (const z of [box.min.z, box.max.z]) {
            point.set(x, y, z).applyMatrix4(camera.matrixWorldInverse);
            if (point.z >= -camera.near) continue;
            point.applyMatrix4(camera.projectionMatrix);
            minX = Math.min(minX, point.x);
            minY = Math.min(minY, point.y);
            maxX = Math.max(maxX, point.x);
            maxY = Math.max(maxY, point.y);
          }
      value =
        Math.max(0, Math.min(1, maxX) - Math.max(-1, minX)) *
        Math.max(0, Math.min(1, maxY) - Math.max(-1, minY));
    }
    areas.set(id, value);
    return value;
  }
  return (url, ids = []) => {
    camera.updateMatrixWorld();
    matrix.multiplyMatrices(camera.projectionMatrix, camera.matrixWorldInverse);
    if (!previous.equals(matrix)) {
      previous.copy(matrix);
      frustum.setFromProjectionMatrix(matrix);
      areas.clear();
    }
    const largest = ids.reduce((best, id) => Math.max(best, area(id)), 0);
    if (largest) return -largest;
    const bounds = locations?.[url];
    if (!bounds) return Number.POSITIVE_INFINITY;
    const [west, south, east, north] = bounds;
    sphere.center.set((west + east) / 2, 8, -(south + north) / 2);
    sphere.radius = Math.max(15, Math.hypot(east - west, north - south) / 2);
    point.copy(sphere.center).project(camera);
    return (
      1 +
      (frustum.intersectsSphere(sphere) ? 0 : 10_000) +
      Math.hypot(point.x, point.y) * 200 +
      camera.position.distanceTo(sphere.center) * 0.01
    );
  };
}

export async function loadQueued(jobs, priority, onSettled, limit = 8) {
  const queued = jobs.map((run, i) => ({ run, i }));
  const output = new Array(jobs.length);
  await Promise.all(
    Array.from({ length: Math.min(limit, jobs.length) }, async () => {
      while (queued.length) {
        let closest = 0;
        let score = priority(queued[0].i);
        for (let i = 1; i < queued.length; i++) {
          const candidate = priority(queued[i].i);
          if (candidate < score) {
            score = candidate;
            closest = i;
          }
        }
        const [{ run, i }] = queued.splice(closest, 1);
        try {
          output[i] = await run();
        } catch (error) {
          // An isolated rejection must not stop this worker or its peers.
          console.warn(
            "Exterior refinement unavailable; retaining existing geometry.",
            error,
          );
          output[i] = null;
        } finally {
          onSettled();
        }
      }
    }),
  );
  return output;
}
