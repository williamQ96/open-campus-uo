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

export const campusTime = createCampusClock();
