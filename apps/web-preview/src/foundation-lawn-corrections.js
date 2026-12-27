// SPDX-License-Identifier: Apache-2.0
import { Color, Vector3 } from "three";
import spec from "../data/foundation-lawn-corrections.json" with { type: "json" };

const extension = new Color(0x9cb980);
const pilot = new Color(0x91b66f);

// Both foundation grids encode imagery-derived brightness in their vertex
// colors. It includes old canopy and roof shadows, even on empty parcels.
// Only water has this strong a blue surplus in either linear RGB palette.
function isWater(colors, i) {
  const r = colors.getX(i);
  return colors.getZ(i) - r > 0.08 && colors.getY(i) - r > 0.08;
}

export function styleFoundation(ground) {
  if (!ground.isMesh || ground.userData.surface_layer !== "foundation") return;
  const geometry = ground.geometry;
  const { position, color } = geometry.attributes;
  if (!color || color.count !== position.count) return;
  const [west, south, east, north] = spec.universityDistrictParking.boundsEnuM;
  for (let i = 0; i < position.count; i++) {
    if (isWater(color, i)) continue;
    const x = position.getX(i),
      n = -position.getZ(i);
    if (x >= west && x <= east && n >= south && n <= north) {
      color.setXYZ(i, 0.215, 0.225, 0.2);
      continue;
    }
    // Sample the adjacent lawn-tone.js pattern at half contrast on the 5 m
    // grid so the interpolated colors stay subtle across large, open blocks.
    const a = Math.sin(x * 0.095 + Math.cos(n * 0.067) * 1.1);
    const b = Math.cos(-n * 0.11 + Math.sin(x * 0.041));
    const tone = 1 + 0.035 * a * b;
    color.setXYZ(i, extension.r * tone, extension.g * tone, extension.b * tone);
  }
  ground.userData.context_haze_weight = 0.48;
  ground.userData.correctedLawnVertices = restoreFoundationLawns(geometry);
  color.needsUpdate = true;
}

export function uncoverUniversityDistrictParking(root, sourceSha256) {
  const correction = spec.universityDistrictParking;
  if (sourceSha256 !== correction.sourceSha256) return;

  const lawn = root.getObjectByName("campus-lawn-extension");
  const geometry = lawn?.geometry;
  const position = geometry?.getAttribute("position");
  const index = geometry?.getIndex();
  if (!lawn?.isMesh || !position || !index || geometry.groups.length)
    throw new Error("University District parking lawn source changed.");

  lawn.updateWorldMatrix(true, false);
  const [west, south, east, north] = correction.boundsEnuM;
  const inside = new Uint8Array(position.count);
  const point = new Vector3();
  for (let i = 0; i < position.count; i++) {
    point.fromBufferAttribute(position, i).applyMatrix4(lawn.matrixWorld);
    inside[i] =
      point.x >= west &&
      point.x <= east &&
      -point.z >= south &&
      -point.z <= north;
  }

  // Remove only complete triangles within the verified paved interior.
  const retained = [];
  for (let i = 0; i < index.count; i += 3) {
    const a = index.getX(i),
      b = index.getX(i + 1),
      c = index.getX(i + 2);
    if (!(inside[a] && inside[b] && inside[c])) retained.push(a, b, c);
  }
  if (index.count - retained.length !== correction.expectedTriangles * 3)
    throw new Error("University District parking lawn triangles changed.");
  geometry.setIndex(retained);
}

function lawnWeight(e, n, ring) {
  let inside = false,
    distance = Infinity;
  for (let i = 0; i < ring.length; i++) {
    const [x, y] = ring[i],
      [X, Y] = ring[(i + 1) % ring.length];
    const dx = X - x,
      dy = Y - y;
    if (y > n !== Y > n && e < x + (dx * (n - y)) / dy) inside = !inside;
    const t = Math.max(
      0,
      Math.min(1, ((e - x) * dx + (n - y) * dy) / (dx * dx + dy * dy)),
    );
    distance = Math.min(distance, Math.hypot(e - x - t * dx, n - y - t * dy));
  }
  // Keep marked pavement outside each lawn and soften transitions over one cell.
  return inside ? Math.min(1, (distance + 0.75) / 4) : 0;
}

const lawns = spec.lawns.map(({ ring }) => {
  const east = ring.map(([e]) => e),
    north = ring.map(([, n]) => n);
  return {
    ring,
    west: Math.min(...east),
    east: Math.max(...east),
    south: Math.min(...north),
    north: Math.max(...north),
  };
});

export function restoreFoundationLawns(geometry) {
  const position = geometry.getAttribute("position");
  const colors = geometry.getAttribute("color");
  if (!colors || colors.count !== position.count) return 0;
  let changed = 0;
  for (let i = 0; i < position.count; i++) {
    const e = position.getX(i),
      n = -position.getZ(i);
    let blend = 0;
    for (const lawn of lawns) {
      if (
        e >= lawn.west &&
        e <= lawn.east &&
        n >= lawn.south &&
        n <= lawn.north
      )
        blend = Math.max(blend, lawnWeight(e, n, lawn.ring));
    }
    if (!blend || isWater(colors, i)) continue;
    const r = colors.getX(i),
      g = colors.getY(i),
      b = colors.getZ(i);
    // These confirmed planting strips border the richer pilot lawn (#91b66f).
    colors.setXYZ(
      i,
      r + (pilot.r - r) * blend,
      g + (pilot.g - g) * blend,
      b + (pilot.b - b) * blend,
    );
    changed++;
  }
  if (changed) colors.needsUpdate = true;
  return changed;
}
