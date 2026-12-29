// SPDX-License-Identifier: Apache-2.0
import test from "node:test";
import assert from "node:assert/strict";
import { createQualityController, renderRatio } from "../src/render-quality.js";

function trace(mode = "auto", coarse = false) {
  const control = createQualityController(mode, coarse);
  const events = [];
  let now = 0;
  control.sample(now);
  function run(frames, interval) {
    for (let i = 0; i < frames; i++) {
      now += interval;
      const why = control.sample(now);
      if (why) events.push([now, control.level, why]);
    }
  }
  return { control, run, events };
}

test("the resolution ladder is monotone, bounded and keeps the desktop default", () => {
  for (const dpr of [0.8, 1, 1.25, 1.5, 2, 3, 4]) {
    const [low, mid, high] = ["smooth", "balanced", "fine"].map((l) =>
      renderRatio(l, dpr),
    );
    assert.ok(0 < low && low < mid && mid < high && high <= 2);
  }
  assert.equal(renderRatio("fine", 1), 1);
  assert.equal(renderRatio("fine", NaN), 1);
  assert.equal(createQualityController("invalid", false).mode, "auto");
});

test("sustained pressure and headroom step exactly once per cooldown", () => {
  const { control, run, events } = trace();
  run(74, 40);
  assert.equal(control.level, "fine");
  run(3, 40);
  assert.equal(control.level, "balanced");
  run(145, 40);
  assert.equal(events.length, 1);
  run(90, 40);
  assert.equal(control.level, "smooth");
  run(1900, 16);
  assert.deepEqual(
    events.map((e) => e.slice(1)),
    [
      ["balanced", "pressure"],
      ["smooth", "pressure"],
      ["balanced", "recovery"],
      ["fine", "recovery"],
    ],
  );
  for (let i = 1; i < events.length; i++)
    assert.ok(events[i][0] - events[i - 1][0] >= 6000);
});

test("isolated stalls, alternating loads and hidden time cannot accumulate a downgrade", () => {
  const { control, run, events } = trace();
  for (let i = 0; i < 10; i++) {
    run(1, 240);
    run(100, 16);
  }
  for (let i = 0; i < 6; i++) {
    run(30, 50);
    run(100, 15);
  }
  control.interrupt();
  run(1, 45000);
  run(29, 50);
  control.interrupt();
  run(1, 34000);
  run(29, 50);
  run(1, 5000);
  run(50, 50);
  assert.deepEqual(events, []);
});

test("coarse input targets 30 fps, manual levels stay locked until Auto is selected", () => {
  const { control, run, events } = trace("auto", true);
  assert.equal(control.targetFps, 30);
  run(210, 33);
  assert.equal(control.level, "fine");
  assert.equal(control.select("invented"), false);
  control.select("balanced");
  run(300, 60);
  control.interrupt();
  run(1000, 12);
  assert.equal(control.level, "balanced");
  assert.equal(events.length, 1);
  control.select("auto");
  run(68, 50);
  assert.equal(control.level, "smooth");
});
