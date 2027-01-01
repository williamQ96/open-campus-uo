// SPDX-License-Identifier: Apache-2.0
import { overlaps } from "./collision.js";

// Keep one reference per live body. A query includes the longest capsule
// (including a vehicle's nose) on either side of cell boundaries.
export function actorGrid() {
  const cells = new Map(),
    side = 8;
  const cell = (x) => Math.floor(x / side);
  const key = (i, j) => i * 65536 + j;
  const reach = (b) => b.radius + (b.halfLength || 0);
  let largest = 0;
  function remove(actor) {
    const list = cells.get(actor.cell);
    if (!list) return;
    list.delete(actor);
    if (!list.size) cells.delete(actor.cell);
    actor.cell = undefined;
  }
  function place(actor) {
    const b = actor.body,
      k = key(cell(b.x), cell(b.z));
    if (k === actor.cell) return;
    if (actor.cell !== undefined) remove(actor);
    if (!cells.has(k)) cells.set(k, new Set());
    cells.get(k).add(actor);
    actor.cell = k;
    largest = Math.max(largest, reach(b));
  }
  function blocker(b, except = null, margin = 0) {
    const r = reach(b) + largest + margin;
    for (let i = cell(b.x - r); i <= cell(b.x + r); i++)
      for (let j = cell(b.z - r); j <= cell(b.z + r); j++) {
        const bucket = cells.get(key(i, j));
        if (!bucket) continue;
        for (const actor of bucket)
          if (actor !== except && overlaps(b, actor.body, margin)) return actor;
      }
    return null;
  }
  return { place, remove, blocker };
}
