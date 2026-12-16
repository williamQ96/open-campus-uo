// SPDX-License-Identifier: Apache-2.0
import { BufferAttribute, Vector3 } from "three";

const spacing = 5;

export function terrainGridBounds(cells) {
  if (
    !Array.isArray(cells) ||
    !cells.length ||
    cells.length > 240 ||
    cells.some(
      (point) =>
        !Array.isArray(point) ||
        point.length !== 2 ||
        point.some(
          (value) =>
            !Number.isInteger(value) ||
            value < -1000 ||
            value >= 1000 ||
            value % spacing !== 0,
        ),
    ) ||
    new Set(cells.map(([e, n]) => cellKey(e, n))).size !== cells.length
  )
    throw new Error("Invalid exterior terrain cells.");
  const east = cells.map(([e]) => e);
  const north = cells.map(([, n]) => n);
  return [
    Math.min(...east),
    Math.min(...north),
    Math.max(...east) + spacing,
    Math.max(...north) + spacing,
  ];
}

function cellKey(e, n) {
  return (e / spacing) * 1000 + n / spacing;
}

export function stageTerrainGridCut(
  root,
  baseRoot,
  cells,
  cutLawnExtension,
  lawnFaceCount,
) {
  const bounds = terrainGridBounds(cells);
  const wanted = new Set(cells.map(([e, n]) => cellKey(e, n)));
  const [west, south, east, north] = bounds;
  const point = new Vector3();
  const meshes = [
    [baseRoot?.getObjectByName("terrain"), wanted],
    [root.getObjectByName("Eugene_terrain_and_land_cover_L2"), wanted],
  ];
  if (cutLawnExtension) {
    if (
      lawnFaceCount !== undefined &&
      cells.length !== ((east - west) / spacing) * ((north - south) / spacing)
    )
      throw new Error("An irregular lawn cut needs contiguous terrain cells.");
    meshes.push([
      root.getObjectByName("campus-lawn-extension"),
      wanted,
      lawnFaceCount,
    ]);
  }
  return meshes.map(([mesh, selected, irregularFaceCount]) => {
    const geometry = mesh?.geometry;
    const index = geometry?.getIndex();
    const position = geometry?.getAttribute("position");
    if (!mesh?.isMesh || !index || !position || geometry.groups.length)
      throw new Error("Exterior terrain cut source is unavailable.");

    mesh.updateWorldMatrix(true, false);
    const xs = new Int16Array(position.count);
    const ys = new Int16Array(position.count);
    const local = new Uint8Array(position.count);
    for (let j = 0; j < position.count; j++) {
      point.fromBufferAttribute(position, j).applyMatrix4(mesh.matrixWorld);
      const e = point.x;
      const n = -point.z;
      if (
        e >= west &&
        e <= east &&
        n >= south &&
        n <= north &&
        (irregularFaceCount !== undefined ||
          (e % spacing === 0 && n % spacing === 0))
      ) {
        xs[j] = e;
        ys[j] = n;
        local[j] = 1;
      }
    }

    const source = index.array;
    const remove = new Uint8Array(source.length / 3);
    const counts = new Map();
    let irregularRemoved = 0;
    for (let i = 0; i < source.length; i += 3) {
      const a = source[i];
      const b = source[i + 1];
      const c = source[i + 2];
      if (!local[a] || !local[b] || !local[c]) continue;
      if (irregularFaceCount !== undefined) {
        remove[i / 3] = 1;
        irregularRemoved++;
        continue;
      }
      const e = Math.min(xs[a], xs[b], xs[c]);
      const n = Math.min(ys[a], ys[b], ys[c]);
      const key = cellKey(e, n);
      if (
        selected.has(key) &&
        Math.max(xs[a], xs[b], xs[c]) - e === spacing &&
        Math.max(ys[a], ys[b], ys[c]) - n === spacing
      ) {
        remove[i / 3] = 1;
        counts.set(key, (counts.get(key) ?? 0) + 1);
      }
    }
    if (
      irregularFaceCount !== undefined
        ? irregularRemoved !== irregularFaceCount
        : counts.size !== selected.size ||
          Array.from(counts.values()).some((count) => count !== 2)
    )
      throw new Error("Exterior terrain cut does not match the source grid.");
    // The validated face count gives the exact output size. Copy contiguous
    // runs once instead of filtering every index into a temporary JS array.
    const removed = irregularFaceCount ?? selected.size * 2;
    const kept = new source.constructor(source.length - removed * 3);
    let start = 0,
      offset = 0;
    for (let face = 0; face < remove.length; face++) {
      if (!remove[face]) continue;
      kept.set(source.subarray(start, face * 3), offset);
      offset += face * 3 - start;
      start = face * 3 + 3;
    }
    kept.set(source.subarray(start), offset);
    return { geometry, index: new BufferAttribute(kept, 1) };
  });
}
