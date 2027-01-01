// SPDX-License-Identifier: Apache-2.0
import test from "node:test";
import assert from "node:assert/strict";
import * as T from "three";
import { daylight, initialSeason } from "../src/daylight.js";
import { createLighting, addSeasonalMaterial } from "../src/scene-light.js";
import { streetSites } from "../src/street-lighting.js";
import sites from "../data/environment-sites.json" with { type: "json" };
import { createCampusClock, createTimeline } from "../src/campus-time.js";
test("Eugene dawn and dusk follow the selected clock at every preview speed", () => {
  const read = (minuteOfDay) => daylight({ minuteOfDay });
  assert.equal(initialSeason(false), "none");
  assert.equal(read(12 * 60).night, 0);
  assert.equal(read(23 * 60 + 36).night, 1);
  assert.equal(read(0).night, 1);
  assert.equal(read(390).night, 0.5);
  assert.equal(read(19 * 60).night, 0.5);
  for (let i = 1; i < 1440; i++) {
    assert.ok(Math.abs(read(i).night - read(i - 1).night) < 0.014);
    assert.ok(read(i).dusk >= 0 && read(i).dusk <= 1);
  }
  assert.equal(daylight(createCampusClock(() => NaN)()).night, 0);
  let ms = 0;
  const t = createTimeline(Date.now, () => ms);
  t.select("2026-12-31", "17:45", 60);
  assert.equal(daylight(t.read()).night, 0);
  ms += 150000;
  assert.equal(daylight(t.read()).night, 1);
});
test("night retains fill and switching back restores the exact daylight colours", () => {
  const scene = new T.Scene(),
    fill = new T.HemisphereLight(0xe1edd2, 0x858066, 1.7),
    sun = new T.DirectionalLight(0xffe9de, 2.3);
  scene.background = new T.Color(0x95c0d6);
  scene.fog = new T.Fog(0xcee0df, 100, 1400);
  scene.add(fill, sun);
  const values = () => [
    scene.background.getHex(),
    scene.fog.color.getHex(),
    sun.color.getHex(),
    sun.intensity,
    fill.color.getHex(),
    fill.groundColor.getHex(),
    fill.intensity,
  ];
  const before = values();
  let alpha;
  const frame = createLighting(scene, {
    style: {
      setProperty(k, v) {
        alpha = Number(v);
      },
    },
    classList: { toggle() {} },
  });
  frame(0, { minuteOfDay: 720 }, "none", false);
  assert.deepEqual(values(), before);
  assert.ok(
    frame(30, { minuteOfDay: 1416 }, "none", false) > 0 && alpha < 0.18,
  );
  frame(60, { minuteOfDay: 1416 }, "winter", true);
  assert.ok(
    fill.intensity > 0.72 && sun.intensity > 0.2 && alpha > 0 && alpha < 0.25,
  );
  frame(90, { minuteOfDay: 720 }, "none", true);
  assert.deepEqual(values(), before);
  assert.equal(alpha, 0);
});
test("shader edits target only eligible geometry and retain the existing material hooks", () => {
  for (const [kind, marker] of [
    ["building", "uoWall"],
    ["context-building-batch", "uoWall"],
    ["vegetation", "deciduous"],
  ]) {
    const mat = new T.MeshToonMaterial();
    let chained = 0;
    mat.onBeforeCompile = () => chained++;
    addSeasonalMaterial(mat, kind);
    const shader = { ...T.ShaderLib.toon, uniforms: {} };
    mat.onBeforeCompile(shader);
    assert.equal(chained, 1);
    assert.ok(shader.fragmentShader.includes(marker));
    assert.equal(mat.emissive.getHex(), 0);
  }
  for (const kind of ["sculpture", "corridor", "landscape-detail"]) {
    const mat = new T.MeshStandardMaterial(),
      before = mat.onBeforeCompile;
    addSeasonalMaterial(mat, kind);
    assert.equal(mat.onBeforeCompile, before);
  }
});
test("lamps respect site fallback, path spacing and the live clearance check", () => {
  const all = streetSites([{ id: "quad" }, { id: "carson" }], () => true);
  const bare = streetSites([], () => false);
  assert.equal(all.fixtures.length - bare.fixtures.length, 20);
  assert.equal(bare.boxes.length, 0);
  assert.ok(all.posts.length > 250 && sites.meadows.length > 300);
  assert.equal(all.boxes.length, all.posts.length);
  for (const [i, [x, y]] of all.posts.entries()) {
    assert.ok(Number.isFinite(x + y));
    assert.ok(
      [...all.posts.slice(0, i), ...all.fixtures].every(
        ([a, b]) => Math.hypot(x - a, y - b) >= 23.99,
      ),
    );
  }
});
