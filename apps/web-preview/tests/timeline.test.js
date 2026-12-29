// SPDX-License-Identifier: Apache-2.0
import test from "node:test";
import assert from "node:assert/strict";
import {
  createTimeline,
  eugeneInstant,
  occurrenceKey,
} from "../src/campus-time.js";

test("Eugene selection rejects nonexistent times and picks the first autumn occurrence", () => {
  assert.equal(eugeneInstant("2026-03-08", "02:15"), null);
  assert.equal(eugeneInstant("2026-02-30", "12:00"), null);
  assert.equal(eugeneInstant("2026-06-14", "24:00"), null);
  assert.equal(
    eugeneInstant("2026-07-09", "12:00"),
    Date.parse("2026-07-09T19:00Z"),
  );
  assert.equal(
    eugeneInstant("2026-11-01", "01:30"),
    Date.parse("2026-11-01T08:30Z"),
  );
});
test("preview time advances from the selected local minute independently of wall clock and frame rate", () => {
  let wall = Date.parse("2026-12-29T02:00Z"),
    mono = 400;
  const clock = createTimeline(
    () => wall,
    () => mono,
  );
  assert.equal(clock.read().mode, "realtime");
  assert.equal(clock.select("2026-12-28", "23:59", 15), true);
  wall += 600000;
  mono += 8000;
  assert.deepEqual(
    [clock.read().date, clock.read().time, clock.read().rate],
    ["2026-12-29", "00:01:00", 15],
  );
  clock.live();
  assert.equal(clock.read().time, "18:10:00");
  assert.equal(clock.snapshot(), null);
});
test("background time is skipped and cross-world restoration retains only the preview epoch and speed", () => {
  let mono = 0;
  const clock = createTimeline(Date.now, () => mono);
  clock.select("2026-03-08", "01:59", 60);
  mono += 1000;
  assert.equal(clock.read().time, "03:00:00");
  clock.pause();
  mono += 100000;
  clock.pause();
  assert.equal(clock.read().time, "03:00:00");
  clock.resume();
  clock.resume();
  mono += 1000;
  const next = createTimeline(Date.now, () => mono);
  assert.ok(next.restore(clock.snapshot()));
  mono += 2000;
  assert.equal(next.read().time, "03:03:00");
  assert.equal(next.read().rate, 60);
  next.select("2026-11-01", "01:15", 60);
  const first = next.read();
  mono += 60000;
  assert.equal(next.read().time, first.time);
  assert.equal(
    occurrenceKey(next.read(), "class"),
    occurrenceKey(first, "class"),
  );
});
test("invalid speeds, dates and corrupt session records recover to current live time", () => {
  const clock = createTimeline(() => Date.parse("2026-05-01T17:30Z"));
  for (const bad of [
    null,
    { version: 1, ms: Infinity, rate: 1 },
    { version: 2, ms: 0, rate: 1 },
    { version: 1, ms: 0, rate: -1 },
  ]) {
    clock.select("2026-05-01", "11:15", 5);
    assert.equal(clock.restore(bad), false);
    assert.equal(clock.read().time, "10:30:00");
  }
  assert.equal(clock.select("2026-03-08", "02:30", 5), false);
  assert.equal(clock.select("2026-05-01", "11:15", 999), false);
  assert.equal(clock.read().mode, "realtime");
});
