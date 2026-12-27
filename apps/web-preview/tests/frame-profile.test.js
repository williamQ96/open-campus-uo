import test from "node:test";
import assert from "node:assert/strict";
import { createFrameProfile } from "../src/frame-profile.js";

const info = {
  render: { calls: 9, triangles: 120 },
  memory: { geometries: 3, textures: 4 },
};

test("frame history retains uncapped stalls and excludes pauses", () => {
  const stats = createFrameProfile();
  const record = (t) => stats.frame(t, "campus", "first", info, 5);
  assert.equal(stats.snapshot().fps, null);
  record(0);
  record(10);
  record(130);
  stats.interrupt();
  record(12130);
  record(12150);
  const s = stats.snapshot();
  assert.deepEqual(
    s.frames.map((x) => x.ms),
    [10, 120, 20],
  );
  assert.equal(s.over100Ms, 1);
  assert.equal(s.fps, 20);
  assert.equal(s.p95Ms, 120);
  assert.equal(s.longestMs, 120);
  assert.equal(s.frames[0].calls, 9);
  assert.equal(s.frames[2].activity, 5);
});

test("frame and install histories are bounded and snapshots cannot mutate later reports", () => {
  const stats = createFrameProfile(20);
  let now = 1;
  for (let i = 0; i <= 21; i++) {
    now += i;
    stats.frame(now, "overview", "aerial", info, 0);
  }
  for (let i = 0; i < 520; i++) stats.event("building", i, i + 0.5, String(i));
  const s = stats.snapshot();
  assert.equal(s.count, 20);
  assert.equal(s.p95Ms, 20);
  assert.equal(s.longestMs, 21);
  assert.equal(s.frames[0].ms, 2);
  assert.equal(s.events.length, 512);
  assert.deepEqual(s.events[0], {
    kind: "building",
    at: 8,
    ms: 0.5,
    detail: "8",
  });
  s.events[0].detail = "changed";
  s.frames[0].calls = 0;
  assert.equal(stats.snapshot().events[0].detail, "8");
  assert.equal(stats.snapshot().frames[0].calls, 9);
});
