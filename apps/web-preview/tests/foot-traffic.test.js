// SPDX-License-Identifier: Apache-2.0
import test from "node:test";
import assert from "node:assert/strict";
import * as T from "three";
import { population, footTraffic, trafficBudget } from "../src/foot-traffic.js";
import { actorGrid } from "../src/actor-grid.js";
import { overlaps } from "../src/collision.js";
import { randomSource } from "../src/npc-templates.js";
import { createCampusLife } from "../src/life.js";
import { createCrowd } from "../src/instanced-students.js";

const count = (c) => c.walk + c.extra + c.scooter + c.bicycle;
test("Eugene foot traffic rises at 08:00, falls after 18:00 and meets across midnight", () => {
  assert.equal(footTraffic(1440), footTraffic(0));
  assert.equal(footTraffic(undefined), 1);
  assert.ok(footTraffic(8 * 60 + 1) > footTraffic(8 * 60));
  assert.equal(footTraffic(18 * 60), 1);
  for (let i = 480; i < 540; i++)
    assert.ok(footTraffic(i) < footTraffic(i + 1));
  for (let i = 1080; i < 1440; i++)
    assert.ok(footTraffic(i) > footTraffic(i + 1));
  for (const mobile of [false, true]) {
    for (let i = 0; i < 1440; i++) {
      const values = [0, 1, 2, 3].map((l) => count(population(l, i, mobile)));
      assert.equal(values[0], 0);
      assert.deepEqual(
        values,
        values.slice().sort((a, b) => a - b),
      );
      assert.ok(values[3] <= (mobile ? 96 : 200));
    }
    assert.equal(count(population(2, 0, mobile)), 1);
    assert.equal(count(population(2, 720, mobile)), mobile ? 60 : 120);
  }
});
test("one long frame does not shed pedestrians and recovery takes longer than reduction", () => {
  for (const mobile of [false, true]) {
    const q = trafficBudget(mobile);
    q.sample(0.174);
    q.sample(8);
    for (let i = 0; i < 80; i++) q.sample(0.02);
    assert.equal(q.scale, 1);
    for (let i = 0; i < 160; i++) q.sample(0.065);
    assert.equal(q.scale, 0.35);
    for (let i = 0; i < 280; i++) q.sample(0.02);
    assert.equal(q.scale, 0.35);
    for (let i = 0; i < 960; i++) q.sample(0.02);
    assert.equal(q.scale, 1);
  }
});
test("local collision lookup agrees with exhaustive capsule checks across cells, turns and removal", () => {
  const grid = actorGrid(),
    rng = randomSource(911),
    actors = [];
  function body(i) {
    return {
      x: rng() * 80 - 40,
      z: rng() * 80 - 40,
      y: rng() * 2,
      height: 1.8,
      yaw: rng() * 6.28,
      radius: 0.25 + 0.65 * rng(),
      halfLength: i % 5 ? 0 : 2.7,
    };
  }
  for (let i = 0; i < 200; i++) {
    const a = { body: body(i) };
    grid.place(a);
    actors.push(a);
  }
  for (let i = 0; i < 1100; i++) {
    const a = actors[i % actors.length];
    a.body = body(i);
    grid.place(a);
    const margin = [0, 0.06, 0.15, 1.5][i % 4];
    assert.equal(
      !!grid.blocker(a.body, a, margin),
      actors.some((x) => x !== a && overlaps(a.body, x.body, margin)),
    );
    if (i % 13 === 0) grid.remove(actors.pop());
  }
  for (const a of actors) grid.remove(a);
  assert.ok(actors.every((a) => grid.blocker(a.body) === null));
});
test("extra students share one draw, yield to demand changes and release all collision bodies on Off", () => {
  const scene = new T.Scene(),
    camera = new T.PerspectiveCamera(53, 1, 0.01, 500);
  camera.position.set(0, 70, 70);
  camera.lookAt(0, 0, 0);
  camera.updateMatrixWorld(true);
  let minute = 12 * 60;
  const stub = () => ({ root: new T.Group() });
  const paths = Array.from({ length: 18 }, (_, i) => ({
    id: "walkway-" + i,
    surface: "pedestrian",
    points_enu_m: [
      [-60, 4 * i - 34, 0],
      [60, 4 * i - 34, 0],
    ],
  }));
  const life = createCampusLife({
    scene,
    camera,
    studentFactory: stub,
    activity: { version: 2, paths, prop_slots: [] },
    minuteOfDay: () => minute,
  });
  assert.equal(life.state().students, 8);
  assert.equal(scene.getObjectByName("Students on campus paths"), undefined);
  life.enableCrowd(createCrowd);
  const advance = (n, dt = 0.016) => {
    for (let i = 0; i < n; i++) life.update(dt);
  };
  advance(1);
  assert.ok(life.state().students < 20);
  advance(145);
  let state = life.state();
  assert.equal(state.people, 120);
  assert.equal(state.crowd.draws, 1);
  assert.equal(state.crowd.extra, 108);
  const target = life.inspect("walk-20");
  assert.equal(target.path.surface, "pedestrian");
  assert.ok(
    life.blockedPlayer(
      target.position.east,
      -target.position.north,
      target.position.height,
    ),
  );
  assert.equal(life.pickables().length, life.instanceCount);
  minute = 0;
  advance(3);
  assert.ok(life.people > 1 && life.people < 120);
  minute = 720;
  advance(100);
  assert.equal(life.people, 120);
  minute = 0;
  advance(60);
  assert.equal(life.people, 1);
  assert.equal(life.state().crowd.draws, 0);
  minute = 720;
  advance(2);
  life.setDensity(0);
  advance(12);
  assert.equal(life.instanceCount, 0);
  assert.equal(life.people, 0);
  assert.equal(life.colliders().length, 0);
  assert.equal(scene.getObjectByName("Students on campus paths"), undefined);
  life.setDensity(2);
  advance(130);
  assert.equal(life.people, 120);
  assert.deepEqual(life.inspect("walk-20").properties, target.properties);
  assert.equal(
    new Set(life.colliders().map((e) => e.id)).size,
    life.instanceCount,
  );
});
