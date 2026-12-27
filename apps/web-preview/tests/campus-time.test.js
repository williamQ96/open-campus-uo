import { test } from "node:test";
import assert from "node:assert/strict";
import { createCampusClock, occurrenceKey } from "../src/campus-time.js";

const at = (iso) => createCampusClock(() => Date.parse(iso))();

test("Eugene weekday and midnight are independent of the visitor's time zone", () => {
  const late = at("2026-12-27T07:59:59Z");
  const next = at("2026-12-27T08:00:00Z");
  assert.deepEqual(
    [late.date, late.weekday, late.time, late.minuteOfDay],
    ["2026-12-26", "Sat", "23:59:59", 1439],
  );
  assert.deepEqual(
    [next.date, next.weekday, next.time, next.minuteOfDay],
    ["2026-12-27", "Sun", "00:00:00", 0],
  );
  assert.deepEqual(next, at("2026-12-27T17:00:00+09:00"));
  assert.notEqual(occurrenceKey(late, "lesson"), occurrenceKey(next, "lesson"));
});

test("spring forward skips the missing local hour without replaying frames", () => {
  let instant = Date.parse("2026-03-08T09:59:59Z");
  const read = createCampusClock(() => instant);
  assert.equal(read().time, "01:59:59");
  instant += 1000;
  assert.equal(read().time, "03:00:00");
  instant += 30 * 60000;
  assert.equal(read().time, "03:30:00");
});

test("both autumn instants refer to the same scheduled occurrence", () => {
  const a = at("2026-11-01T08:30:00Z"),
    b = at("2026-11-01T09:30:00Z");
  assert.equal(a.time, "01:30:00");
  assert.equal(a.time, b.time);
  assert.equal(b.epochSecond - a.epochSecond, 3600);
  assert.equal(new Set([a, b].map((x) => occurrenceKey(x, "morning"))).size, 1);
  assert.notEqual(occurrenceKey(a, "morning"), occurrenceKey(b, "lunch"));
});

test("missing zone or invalid clock does not run a timetable on local device time", () => {
  const missing = createCampusClock(
    Date.now,
    class {
      constructor() {
        throw new RangeError("timezone");
      }
    },
  )();
  assert.equal(missing.mode, "unavailable");
  assert.equal(occurrenceKey(missing, "morning"), null);
  assert.equal(createCampusClock(() => NaN)().mode, "unavailable");
});
