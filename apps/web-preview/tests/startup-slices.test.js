// SPDX-License-Identifier: Apache-2.0
import test from "node:test";
import assert from "node:assert/strict";
import * as THREE from "three";
import {
  createLoadPace,
  prepareDetailFrame,
  runInSlices,
} from "../src/startup-slices.js";
import { createRouter, prepareRouter } from "../src/routing.js";
import { stageTerrainGridCut } from "../src/site-terrain-grid.js";

test("startup pace follows real work, ignores regressions and caps a stalled frame", () => {
  const advance = createLoadPace();
  assert.equal(advance(0, 0), 0);
  assert.equal(advance(0.2, 10), 0.0125);
  assert.equal(advance(0, 30), 0.0125);
  assert.ok(advance(1, 2000) < 0.1);
  for (let time = 2016; time < 6000; time += 16) advance(0.25, time);
  assert.equal(advance(0.25, 6000), 0.25);
  assert.equal(advance(0.5, 6016, true), 0.5);
  assert.equal(advance(1, 6020, true), 1);
  const normal = createLoadPace();
  for (let now = 0; now <= 1000; now += 20)
    assert.ok(Math.abs(normal(1, now) - Math.min(1, now / 800)) < 1e-9);
});

test("a sustained two-frame-per-second preview can still finish on time", () => {
  const advance = createLoadPace();
  assert.equal(advance(1, 0), 0);
  assert.ok(advance(1, 500) < 0.1);
  for (let now = 1000; now <= 10000; now += 500) advance(1, now);
  assert.equal(advance(1, 10500), 1);
});

test("warming uses bounded passes and restores the live renderer and hierarchy on failure", async () => {
  const root = new THREE.Scene(),
    preview = new THREE.Group(),
    cam = new THREE.PerspectiveCamera();
  const box = new THREE.BoxGeometry(),
    material = new THREE.MeshBasicMaterial();
  for (let i = 0; i < 84; i++) root.add(new THREE.Mesh(box, material));
  const children = root.children.slice();
  let scissor = new THREE.Vector4(1, 2, 3, 4),
    clipped = false,
    passes = 0;
  const renderer = {
    extensions: { has: () => true },
    shadowMap: { needsUpdate: true },
    getScissorTest: () => clipped,
    getScissor: (v) => v.copy(scissor),
    setScissorTest: (x) => {
      clipped = x;
    },
    setScissor: (...args) => {
      scissor = args[0]?.isVector4
        ? args[0].clone()
        : new THREE.Vector4(...args);
    },
    compileAsync: async () => {},
    render(stage) {
      assert.ok(clipped);
      assert.equal(scissor.z, 0);
      assert.equal(this.shadowMap.needsUpdate, false);
      assert.ok(stage.children.length <= 80);
      if (++passes === 2) throw new Error("test driver failure");
    },
  };
  await assert.rejects(
    prepareDetailFrame(
      renderer,
      root,
      cam,
      preview,
      async (fn) => fn(),
      () => {},
      12,
    ),
    /test driver failure/,
  );
  assert.equal(passes, 2);
  assert.equal(clipped, false);
  assert.deepEqual(scissor.toArray(), [1, 2, 3, 4]);
  assert.equal(renderer.shadowMap.needsUpdate, true);
  assert.ok(
    children.every((c, i) => root.children[i] === c && c.parent === root),
  );
});

test("deferred navigation preserves order, costs and closures", async () => {
  const graph = {
    version: 1,
    nodes_enu_m: [
      [0, 0],
      [12, 0],
      [25, 0],
      [12, 4],
    ],
    edges: [
      [0, 1, 12, "road"],
      [1, 2, 13, "road"],
      [0, 3, 13, "path"],
      [3, 2, 14, "path"],
    ],
  };
  const args = [graph, () => true, (a, b) => b[0] !== 12 || b[1] !== 0];
  const reference = createRouter(...args),
    { router, connect } = prepareRouter(...args);
  await runInSlices(graph.edges, connect, async () => {});
  for (const a of graph.nodes_enu_m)
    for (const b of graph.nodes_enu_m)
      assert.deepEqual(router.route(a, b), reference.route(a, b));
});

test("terrain cuts preserve the original index, winding and retained triangle order", () => {
  const base = new THREE.Group(),
    art = new THREE.Group();
  for (const [root, name] of [
    [base, "terrain"],
    [art, "Eugene_terrain_and_land_cover_L2"],
  ]) {
    const mesh = new THREE.Mesh(new THREE.PlaneGeometry(15, 5, 3, 1));
    mesh.name = name;
    const v = mesh.geometry.attributes.position;
    for (let i = 0; i < 8; i++) v.setXYZ(i, (i % 4) * 5, 0, i < 4 ? -5 : 0);
    root.add(mesh);
  }
  const original = base.children[0].geometry.index.array.slice();
  const cuts = stageTerrainGridCut(art, base, [[5, 0]], false);
  for (const { geometry, index } of cuts) {
    assert.deepEqual(geometry.index.array, original);
    assert.equal(index.array.constructor, original.constructor);
    assert.deepEqual(
      [...index.array],
      [...original.slice(0, 6), ...original.slice(12)],
    );
  }
  assert.throws(
    () => stageTerrainGridCut(art, base, [[20, 0]], false),
    /source grid/,
  );
});
