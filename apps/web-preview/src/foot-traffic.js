// SPDX-License-Identifier: Apache-2.0
import { DENSITY_COUNTS } from "./ambience.js";

// Hours are local calendar hours, never physics time or the device zone.
// A continuous ramp also works across midnight and at 60x preview speed.
const points = [
  [0, 0],
  [330, 0],
  [420, 0.045],
  [480, 0.12],
  [510, 0.62],
  [540, 1],
  [1080, 1],
  [1140, 0.62],
  [1200, 0.34],
  [1320, 0.095],
  [1380, 0.027],
  [1440, 0],
];
export function footTraffic(minute) {
  if (!Number.isFinite(minute)) return 1;

  const t = ((minute % 1440) + 1440) % 1440;
  for (let i = 1; i < points.length; i++) {
    const [b, end] = points[i];
    if (t > b) continue;
    const [a, start] = points[i - 1];
    return start + (end - start) * ((t - a) / (b - a));
  }
}

export function population(level, minute, mobile, scale = 1) {
  const base = DENSITY_COUNTS[level],
    factor = footTraffic(minute);
  const peak = (mobile ? [0, 16, 60, 96] : [0, 32, 120, 200])[level];
  const overflow = peak - base.walk - base.bicycle - base.scooter;
  return {
    ...base,
    walk: level ? Math.max(1, Math.round(base.walk * factor)) : 0,
    bicycle: Math.round(base.bicycle * factor),
    scooter: Math.round(base.scooter * factor),
    car: Math.round(base.car * factor),
    squirrel: Math.round(base.squirrel * factor),
    extra: Math.round(overflow * factor * scale),
  };
}

// The user's density stays unchanged. Only the extra walkers respond to
// sustained frame pressure, with slower recovery to avoid repeated churn.
export function trafficBudget(mobile) {
  let seconds = 0,
    frames = 0,
    slow = 0,
    load = 0,
    recovery = 0,
    tier = 0;
  return {
    get scale() {
      return [1, 0.65, 0.35][tier];
    },
    sample(dt) {
      if (!(dt > 0 && dt < 0.5)) return;
      frames++;
      seconds += dt;
      if (dt > (mobile ? 0.055 : 0.036)) slow++;
      if (seconds < 2) return;
      const late = slow / frames;
      load = late > 0.3 ? load + 1 : 0;
      recovery = late < 0.05 ? recovery + 1 : 0;
      if (load >= 2 || recovery >= 5) {
        tier = Math.max(0, Math.min(2, tier + (load >= 2 ? 1 : -1)));
        load = recovery = 0;
      }
      seconds = frames = slow = 0;
    },
  };
}
