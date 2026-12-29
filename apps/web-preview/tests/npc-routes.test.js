// SPDX-License-Identifier: Apache-2.0
import test from "node:test";
import assert from "node:assert/strict";
import * as THREE from "three";
import { readFileSync } from "node:fs";
import { createCampusLife } from "../src/life.js";
import {
  pathChains,
  continuousRuns,
  ridingLoop,
  addSiteWalks,
} from "../src/npc-routes.js";
import {
  compileActivityPath,
  sampleActivityPath,
} from "../src/activity-paths.js";
import { overlaps } from "../src/collision.js";
import { pedestrianMask } from "../src/pedestrian-detour.js";
import { updateQuadActivity } from "../src/paving-corridors-l2.js";

const stub = () => ({ root: new THREE.Group() });
const read = (name) =>
  JSON.parse(readFileSync(new URL("../public/scene/" + name, import.meta.url)));
const plain = (activity, opts = {}) =>
  createCampusLife({
    scene: new THREE.Scene(),
    studentFactory: stub,
    squirrelFactory: stub,
    activity,
    ...opts,
  });
const real = () =>
  updateQuadActivity(
    read("activity.json"),
    read("paving-corridors-l2/surfaces.json").quad_activity,
  );
const wide = {
  type: "Polygon",
  coordinates: [
    [
      [-56, -2],
      [56, -2],
      [56, 2],
      [-56, 2],
      [-56, -2],
    ],
  ],
};
const path = {
  id: "shared",
  surface: "pedestrian",
  points_enu_m: [
    [-50, 0, 0],
    [50, 0, 0],
  ],
};
const fixture = {
  paths: [path],
  prop_slots: [],
  version: 2,
  seed: 61312,
  pedestrian_regions: wide,
};

test("site paths never bridge a road or a hole, leave pavement, or bypass a blocked segment", async () => {
  const graph = {
    nodes_enu_m: [
      [0, 0],
      [20, 0],
      [40, 0],
      [60, 0],
      [120, 0],
    ],
    edges: [
      [0, 1, 20, "path"],
      [1, 2, 20, "path"],
      [2, 3, 20, "road"],
      [3, 4, 60, "connector"],
    ],
  };
  assert.equal(pathChains(graph).length, 1);
  const pieces = continuousRuns(
    [
      [0, 0],
      [40, 0],
    ],
    (x) => x < 19 || x > 21,
  );
  assert.equal(pieces.length, 2);
  assert.ok(
    pieces.every(
      (list) => list.every((p) => p[0] < 19) || list.every((p) => p[0] > 21),
    ),
  );
  const make = (clear) =>
    addSiteWalks(
      fixture,
      graph,
      [wide.coordinates],
      clear,
      () => 0,
      async () => {},
    );
  const generated = (await make(() => true)).paths.filter((p) => p.site);
  assert.equal(generated.length, 1);
  assert.ok(generated[0].points_enu_m.every((p) => p[0] <= 40));
  assert.equal((await make(() => false)).paths.length, 1);
});

test("bikes and scooters ride on the right and turn within a verified two-way strip", () => {
  const route = compileActivityPath(path);
  assert.equal(
    ridingLoop(
      route,
      (x, z) => Math.abs(z) < 0.8,
      () => true,
    ),
    null,
  );
  assert.equal(
    ridingLoop(
      route,
      () => true,
      () => false,
    ),
    null,
  );
  const loop = ridingLoop(route, pedestrianMask(wide), () => true);
  const a = sampleActivityPath(loop, 20),
    b = sampleActivityPath(loop, loop.length / 2 + 20);
  assert.ok(a.z > 0.8 && b.z < -0.8);
  assert.ok(Math.cos(a.yaw - b.yaw) < -0.99);
  const life = plain(fixture);
  let passed = false,
    previous = null;
  for (let i = 0; i < 2400; i++) {
    life.update(0.05);
    const riders = life
      .colliders()
      .filter((e) => ["bicycle-0", "scooter-0"].includes(e.id));
    const [one, two] = riders;
    assert.ok(!overlaps(one, two));
    const delta = one.x - two.x;
    if (
      previous !== null &&
      delta * previous <= 0 &&
      Math.cos(one.yaw - two.yaw) < -0.95
    ) {
      assert.ok(Math.abs(one.z - two.z) > 1.5);
      passed = true;
    }
    previous = delta;
  }
  assert.ok(passed);
});

test("dormant travelers retain their trip, avoid spawning on the player, then resume without duplicate bodies", () => {
  let player = { x: 500, y: 0, z: 0 };
  const life = plain(fixture, { getPlayer: () => player });
  for (let i = 0; i < 40; i++) life.update(0.05);
  const before = life.inspect("walk-0");
  life.setDensity(0);
  assert.equal(life.colliders().length, 0);
  assert.equal(life.state().retainedTrips, 12);
  player = {
    x: before.position.east,
    z: -before.position.north,
    y: before.position.height,
  };
  life.setDensity(1);
  assert.equal(life.inspect("walk-0"), null);
  assert.ok(life.state().pendingSpawns > 0);
  player.x = 500;
  life.update(0.8);
  life.update(0.01);
  const resumed = life.inspect("walk-0");
  assert.equal(resumed.seed, before.seed);
  assert.equal(resumed.path.id, before.path.id);
  assert.ok(Math.abs(resumed.path.progressM - before.path.progressM) < 0.1);
  life.setDensity(2);
  life.setDensity(2);
  const ids = life.colliders().map((e) => e.id);
  assert.equal(new Set(ids).size, ids.length);
  life.setDensity(0);
  life.update(0.8);
  assert.equal(life.state().allocatedInstances, 0);
  assert.equal(life.state().pendingSpawns, 0);
});

test("two minutes of fixed-seed Quad traffic stay on classified paths without sustained head-on stalls", () => {
  const activity = real(),
    allowed = pedestrianMask(activity.pedestrian_regions);
  for (const density of [2, 3]) {
    const life = plain(activity, { ground: () => 4 });
    life.setDensity(density);
    const last = new Map(),
      wait = new Map();
    let worst = 0;
    for (let tick = 0; tick < 2400; tick++) {
      life.update(0.05);
      if (tick % 5) continue;
      const positions = life
        .colliders()
        .filter((o) => ["walk", "bicycle", "scooter"].includes(o.kind));
      assert.equal(positions.length, density === 3 ? 30 : 12);
      for (const [i, o] of positions.entries()) {
        assert.ok(allowed(o.x, o.z), o.id);
        for (let j = 0; j < i; j++) assert.ok(!overlaps(o, positions[j]), o.id);
        const p = last.get(o.id);
        const d = p ? Math.hypot(o.x - p.x, o.z - p.z) : 0;
        assert.ok(d < 1.1, o.id);
        wait.set(o.id, p && d < 0.015 ? (wait.get(o.id) || 0) + 0.25 : 0);
        worst = Math.max(worst, wait.get(o.id));
        last.set(o.id, o);
      }
    }
    assert.ok(worst < 4, "Longest stationary interval " + worst);
  }
});
