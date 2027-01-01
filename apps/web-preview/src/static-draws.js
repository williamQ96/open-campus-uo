// SPDX-License-Identifier: Apache-2.0
import { BatchedMesh, Matrix4 } from "three";

const identity = new Matrix4();
const maxSourceVertices = 50000;
const maxBatchVertices = 170000;
const kinds = new Set([
  "building",
  "landscape-detail",
  "landscape-surface",
  "landscape-vegetation",
  "vegetation",
]);

// These layers are exported in campus coordinates. Never fold in moving props,
// transparent glass, custom surface shaders or a partially revealed building.
function bucket(mesh) {
  const { geometry: g, material: m } = mesh;
  if (
    !mesh.isMesh ||
    !kinds.has(mesh.userData.asset_kind) ||
    mesh.isSkinnedMesh ||
    mesh.isInstancedMesh ||
    mesh.isBatchedMesh ||
    mesh.morphTargetInfluences ||
    !mesh.matrixWorld.equals(identity) ||
    !m.isMeshToonMaterial ||
    m.transparent ||
    !m.visible ||
    m.map ||
    m.opacity !== 1 ||
    !m.vertexColors ||
    m.color.getHex() !== 0xffffff ||
    Object.keys(m.userData).length ||
    !g.index ||
    g.drawRange.start !== 0 ||
    g.drawRange.count < g.index.count ||
    // Keep formerly eligible site meshes in the same batching path when
    // the verified finish layer appends panels. The upload cap still applies.
    (g.attributes.position.count > maxSourceVertices &&
      !(
        g.userData.finishSourceVertices <= maxSourceVertices &&
        g.attributes.position.count <= 96000
      ))
  )
    return;
  const shader = m.customProgramCacheKey();
  if (
    !/\|spatial-context-haze-v4\|\d+\|(dynamic|baked)(:campus-mask:in)?$/.test(
      shader,
    )
  )
    return;
  const format = Object.entries(g.attributes)
    .map(([k, a]) =>
      [k, a.array.constructor.name, a.itemSize, a.normalized].join(":"),
    )
    .sort();
  return [
    shader,
    mesh.userData.context_haze_weight ?? 1,
    m.gradientMap?.uuid,
    mesh.castShadow,
    mesh.receiveShadow,
    mesh.renderOrder,
    m.side,
    m.polygonOffset,
    m.polygonOffsetFactor,
    m.polygonOffsetUnits,
    ...format,
  ].join("/");
}

export function createStaticDraws(root) {
  const groups = new Map(),
    queue = [],
    batches = [];
  // Visibility is a material property. Leave shared materials untouched,
  // including ones also used by a currently hidden layer.
  const used = new Set(),
    shared = new Set();
  root.traverse(({ material }) => {
    if (!material) return;
    for (const m of Array.isArray(material) ? material : [material]) {
      if (used.has(m)) shared.add(m);
      used.add(m);
    }
  });
  root.traverseVisible((mesh) => {
    if (shared.has(mesh.material)) return;
    const key = bucket(mesh);
    if (!key) return;
    let group = groups.get(key);
    const { attributes, index } = mesh.geometry;
    if (
      !group ||
      group.vertices + attributes.position.count > maxBatchVertices
    ) {
      group = { items: [], vertices: 0, indices: 0 };
      groups.set(key, group);
      queue.push(group);
    }
    group.items.push(mesh);
    group.vertices += attributes.position.count;
    group.indices += index.count;
  });
  let count = 0;
  function install({ items, vertices, indices }) {
    if (items.length < 2) return;
    const source = items[0],
      m = source.material;
    const material = m.clone();
    material.onBeforeCompile = m.onBeforeCompile;
    material.customProgramCacheKey = m.customProgramCacheKey;
    material.emissive.set(0);
    const batch = new BatchedMesh(items.length, vertices, indices, material);
    batch.name = "Campus static draws";
    batch.castShadow = source.castShadow;
    batch.receiveShadow = source.receiveShadow;
    batch.renderOrder = source.renderOrder;
    batch.sortObjects = false;
    const entries = items.map((mesh) => {
      const id = batch.addInstance(batch.addGeometry(mesh.geometry));
      batch.setVisibleAt(id, false);
      return { mesh, source: mesh.material, id };
    });
    batch.computeBoundingSphere();
    batch.matrixAutoUpdate = false;
    root.add(batch);
    // Release the old WebGL buffers. The CPU positions/indices remain available
    // for picking and Three reuploads them if an original is needed again.
    for (const mesh of items) mesh.geometry.dispose();
    batches.push({ batch, entries });
    count += entries.length;
  }
  return {
    update(toon, wireframe) {
      // One bounded upload per frame. Leave the source meshes available to the
      // collision, hover, navigation and camera raycasters.
      const enabled = toon && !wireframe;
      if (enabled && queue.length) install(queue.shift());
      for (const { batch, entries } of batches) {
        batch.visible = enabled;
        for (const { mesh, source, id } of entries) {
          const draw =
            enabled &&
            mesh.material === source &&
            mesh.visible &&
            !source.emissive.r &&
            !source.emissive.g &&
            !source.emissive.b;
          if (source.visible === draw) {
            source.visible = !draw;
            batch.setVisibleAt(id, draw);
          }
        }
      }
    },
    state: () => ({
      meshes: count,
      batches: batches.length,
      pending: queue.length,
    }),
  };
}
