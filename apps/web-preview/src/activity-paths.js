// SPDX-License-Identifier: Apache-2.0
// Fixed, offline classified paths. Never fall back across habitat classes.
export function compileActivityPath(record) {
  if (
    !record.id ||
    !["pedestrian", "driving", "vegetation", "tree"].includes(record.surface)
  )
    throw new Error("Unclassified activity path");
  const points = record.points_enu_m;
  if (
    !Array.isArray(points) ||
    points.length < 2 ||
    points.some((p) => p.length !== 3 || p.some((v) => !Number.isFinite(v)))
  )
    throw new Error("Invalid fixed path samples");
  const cumulative = [0];
  for (let i = 1; i < points.length; i++)
    cumulative.push(
      cumulative.at(-1) +
        Math.hypot(...points[i].map((v, k) => v - points[i - 1][k])),
    );
  if (cumulative.at(-1) < 1) throw new Error("Degenerate activity path");
  // Check slopes with the heightfield up front. Resolve detailed paving
  // only at endpoints an actor reaches, once per route including rider lanes.
  let height;
  if (record.surfaceHeight) {
    const cache = new Map();
    height = (i) => {
      if (!cache.has(i)) {
        const [x, n, base] = points[i];
        const y = record.surfaceHeight(x, -n);
        cache.set(i, Number.isFinite(y) ? y : base);
      }
      return cache.get(i);
    };
  }
  return { ...record, points, cumulative, length: cumulative.at(-1), height };
}
export function sampleActivityPath(path, progress) {
  const period = path.length * (path.loop ? 1 : 2);
  const travel = ((progress % period) + period) % period,
    reverse = travel > path.length,
    d = reverse ? path.length * 2 - travel : travel;
  let lo = 1,
    hi = path.cumulative.length - 1;
  while (lo < hi) {
    const m = (lo + hi) >> 1;
    if (path.cumulative[m] < d) lo = m + 1;
    else hi = m;
  }
  const a = path.points[lo - 1],
    b = path.points[lo],
    length = path.cumulative[lo] - path.cumulative[lo - 1],
    t = length ? (d - path.cumulative[lo - 1]) / length : 0,
    sign = reverse ? -1 : 1,
    y0 = path.height ? path.height(lo - 1) : a[2],
    y1 = path.height ? path.height(lo) : b[2];
  return {
    x: a[0] + (b[0] - a[0]) * t,
    z: -a[1] - (b[1] - a[1]) * t,
    y: y0 + (y1 - y0) * t,
    yaw: Math.atan2((b[0] - a[0]) * sign, -(b[1] - a[1]) * sign),
  };
}
