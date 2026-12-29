// SPDX-License-Identifier: Apache-2.0
import { compileActivityPath } from "./activity-paths.js";
import { pedestrianMask } from "./pedestrian-detour.js";
import { runInSlices } from "./startup-slices.js";

const horizontal = (a, b) => Math.hypot(b[0] - a[0], b[1] - a[1]);
const mix = (a, b, t) => a.map((x, i) => x + (b[i] - x) * t);
const length = (points) =>
  points.slice(1).reduce((d, b, i) => d + horizontal(points[i], b), 0);

// A site revision can cut through an older route. Split at the cut instead of
// interpolating through a hole in the active pavement or across a road.
export function continuousRuns(points, valid, minimum = 6) {
  const runs = [];
  let current = [];
  function close() {
    if (current.length > 1 && length(current) >= minimum) runs.push(current);
    current = [];
  }
  for (let i = 1; i < points.length; i++) {
    const a = points[i - 1],
      b = points[i],
      d = horizontal(a, b);
    if (d < 1e-5) continue;
    const steps = Math.ceil(d / 0.4);
    // Keep valid portions of long segments on either side of a gap.
    let last;
    for (let j = 0; j <= steps; j++) {
      const point = j === 0 ? a : j === steps ? b : mix(a, b, j / steps);
      if (!valid(point[0], -point[1])) {
        if (last && current.at(-1) !== last) current.push(last);
        close();
        last = null;
        continue;
      }
      if (!current.length) current.push(point);
      last = point;
    }
    if (last && current.at(-1) !== last) current.push(last);
  }
  close();
  return runs.sort((a, b) => length(b) - length(a));
}

export function walkPaths(paths, allowed) {
  return paths.flatMap((path) => {
    if (!allowed || path.surface !== "pedestrian")
      return [compileActivityPath(path)];
    return continuousRuns(path.points_enu_m, allowed).map((points, i) =>
      compileActivityPath({
        ...path,
        id: i ? path.id + "-part-" + i : path.id,
        points_enu_m: points,
      }),
    );
  });
}

// Form unbranched stretches of registered footpath, never driving edges,
// approximate entry connectors or an inferred straight line to a destination.
export function pathChains(graph) {
  const byNode = new Map(),
    edges = [];
  for (const [a, b, , kind] of graph.edges) {
    if (kind !== "path" || a === b) continue;
    const id = edges.push([a, b]) - 1;
    for (const i of [a, b]) {
      if (!byNode.has(i)) byNode.set(i, []);
      byNode.get(i).push(id);
    }
  }
  const seen = new Set(),
    chains = [];
  function follow(first, edge) {
    let cursor = first;
    const ids = [first];
    while (edge !== undefined && !seen.has(edge)) {
      seen.add(edge);
      const [a, b] = edges[edge];
      cursor = cursor === a ? b : a;
      ids.push(cursor);
      const options = byNode.get(cursor);
      if (options.length !== 2) break;
      edge = options[0] === edge ? options[1] : options[0];
    }
    const points = ids.map((i) => graph.nodes_enu_m[i]);
    if (length(points) >= 24)
      chains.push({ id: "walk-link-" + ids[0] + "-" + ids[1], points });
  }
  for (const [node, links] of byNode)
    if (links.length !== 2)
      for (const edge of links) if (!seen.has(edge)) follow(node, edge);
  for (let i = 0; i < edges.length; i++)
    if (!seen.has(i)) follow(edges[i][0], i);
  return chains.sort((a, b) => length(b.points) - length(a.points));
}

export async function addSiteWalks(
  activity,
  graph,
  polygons,
  clear,
  grade,
  yieldFrame,
  surfaceHeight,
) {
  if (!polygons.length || activity.version !== 2) return activity;
  const coverage = { type: "MultiPolygon", coordinates: polygons };
  const paved = pedestrianMask(coverage);
  const extra = [],
    places = [];
  const chains = pathChains(graph);
  await runInSlices(
    chains,
    ({ id, points }) => {
      if (extra.length >= 36) return;
      const runs = continuousRuns(points, paved, 24);
      for (const run of runs) {
        const mid = run[Math.floor(run.length / 2)];
        if (places.some((p) => horizontal(p, mid) < 32)) continue;
        const samples = [];
        let ok = true;
        for (let j = 1; j < run.length && ok; j++) {
          const a = run[j - 1],
            b = run[j],
            d = horizontal(a, b);
          const de = ((b[1] - a[1]) * 0.48) / d,
            dn = ((a[0] - b[0]) * 0.48) / d;
          for (let i = 0; i <= Math.ceil(d / 0.8); i++) {
            const [x, n] = mix(a, b, i / Math.ceil(d / 0.8));
            if (!paved(x + de, -n - dn) || !paved(x - de, -n + dn)) {
              ok = false;
              break;
            }
          }
          if (!ok || !clear(a, b)) {
            ok = false;
            break;
          }
          const steps = Math.ceil(d / 2);
          for (let k = j === 1 ? 0 : 1; k <= steps; k++) {
            const [x, n] = mix(a, b, k / steps);
            const h = grade(x, -n);
            const last = samples.at(-1);
            if (
              !Number.isFinite(h) ||
              (last &&
                Math.abs(last[2] - h) >
                  Math.max(0.15, horizontal(last, [x, n]) * 0.18))
            ) {
              ok = false;
              break;
            }
            samples.push([x, n, h]);
          }
        }
        if (!ok) continue;
        places.push(mid);
        extra.push({
          id,
          surface: "pedestrian",
          points_enu_m: samples,
          site: true,
          surfaceHeight,
        });
        break;
      }
    },
    yieldFrame,
    1,
  );
  return {
    ...activity,
    paths: [...activity.paths, ...extra],
    siteRegions: coverage,
  };
}

// A closed, right-hand circulation loop keeps oncoming riders apart. Each
// shoulder and both U-turns must fit the same paved surface before use.
export function ridingLoop(path, allowed, clear) {
  if (!allowed || path.length < 21) return null;
  const r = 0.9;
  let best = [],
    run = [];
  const save = () => {
    if (
      run.length > 1 &&
      length(run.map((x) => x.p)) > length(best.map((x) => x.p))
    )
      best = run;
    run = [];
  };
  const points = [path.points[0]];
  for (let i = 1; i < path.points.length; i++) {
    const a = path.points[i - 1],
      b = path.points[i],
      steps = Math.ceil(horizontal(a, b) / 2);
    for (let j = 1; j <= steps; j++) points.push(mix(a, b, j / steps));
  }
  for (let i = 0; i < points.length; i++) {
    const p = points[i],
      before = points[Math.max(0, i - 1)],
      after = points[Math.min(points.length - 1, i + 1)];
    const len = horizontal(before, after);
    if (len < 0.001) {
      save();
      continue;
    }
    const dx = (after[0] - before[0]) / len,
      dn = (after[1] - before[1]) / len;
    const lateral = (offset) => [p[0] + dn * offset, p[1] - dx * offset, p[2]];
    if (
      ![-1.33, 1.33].every((d) => {
        const a = lateral(d);
        return allowed(a[0], -a[1]);
      })
    ) {
      save();
      continue;
    }
    run.push({ p, dx, dn, right: lateral(r), left: lateral(-r) });
  }
  save();
  if (best.length < 5 || length(best.map((x) => x.p)) < 18) return null;
  const strip = best.slice(1, -1);
  function turn({ p, dx, dn }, sign) {
    return Array.from({ length: 9 }, (_, i) => {
      const angle = ((i + 1) * Math.PI) / 10,
        side = sign * r * Math.cos(angle),
        ahead = sign * r * Math.sin(angle);
      return [
        p[0] + dn * side + dx * ahead,
        p[1] - dx * side + dn * ahead,
        p[2],
      ];
    });
  }
  const loop = [
    ...strip.map((t) => t.right),
    ...turn(strip.at(-1), 1),
    ...strip.map((t) => t.left).reverse(),
    ...turn(strip[0], -1),
    strip[0].right,
  ];
  for (let i = 1; i < loop.length; i++) {
    const a = loop[i - 1],
      b = loop[i],
      d = horizontal(a, b);
    if (d < 0.001 || !clear(a, b)) return null;
    const steps = Math.ceil(d / 0.4);
    for (let j = 0; j <= steps; j++) {
      const [x, n] = mix(a, b, j / steps);
      for (const side of [-0.36, 0.36]) {
        if (
          !allowed(
            x + ((b[1] - a[1]) * side) / d,
            -n + ((b[0] - a[0]) * side) / d,
          )
        )
          return null;
      }
    }
  }
  return compileActivityPath({ ...path, loop: true, points_enu_m: loop });
}
