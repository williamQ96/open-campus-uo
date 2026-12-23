// SPDX-License-Identifier: Apache-2.0
import test from "node:test";
import assert from "node:assert/strict";
import { Box3, BoxGeometry, Group } from "three";
import {
  createScooter,
  rideInput,
  rideSpeed,
  bindScooterPose,
} from "../src/scooter.js";
import { movementInput, RUN_SPEED } from "../src/touch.js";
import { movePlayer } from "../src/world.js";

test("scooter respects analog input and caps sprint and diagonal speed", () => {
  assert.ok(rideSpeed > RUN_SPEED);
  for (const sprint of [true, false]) {
    const v = rideInput(movementInput(1, -1, sprint), true);
    assert.ok(Math.abs(Math.hypot(v.forward, v.right) - rideSpeed) < 1e-6);
  }
  const half = rideInput(
    movementInput(0, 0, false, { forward: 0.5, right: 0 }),
    false,
  );
  assert.equal(half.forward, rideSpeed / 2);
  assert.equal(rideInput(movementInput(0, 0, false), false).speed, 0);
});
test("scooter is unoccupied and grounded and uses the existing collision substeps", () => {
  const { root, roll } = createScooter();
  const bounds = new Box3().setFromObject(root);
  assert.ok(Math.abs(bounds.min.y) < 1e-5 && bounds.max.y < 1.3);
  roll(0.127);
  assert.equal(root.children[0].rotation.x, 1);
  assert.equal(root.children[1].rotation.x, 1);
  const p = { x: 0, y: 0, z: 0 };
  movePlayer(
    p,
    { x: rideSpeed * 0.25, z: 0 },
    [],
    100,
    null,
    false,
    (x) => x >= 1 && x < 1.21,
  );
  assert.ok(p.x < 1 && p.x > 0);
  assert.equal(bindScooterPose(new Group()), null);
});

test("the rider and tires share the grade and clear raised pavement", () => {
  const scooter = createScooter(),
    scene = new Group(),
    hero = new Group();
  scene.add(hero);
  const position = hero.position.clone();
  scooter.place(hero, position, (_x, z) => 0.1 * z, true);
  assert.ok(Math.abs(hero.rotation.x + Math.atan(0.1)) < 1e-6);
  assert.ok(hero.quaternion.equals(scooter.root.quaternion));
  const road = scooter.root.clone();
  road.geometry = new BoxGeometry(3, 0.06, 3);
  road.name = "test-markings";
  road.position.y = 0.03;
  road.rotation.set(0, 0, 0);
  const detail = new Group();
  detail.add(road, hero);
  scooter.place(hero, position, () => 0, true);
  assert.equal(scooter.root.parent, detail);
  assert.ok(Math.abs(hero.position.y - 0.06) < 1e-5);
  assert.equal(position.y, 0);
});
