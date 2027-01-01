// SPDX-License-Identifier: Apache-2.0
// Explicit art-directed twilight hours, independent of the chosen season.
// The timeline already resolves daylight saving changes in Eugene.
export function daylight(clock) {
  const minute = clock.minuteOfDay;
  if (!Number.isFinite(minute)) return { night: 0, dusk: 0 };
  function ramp(start, end) {
    const t = Math.min(1, Math.max(0, (minute - start) / (end - start)));
    return t * t * (3 - 2 * t);
  }
  const night = 1 - ramp(330, 450) + ramp(1080, 1200);
  return { night, dusk: 4 * night * (1 - night) };
}

export const seasons = ["none", "spring", "summer", "fall", "winter"];
export function initialSeason(returning) {
  if (returning)
    try {
      const value = sessionStorage.getItem("opencampus:season");
      if (seasons.includes(value)) return value;
    } catch {
      /* Storage is optional. */
    }
  return "none";
}
