// SPDX-License-Identifier: Apache-2.0
// Calendar time is independent of animation delta, visibility and NPC density.
export const campusZone = "America/Los_Angeles";

export function createCampusClock(
  now = Date.now,
  Format = Intl.DateTimeFormat,
) {
  let format;
  try {
    format = new Format("en-US", {
      timeZone: campusZone,
      calendar: "gregory",
      numberingSystem: "latn",
      year: "numeric",
      month: "2-digit",
      day: "2-digit",
      hour: "2-digit",
      hourCycle: "h23",
      minute: "2-digit",
      second: "2-digit",
      weekday: "short",
    });
  } catch (error) {
    // A browser without this zone must never present device time as Eugene time.
    if (!(error instanceof RangeError)) throw error;
  }
  let last;
  return () => {
    const ms = now();
    if (!format || !Number.isFinite(ms) || Math.abs(ms) > 8.64e15)
      return { mode: "unavailable", zone: campusZone };
    const epochSecond = Math.floor(ms / 1000);
    if (last?.epochSecond === epochSecond) return last;
    const parts = Object.fromEntries(
      format.formatToParts(ms).map(({ type, value }) => [type, value]),
    );
    last = Object.freeze({
      mode: "realtime",
      zone: campusZone,
      epochSecond,
      date: [parts.year, parts.month, parts.day].join("-"),
      weekday: parts.weekday,
      time: [parts.hour, parts.minute, parts.second].join(":"),
      minuteOfDay: Number(parts.hour) * 60 + Number(parts.minute),
    });
    return last;
  };
}

// The timetable supplies a unique occurrence ID within a local day. During
// the autumn clock change the repeated hour must not create a second event.
export function occurrenceKey(clock, eventId) {
  if (!clock.date || !eventId) return null;
  return clock.date + "/" + eventId;
}

export const previewRates = [1, 5, 15, 60];

// Derive the offsets on either side of this date from Eugene's time zone.
// Round-trip each candidate to reject missing local times and invalid dates.
// In a repeated hour choose the first occurrence.
export function eugeneInstant(date, time) {
  if (!/^\d{4}-\d{2}-\d{2}$/.test(date) || !/^\d{2}:\d{2}$/.test(time))
    return null;
  const wall = Date.parse(date + "T" + time + ":00Z");
  if (!Number.isFinite(wall)) return null;
  let instant;
  const read = createCampusClock(() => instant);
  for (const delta of [-86400000, 86400000]) {
    instant = wall + delta;
    const here = read();
    if (!here.date) return null;
    const offset = Date.parse(here.date + "T" + here.time + "Z") - instant;
    instant = wall - offset;
    const local = read();
    if (local.date === date && local.time === time + ":00") return instant;
  }
  return null;
}

// This timeline controls only the campus calendar. It never scales physics,
// input, the animation loop, audio, or the automatic quality sampler.
export function createTimeline(
  real = Date.now,
  elapsed = () => performance.now(),
) {
  let anchor = null,
    started = null,
    rate = 1;
  function instant() {
    if (anchor === null) return real();
    return (
      anchor + (started === null ? 0 : Math.max(0, elapsed() - started) * rate)
    );
  }
  const calendar = createCampusClock(instant);
  function live() {
    anchor = started = null;
    rate = 1;
  }
  function start(ms, speed) {
    if (
      !Number.isFinite(ms) ||
      Math.abs(ms) > 8.64e15 ||
      !previewRates.includes(speed)
    ) {
      live();
      return false;
    }
    anchor = ms;
    started = elapsed();
    rate = speed;
    return true;
  }
  return {
    read() {
      const value = calendar();
      return anchor === null || !value.date
        ? value
        : { ...value, mode: "preview", rate };
    },
    select(date, time, speed) {
      return start(eugeneInstant(date, time), speed);
    },
    live,
    pause() {
      if (anchor !== null) anchor = instant();
      started = null;
    },
    resume() {
      if (anchor !== null && started === null) started = elapsed();
    },
    snapshot() {
      return anchor === null ? null : { version: 1, ms: instant(), rate };
    },
    restore(value) {
      if (value?.version !== 1) {
        live();
        return false;
      }
      return start(value.ms, value.rate);
    },
  };
}

export const campusTimeline = createTimeline();
export const campusTime = campusTimeline.read;
