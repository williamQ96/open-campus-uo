// SPDX-License-Identifier: Apache-2.0
import { GLTFLoader } from "three/addons/loaders/GLTFLoader.js";
import plans from "../data/campus-groves.json" with { type: "json" };
import { readPinnedScene } from "./pinned-scene.js";
import { sampleSurface } from "./pilot-hardscape.js";

// A courtyard needs its registered neighbours. Never place floating furniture,
// paths or trees over a fallback footprint. Planting uses the scenery queue.
export async function installGroves(root, base, reviews, foundation) {
  const pins = new Set(reviews.map((r) => r.assetSha));
  const areas = [];
  for (const plan of plans) {
    if (
      plan.foundation !== foundation ||
      !plan.sources.every((pin) => pins.has(pin))
    )
      continue;
    try {
      const { ground, tiles, id } = plan;
      if (tiles.some((t) => t.bytes > 265000 || t.faces > 2200))
        throw Error("Oversized planting block");
      const bytes = await readPinnedScene(base + ground.url, ground.sha256);
      const { scene } = await new GLTFLoader().parseAsync(bytes, base);
      const paving = scene.getObjectByName(id + "-court-walks");
      const props = scene.getObjectByName(id + "-court-furniture");
      if (
        paving?.userData.asset_kind !== "landscape-surface" ||
        props?.userData.asset_kind !== "landscape-detail" ||
        paving.geometry.index.count + props.geometry.index.count !==
          ground.faces * 3
      )
        throw Error("Incomplete courtyard");
      const [x, , z, e, , s] = ground.bounds;
      const height = sampleSurface(paving, [[x, -s, e, -z]]);
      root.add(scene);
      areas.push({ ...plan, height });
    } catch (error) {
      console.warn("Keeping previous grounds at " + plan.id, error);
    }
  }
  return areas;
}

// Split intersections were noded offline. Join only paths reachable from
// an existing sidewalk and check each span against the live collision map.
export function appendGroves(graph, areas, clear) {
  if (!areas?.length) return graph;
  const nodes = graph.nodes_enu_m.slice(),
    edges = graph.edges.slice();
  const key = ([x, y]) => Math.round(1000 * x) + "/" + Math.round(1000 * y);
  const known = new Map(nodes.map((p, i) => [key(p), i]));
  for (const area of areas) {
    const adj = new Map();
    function link(a, b) {
      if (!adj.has(key(a))) adj.set(key(a), []);
      adj.get(key(a)).push(b);
    }
    for (const path of area.lines) {
      for (let i = 1; i < path.length; i++) {
        const a = path[i - 1],
          b = path[i];
        if (key(a) === key(b) || !clear(a, b)) continue;
        link(a, b);
        link(b, a);
      }
    }
    const queue = area.anchors.filter((p) => known.has(key(p)));
    const visited = new Set(),
      used = new Set();
    for (const p of queue) {
      const a = known.get(key(p));
      if (visited.has(a)) continue;
      visited.add(a);
      for (const q of adj.get(key(p)) || []) {
        const k = key(q);
        if (!known.has(k)) {
          known.set(k, nodes.length);
          nodes.push(q);
        }
        const b = known.get(k);
        const pair = a < b ? a + "/" + b : b + "/" + a;
        if (used.has(pair)) continue;
        used.add(pair);
        queue.push(q);
        edges.push([a, b, Math.hypot(q[0] - p[0], q[1] - p[1]), "path"]);
      }
    }
    area.connections = used.size;
  }
  return { ...graph, nodes_enu_m: nodes, edges };
}
