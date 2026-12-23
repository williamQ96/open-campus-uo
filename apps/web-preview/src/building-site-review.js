// SPDX-License-Identifier: Apache-2.0
import { applyFinishes } from "./finish-atlas.js";
import { replaceQuadRoutes } from "./paving-corridors-l2.js";
import { BufferAttribute } from "three";
import { GLTFLoader } from "three/addons/loaders/GLTFLoader.js";
import { mergeGeometries } from "three/addons/utils/BufferGeometryUtils.js";
import {
  recordContextOmissions,
  retainedContextRange,
} from "./context-roof-refinements.js";
import { isFootprintRing, readPinnedScene } from "./pinned-scene.js";
import { sampleSurface } from "./pilot-hardscape.js";
import { stagePriceCourtyardCut } from "./price-courtyard-terrain.js";
import { stageTerrainGridCut, terrainGridBounds } from "./site-terrain-grid.js";
import {
  removePilotTrees,
  removeVegetationRanges,
} from "./pilot-vegetation-clips.js";

function stagePilotLawnCut(root, cut, remainder) {
  const lawn = root.getObjectByName("landscape-lawn");
  const source = lawn?.geometry;
  const original = source?.index?.array;
  if (
    !lawn?.isMesh ||
    source.getAttribute("position")?.count !== cut.source_vertices ||
    original?.length !== cut.source_triangles * 3 ||
    !Array.isArray(cut.faces) ||
    !cut.faces.length
  )
    throw new Error("The source lawn for the site review changed.");
  const faces = new Set();
  for (const [face, vertices] of cut.faces) {
    if (
      !Number.isSafeInteger(face) ||
      face < 0 ||
      face >= cut.source_triangles ||
      vertices?.length !== 3 ||
      vertices.some((id, i) => id !== original[face * 3 + i])
    )
      throw new Error("A site review lawn face changed.");
    faces.add(vertices.join(","));
  }
  if (faces.size !== cut.faces.length)
    throw new Error("Duplicate site review lawn faces.");

  return () => {
    // The Memorial Quad merge retains the original vertex IDs and face order
    // within each triangle, but shifts the indices of some face slots.
    const geometry = lawn.geometry;
    const indices = geometry.index.array;
    const removed = new Set();
    for (let slot = 0; slot < indices.length; slot += 3) {
      const key = `${indices[slot]},${indices[slot + 1]},${indices[slot + 2]}`;
      if (faces.has(key)) removed.add(slot / 3);
    }
    if (removed.size !== faces.size)
      throw new Error("The final source lawn for the site review changed.");
    const retained = geometry.clone();
    retained.setIndex(
      new BufferAttribute(
        indices.filter((_, i) => !removed.has(Math.floor(i / 3))),
        1,
      ),
    );
    const merged = mergeGeometries([retained, remainder.geometry]);
    retained.dispose();
    if (!merged) throw new Error("Could not merge the clipped lawn.");
    lawn.geometry = merged;
    geometry.dispose();
    remainder.geometry.dispose();
  };
}

function stageExpansionLawnCut(mesh, faces) {
  const geometry = mesh?.geometry;
  const position = geometry?.getAttribute("position");
  const index = geometry?.getIndex()?.array;
  if (
    !mesh?.isMesh ||
    !position ||
    !index ||
    geometry.groups.length ||
    !Array.isArray(faces) ||
    !faces.length ||
    faces.length > 1e3 ||
    faces.some(
      (face) =>
        !Array.isArray(face) ||
        face.length !== 3 ||
        face.some(
          (value) =>
            !Number.isInteger(value) || value < 0 || value >= position.count,
        ),
    )
  )
    throw new Error("Invalid exterior expansion lawn cut.");
  const removed = new Set(faces.map((face) => face.join(",")));
  const matched = new Set();
  for (let slot = 0; slot < index.length; slot += 3) {
    const key = `${index[slot]},${index[slot + 1]},${index[slot + 2]}`;
    if (removed.has(key)) matched.add(slot / 3);
  }
  if (removed.size !== faces.length || matched.size !== faces.length)
    throw new Error(
      "Exterior expansion lawn cut does not match the source faces.",
    );
  return {
    geometry,
    index: new BufferAttribute(
      index.filter((_, i) => !matched.has(Math.floor(i / 3))),
      1,
    ),
  };
}

function validBuilding(building) {
  const supports = building?.support_collision_enu_m ?? [];
  const holes = building?.footprint_holes_enu_m ?? [];
  const ground = building?.ground_footprints_enu_m;
  return (
    isFootprintRing(building?.footprint_enu_m) &&
    Array.isArray(holes) &&
    holes.every(isFootprintRing) &&
    Array.isArray(supports) &&
    supports.every(isFootprintRing) &&
    (ground === undefined ||
      (Array.isArray(ground) &&
        ground.length > 0 &&
        ground.every(isFootprintRing))) &&
    [building.roof_z_m, building.base_z_m].every(Number.isFinite) &&
    building.roof_z_m > building.base_z_m &&
    Array.isArray(building.entrances) &&
    building.entrances.every(
      ({ gate, position_enu_m: point, outward_degrees }) =>
        /^[a-z][a-z-]+$/.test(gate) &&
        Array.isArray(point) &&
        point.length === 2 &&
        point.every(Number.isFinite) &&
        Number.isFinite(outward_degrees),
    )
  );
}

function stageContextTreeRemoval(root, trees) {
  if (!trees.length) return null;
  const mesh = root.getObjectByName("campus-trees");
  const geometry = mesh?.geometry;
  const position = geometry?.getAttribute("position");
  const index = geometry?.index;
  if (
    !mesh?.userData.contextTrunkVariation ||
    position?.count !== 55200 ||
    !index
  )
    throw new Error("Exterior review context tree changed.");

  const removed = new Set();
  for (const {
    index: tree,
    position_enu_m: [e, n],
  } of trees) {
    const start = 45600 + tree * 32;
    if (
      Math.hypot(
        (position.getX(start) + position.getX(start + 16)) / 2 - e,
        (position.getZ(start) + position.getZ(start + 16)) / 2 + n,
      ) > 0.005
    )
      throw new Error("Exterior review context tree changed.");
    removed.add(tree);
  }
  const updated = index.array.filter((vertex) => {
    const tree =
      vertex < 45600
        ? Math.floor(vertex / 152)
        : Math.floor((vertex - 45600) / 32);
    return !removed.has(tree);
  });
  if (index.count - updated.length !== trees.length * 240)
    throw new Error("Exterior review context tree triangles changed.");
  return { geometry, index: new BufferAttribute(updated, 1) };
}

function checkedBatchRange(mesh, item, position, index, sourceCount) {
  const range = retainedContextRange(
    mesh.geometry,
    item.triangles,
    item.source_triangle_count,
  );
  if (!range) throw new Error("Exterior review context source range changed.");
  const [start, end] = range;
  if (
    !mesh.userData.asset_ids.includes(item.id) ||
    end * 3 > sourceCount ||
    !Array.isArray(item.source_vertices) ||
    item.source_vertices.length !== 3 ||
    item.source_vertices.some(([offset, point]) => {
      if (
        !Number.isInteger(offset) ||
        offset < 0 ||
        offset >= (end - start) * 3 ||
        !Array.isArray(point) ||
        point.length !== 3 ||
        !point.every(Number.isFinite)
      )
        return true;
      const slot = start * 3 + offset;
      const vertex = index?.getX(slot) ?? slot;
      return (
        Math.hypot(
          position.getX(vertex) - point[0],
          position.getY(vertex) - point[1],
          position.getZ(vertex) - point[2],
        ) > 0.00002
      );
    })
  )
    throw new Error("Exterior review context source batch changed.");
  return [start * 3, end * 3];
}

function stageBatchRemoval(root, items) {
  const mesh = root.getObjectByName(items[0].target);
  const geometry = mesh?.geometry;
  const position = geometry?.getAttribute("position");
  const index = geometry?.index;
  const triangles = items[0].source_triangle_count;
  if (
    mesh?.userData.asset_kind !== "context-building-batch" ||
    !Array.isArray(mesh.userData.asset_ids) ||
    !position ||
    geometry.groups.length ||
    items.some((item) => item.source_triangle_count !== triangles)
  )
    throw new Error("Exterior review context source batch changed.");
  const sourceCount = index?.count ?? position.count;
  const ranges = items
    .map((item) => checkedBatchRange(mesh, item, position, index, sourceCount))
    .sort(([a], [b]) => a - b);
  const removed = new Set(items.map(({ id }) => id));
  const ids = mesh.userData.asset_ids.filter((id) => !removed.has(id));
  const remainingCount =
    sourceCount -
    ranges.reduce((count, [start, end]) => count + end - start, 0);
  if (
    ranges.some(([start], i) => i !== 0 && start < ranges[i - 1][1]) ||
    (remainingCount === 0) !== (ids.length === 0)
  )
    throw new Error(
      "Exterior review context source ranges overlap or omit a member.",
    );
  const existing =
    index?.array ?? Uint32Array.from({ length: sourceCount }, (_, i) => i);
  const remaining = new existing.constructor(remainingCount);
  let cursor = 0;
  let write = 0;
  for (const [start, end] of ranges) {
    remaining.set(existing.subarray(cursor, start), write);
    write += start - cursor;
    cursor = end;
  }
  remaining.set(existing.subarray(cursor), write);
  return {
    mesh,
    ids,
    triangles,
    omitted: items.map(({ triangles }) => triangles),
    index: new BufferAttribute(remaining, 1),
  };
}

// readPinnedScene reuses verified descriptor buffers across site reviews.
// Graph patches copy the arrays they change, so the decoded base stays immutable.
const navigationGraphs = new WeakMap();

function patchedNavigation(graph, { removed_edges, paths }) {
  const nodes = graph.nodes_enu_m.slice();
  const omit = new Set(removed_edges);
  if (
    omit.size !== removed_edges.length ||
    removed_edges.some(
      (i) => !Number.isInteger(i) || graph.edges[i]?.[3] !== "road",
    )
  )
    throw new Error("Exterior review road edges changed.");
  const edges = omit.size
    ? graph.edges.filter((_, i) => !omit.has(i))
    : graph.edges.slice();
  for (const { anchor, points, end } of paths) {
    if (
      !Number.isInteger(anchor) ||
      !nodes[anchor] ||
      (end !== undefined && (!Number.isInteger(end) || !nodes[end]))
    )
      throw new Error("Exterior review path anchor changed.");
    let previous = anchor;
    function connect(next) {
      const point = nodes[next];
      const length = Math.hypot(
        point[0] - nodes[previous][0],
        point[1] - nodes[previous][1],
      );
      if (!Number.isFinite(length) || length < 0.05 || length > 20)
        throw new Error("Invalid exterior review path segment.");
      edges.push([previous, next, length, "path"]);
      previous = next;
    }
    for (const point of points) {
      nodes.push(point);
      connect(nodes.length - 1);
    }
    if (end !== undefined) connect(end);
  }
  // Most site paths only append edges. Reindex only when a patch actually
  // leaves an orphan. Keep both the original order and the input graph intact.
  const used = new Uint8Array(nodes.length);
  for (const edge of edges) used[edge[0]] = used[edge[1]] = 1;
  if (!used.includes(0)) return { ...graph, nodes_enu_m: nodes, edges };
  const remap = new Map();
  const retained = nodes.filter((_, i) => {
    if (!used[i]) return false;
    remap.set(i, remap.size);
    return true;
  });
  return {
    ...graph,
    nodes_enu_m: retained,
    edges: edges.map(([a, b, length, kind]) => [
      remap.get(a),
      remap.get(b),
      length,
      kind,
    ]),
  };
}

function pathEdgeKey(a, b) {
  return [a.join(","), b.join(",")].sort().join(":");
}

function retirePathEdges(graph, coordinates) {
  if (!coordinates?.length) return graph;
  const retired = new Set(coordinates.map(([a, b]) => pathEdgeKey(a, b)));
  const edges = graph.edges.filter(
    ([a, b, , kind]) =>
      kind !== "path" ||
      !retired.delete(pathEdgeKey(graph.nodes_enu_m[a], graph.nodes_enu_m[b])),
  );
  if (retired.size)
    throw new Error("Exterior review replaced route edges changed.");
  return { ...graph, edges };
}

function validWalkableGround(ground, maxBounds = 8, maxPaths = 8) {
  const validPoint = (point) =>
    Array.isArray(point) &&
    point.length === 2 &&
    point.every((value) => Number.isFinite(value) && Math.abs(value) < 1000);
  const bounds = ground?.bounds_enu_m;
  const paths = ground?.paths ?? [ground];
  const validRetiredEdges = (retired = []) =>
    Array.isArray(retired) &&
    retired.length <= 192 &&
    retired.every(
      (edge) =>
        Array.isArray(edge) &&
        edge.length === 2 &&
        edge.every(validPoint) &&
        edge[0].some((coordinate, i) => coordinate !== edge[1][i]),
    ) &&
    new Set(retired.map(([a, b]) => pathEdgeKey(a, b))).size === retired.length;
  return (
    validRetiredEdges(ground?.retired_path_edges_enu_m) &&
    Array.isArray(bounds) &&
    bounds.length > 0 &&
    bounds.length <= maxBounds &&
    bounds.every(
      (box) =>
        Array.isArray(box) &&
        box.length === 4 &&
        box.every(
          (value) => Number.isFinite(value) && Math.abs(value) < 1000,
        ) &&
        box[0] < box[2] &&
        box[1] < box[3] &&
        box[2] - box[0] < 90 &&
        box[3] - box[1] < 90,
    ) &&
    Array.isArray(paths) &&
    paths.length > 0 &&
    paths.length <= maxPaths &&
    paths.every(
      (path) =>
        (path?.independent === undefined ||
          (path.independent === true && path.end_enu_m === undefined)) &&
        validPoint(path?.anchor_enu_m) &&
        Array.isArray(path.points_enu_m) &&
        path.points_enu_m.length > 0 &&
        path.points_enu_m.length <= 96 &&
        path.points_enu_m.every(validPoint) &&
        (path.end_enu_m === undefined || validPoint(path.end_enu_m)),
    )
  );
}

function appendWalkablePath(graph, ground) {
  return (ground.paths ?? [ground]).reduce(
    (current, path) => {
      const locate = ([east, north]) => {
        const nodes = current.nodes_enu_m;
        for (let i = 0; i < nodes.length; i++) {
          const dx = nodes[i][0] - east;
          if (
            Math.abs(dx) < 0.025 &&
            Math.hypot(dx, nodes[i][1] - north) < 0.025
          )
            return i;
        }
        return -1;
      };
      const existingAnchor = locate(path.anchor_enu_m);
      if (path.independent && existingAnchor >= 0)
        throw new Error(
          "Independent exterior review path touches an existing node.",
        );
      const source = path.independent
        ? {
            ...current,
            nodes_enu_m: [...current.nodes_enu_m, path.anchor_enu_m],
          }
        : current;
      return patchedNavigation(source, {
        removed_edges: [],
        paths: [
          {
            anchor: path.independent
              ? source.nodes_enu_m.length - 1
              : existingAnchor,
            points: path.points_enu_m,
            end: path.end_enu_m && locate(path.end_enu_m),
          },
        ],
      });
    },
    retirePathEdges(graph, ground.retired_path_edges_enu_m),
  );
}

function stageCorridor(root, patch) {
  const mesh = root?.getObjectByName("corridors-road");
  const {
    triangle_count: triangleCount,
    anchors,
    removed_triangles: removed,
  } = patch;
  const index = mesh?.geometry?.index;
  const position = mesh?.geometry?.getAttribute("position");
  const retired = new Set(removed);
  if (
    mesh?.userData?.asset_kind !== "corridor" ||
    mesh.userData.corridor_kind !== "road" ||
    !position ||
    index?.count !== triangleCount * 3 ||
    retired.size !== removed.length ||
    removed.some((i) => !Number.isInteger(i) || i < 0 || i >= triangleCount) ||
    anchors.length !== 3 ||
    anchors.some(([slot, point]) => {
      if (!Number.isInteger(slot) || !retired.has(Math.floor(slot / 3)))
        return true;
      const v = index.getX(slot);
      return (
        Math.hypot(
          position.getX(v) - point[0],
          position.getY(v) - point[1],
          position.getZ(v) - point[2],
        ) > 0.00002
      );
    })
  )
    throw new Error("Exterior review source road mesh changed.");
  return {
    mesh,
    index: new BufferAttribute(
      index.array.filter((_, i) => !retired.has(Math.floor(i / 3))),
      1,
    ),
  };
}

export async function loadBuildingSiteReview(
  base,
  manifest,
  config,
  {
    descriptor,
    directory,
    ids,
    groundNode,
    walkableGroundNode,
    walkableGroundOnly = false,
    maxWalkableBounds,
    maxWalkablePaths,
    absorbedIds = [],
    replacedDetails = [],
    identityMoves = {},
    splitBuildings = {},
    newBuildingIds = [],
    routeToApproaches = false,
    supersedes = [],
    registeredNames = {},
    registeredAddresses = {},
    sourceBatchIds = [],
    prerequisiteIds = [],
    priceCourtyardCut,
    terrainGridCutEnabled = false,
    pilotLawnRemainderNode,
    expansionLawnRemainderNode,
    corridorId,
    navigationUrl,
    navigationPredecessors = [],
  },
) {
  if (
    !config.verify_source_sha256 ||
    !/^[a-z]+(?:-[a-z]+)*-review$/.test(directory) ||
    descriptor.url !== `${directory}/site.json`
  )
    throw new Error("Invalid building site descriptor.");

  const site = JSON.parse(
    new TextDecoder().decode(
      await readPinnedScene(base + descriptor.url, descriptor.sha256),
    ),
  );
  const buildings = site.buildings ?? [site.building];
  if (!Array.isArray(buildings) || buildings.length !== ids.length)
    throw new Error("Unexpected buildings in exterior review.");
  const replacements = new Map(buildings.map((item) => [item?.id, item]));
  const originals = new Map(
    manifest.buildings.map((record) => [record.id, record]),
  );
  const moves = Object.entries(identityMoves);
  const movedIds = new Set(moves.map(([, id]) => id));
  const declaredMoves = Object.entries(site.identity_moves ?? {});
  const splits = Object.entries(splitBuildings);
  const declaredSplits = Object.entries(site.split_buildings ?? {});
  const splitIds = splits.map(([id]) => id);
  const declaredNewIds = site.new_building_ids ?? [];
  const addedIds = [...movedIds, ...splitIds, ...newBuildingIds];
  const trees =
    site.context_trees ?? (site.context_tree ? [site.context_tree] : []);
  const batches = site.batch_removals ?? [];
  const closedSiteBoxes = site.closed_site_boxes_enu_m ?? [];
  const pilotTreeClip = site.pilot_tree_clip;
  const pilotUnderstory = site.pilot_understory_clip;
  const walkableGround = site.walkable_ground;
  const terrainGridCut = site.terrain_grid_cut;
  const lawnCut = site.pilot_lawn_cut;
  const expansionLawnCut = site.expansion_lawn_cut;
  const corridor = site.corridor_patch;
  const prerequisiteSiteSha = site.prerequisite_site_sha256;
  const quadSha = site.source_quad_sha256;
  if (
    site.source_presentation_sha256 !== config.asset_sha256 ||
    site.source_base_model_sha256 !== manifest.model.sha256 ||
    site.url !== `${directory}/site.glb` ||
    (prerequisiteSiteSha !== undefined &&
      (typeof prerequisiteSiteSha !== "string" ||
        !/^[a-f0-9]{64}$/.test(prerequisiteSiteSha))) ||
    (quadSha !== undefined &&
      (!walkableGroundNode ||
        quadSha !== config.paving_corridors_l2?.sha256)) ||
    terrainGridCutEnabled !== Boolean(terrainGridCut) ||
    (terrainGridCut &&
      (!groundNode ||
        terrainGridCut.source_foundation_sha256 !==
          config.landcover_l2?.sha256 ||
        (terrainGridCut.cut_lawn_extension !== undefined &&
          terrainGridCut.cut_lawn_extension !== true) ||
        (terrainGridCut.lawn_face_count !== undefined &&
          (terrainGridCut.cut_lawn_extension !== true ||
            !Number.isInteger(terrainGridCut.lawn_face_count) ||
            terrainGridCut.lawn_face_count <= 0 ||
            terrainGridCut.lawn_face_count > 2000)))) ||
    Boolean(priceCourtyardCut) !== Boolean(site.terrain_cut_enu_m) ||
    (priceCourtyardCut &&
      (!Array.isArray(site.terrain_cut_enu_m) ||
        site.terrain_cut_enu_m.length !== priceCourtyardCut.length ||
        site.terrain_cut_enu_m.some(
          (value, i) => value !== priceCourtyardCut[i],
        ))) ||
    Boolean(expansionLawnRemainderNode) !== Boolean(expansionLawnCut) ||
    (expansionLawnCut &&
      expansionLawnCut.remainder_node !== expansionLawnRemainderNode) ||
    site.ground_node !== groundNode ||
    Boolean(walkableGroundNode) !== (walkableGround !== undefined) ||
    (walkableGroundNode &&
      (!navigationUrl ||
        !validWalkableGround(
          walkableGround,
          maxWalkableBounds,
          maxWalkablePaths,
        ))) ||
    !Array.isArray(batches) ||
    !Array.isArray(closedSiteBoxes) ||
    closedSiteBoxes.length > 128 ||
    closedSiteBoxes.some(
      (box) =>
        !Array.isArray(box) ||
        box.length !== 4 ||
        !box.every(
          (value) => Number.isFinite(value) && Math.abs(value) <= 2000,
        ) ||
        box[0] >= box[2] ||
        box[1] >= box[3] ||
        box[2] - box[0] > 100 ||
        box[3] - box[1] > 100,
    ) ||
    new Set(batches.map((item) => item?.id)).size !== batches.length ||
    batches.some(
      (item) =>
        !absorbedIds.includes(item?.id) && !sourceBatchIds.includes(item?.id),
    ) ||
    sourceBatchIds.some(
      (id) => !ids.includes(id) || !batches.some((item) => item.id === id),
    ) ||
    (corridor?.id ?? undefined) !== corridorId ||
    (corridor &&
      (!navigationUrl ||
        !manifest.corridors?.features.some(({ id }) => id === corridorId))) ||
    (site.absorbed_ids ?? []).join(",") !== absorbedIds.join(",") ||
    declaredMoves.length !== moves.length ||
    movedIds.size !== moves.length ||
    moves.some(
      ([previousId, id]) =>
        site.identity_moves?.[previousId] !== id ||
        ids.includes(previousId) ||
        absorbedIds.includes(previousId) ||
        !ids.includes(id) ||
        originals.has(id) ||
        !originals.get(previousId)?.name ||
        originals.get(previousId).name !== replacements.get(id)?.name ||
        originals.get(previousId).campus_id !== replacements.get(id)?.campus_id,
    ) ||
    !Array.isArray(declaredNewIds) ||
    declaredNewIds.length !== newBuildingIds.length ||
    newBuildingIds.some(
      (id, index) =>
        declaredNewIds[index] !== id ||
        originals.has(id) ||
        !ids.includes(id) ||
        !Object.hasOwn(registeredAddresses, id),
    ) ||
    new Set(addedIds).size !== addedIds.length ||
    declaredSplits.length !== splits.length ||
    splits.some(
      ([id, sourceId]) =>
        site.split_buildings?.[id] !== sourceId ||
        originals.has(id) ||
        movedIds.has(id) ||
        !ids.includes(id) ||
        !originals.has(sourceId) ||
        !sourceBatchIds.includes(sourceId) ||
        !Object.hasOwn(registeredAddresses, id) ||
        !Object.hasOwn(registeredAddresses, sourceId),
    ) ||
    absorbedIds.some((id) => ids.includes(id) || !originals.has(id)) ||
    Object.entries(registeredNames).some(([id, name]) => {
      const authored = replacements.get(id);
      return (
        !ids.includes(id) ||
        originals.get(id)?.name ||
        authored?.name !== name ||
        !/^B\d{4}[A-Z]?$/.test(authored.campus_id)
      );
    }) ||
    Object.entries(registeredAddresses).some(([id, [name, address]]) => {
      const authored = replacements.get(id);
      return (
        !ids.includes(id) ||
        originals.get(id)?.name ||
        Object.hasOwn(registeredNames, id) ||
        authored?.name !== name ||
        authored?.street_address !== address ||
        authored?.campus_id !== undefined
      );
    }) ||
    (site.context_tree && site.context_trees !== undefined) ||
    !Array.isArray(trees) ||
    trees.some(
      (tree) =>
        !tree ||
        !Number.isInteger(tree.index) ||
        tree.index < 0 ||
        tree.index >= 300 ||
        !Array.isArray(tree.position_enu_m) ||
        tree.position_enu_m.length !== 2 ||
        !tree.position_enu_m.every(Number.isFinite),
    ) ||
    new Set(trees.map(({ index }) => index)).size !== trees.length ||
    ids.some(
      (id) =>
        !validBuilding(replacements.get(id)) ||
        (!addedIds.includes(id) && !originals.has(id)),
    )
  )
    throw new Error("Exterior review does not match the base scene.");

  const terrainBounds =
    terrainGridCut && terrainGridBounds(terrainGridCut.cells_enu_m);
  const [bytes, , graph] = await Promise.all([
    readPinnedScene(base + site.url, site.sha256),
    readPinnedScene(
      base + manifest.heightfield_url,
      site.source_heightfield_sha256,
    ),
    (corridor || walkableGroundNode) &&
      readPinnedScene(
        base + navigationUrl,
        corridor?.source_navigation_sha256 ?? site.source_navigation_sha256,
      ).then(async (data) => {
        let original = navigationGraphs.get(data);
        if (!original) {
          original = JSON.parse(new TextDecoder().decode(data));
          navigationGraphs.set(data, original);
        }
        if (walkableGroundNode) {
          let baseGraph = original;
          for (const predecessorPin of navigationPredecessors) {
            const predecessorBytes = await readPinnedScene(
              base + predecessorPin.url,
              predecessorPin.sha256,
            );
            const predecessor = JSON.parse(
              new TextDecoder().decode(predecessorBytes),
            );
            if (
              predecessor.source_navigation_sha256 !==
                site.source_navigation_sha256 ||
              !validWalkableGround(
                predecessor.walkable_ground,
                predecessorPin.maxWalkableBounds,
                predecessorPin.maxWalkablePaths,
              )
            )
              throw new Error("Exterior review path predecessor changed.");
            baseGraph = appendWalkablePath(
              baseGraph,
              predecessor.walkable_ground,
            );
          }
          if (quadSha) {
            const bytes = await readPinnedScene(
              base + config.paving_corridors_l2.url,
              quadSha,
            );
            const paving = JSON.parse(new TextDecoder().decode(bytes));
            baseGraph = replaceQuadRoutes(baseGraph, paving.quad_routes);
          }
          appendWalkablePath(baseGraph, walkableGround);
        }
        return corridor && patchedNavigation(original, corridor);
      }),
  ]);
  const { scene } = await new GLTFLoader().parseAsync(bytes, base);
  await applyFinishes(scene, base, site.sha256);
  const ground = groundNode ? scene.getObjectByName(groundNode) : undefined;
  const surface = walkableGroundNode
    ? scene.getObjectByName(walkableGroundNode)
    : undefined;
  const roadRemainder = corridor && scene.getObjectByName("corridor-remainder");
  const lawnRemainder =
    pilotLawnRemainderNode && scene.getObjectByName(pilotLawnRemainderNode);
  const expansionLawnRemainder =
    expansionLawnRemainderNode &&
    scene.getObjectByName(expansionLawnRemainderNode);
  const matches = (object, id) =>
    object?.isMesh && object.userData.asset_id === id;
  if (
    ids.some((id) => !matches(scene.getObjectByName(id), id)) ||
    (groundNode && !ground?.isMesh) ||
    (walkableGroundOnly && (!surface || surface === ground)) ||
    (walkableGroundNode &&
      (!matches(surface, walkableGroundNode) ||
        surface.userData.asset_kind !== "landscape-surface")) ||
    Boolean(lawnCut) !== Boolean(pilotLawnRemainderNode) ||
    (lawnCut &&
      (!lawnRemainder?.isMesh ||
        lawnRemainder.userData.asset_id !== pilotLawnRemainderNode)) ||
    (expansionLawnCut &&
      !matches(expansionLawnRemainder, expansionLawnRemainderNode)) ||
    (corridor && !roadRemainder?.isMesh)
  )
    throw new Error("Missing exterior review building or ground.");
  if (walkableGroundOnly) surface.visible = false;
  lawnRemainder?.removeFromParent();
  scene.updateMatrixWorld(true);
  let applyPilotLawnCut;

  return {
    ids,
    previewBuildings: ids.map((id) => [id, scene.getObjectByName(id)]),
    absorbedIds,
    replacedDetails,
    identityMoves,
    addedIds,
    newBuildingIds,
    assetSha: site.sha256,
    requiresQuadRoutes: Boolean(quadSha),
    requiresBaseTerrain: Boolean(priceCourtyardCut || terrainGridCut),
    descriptorSha: descriptor.sha256,
    supersedes,
    routeApproachIds: routeToApproaches ? ids : newBuildingIds,
    ground,
    closedSiteBoxes,
    finalizePilotLawn: lawnCut && (() => applyPilotLawnCut()),
    terrainHeight: terrainBounds && sampleSurface(ground, [terrainBounds]),
    clipPilotTrees:
      pilotTreeClip &&
      ((root, sourceSha, refined) =>
        removePilotTrees(root, pilotTreeClip, sourceSha, refined)),
    clipPilotUnderstory:
      pilotUnderstory &&
      ((root) =>
        removeVegetationRanges(root, pilotUnderstory, /^understory_1$/)),
    walkableMesh: surface,
    walkableHeight:
      surface && sampleSurface(surface, walkableGround.bounds_enu_m),
    appendNavigation:
      surface && ((graph) => appendWalkablePath(graph, walkableGround)),
    navigation: graph,
    retiredCorridor: corridorId,
    entrances: Object.fromEntries(
      buildings.map((item) => [item.id, item.entrances]),
    ),
    records(source) {
      const records = source
        .concat(
          moves.map(([, id]) => ({
            id,
            kind: "building",
            status: "registered-exterior",
            name: replacements.get(id).name,
            campus_id: replacements.get(id).campus_id,
          })),
          splits.map(([id, sourceId]) => ({
            id,
            kind: "building",
            status: "registered-exterior",
            split_source_id: sourceId,
          })),
          newBuildingIds.map((id) => ({
            id,
            kind: "building",
            status: "registered-exterior",
          })),
        )
        .filter(({ id }) => !absorbedIds.includes(id))
        .map((record) => {
          const building = replacements.get(record.id);
          if (Object.hasOwn(identityMoves, record.id)) {
            const candidate = { ...record };
            for (const key of [
              "name",
              "campus_id",
              "name_source",
              "name_match",
              "name_anchor_lon_lat",
              "anchor_note",
            ])
              delete candidate[key];
            return candidate;
          }
          return building
            ? {
                ...record,
                ...(Object.hasOwn(registeredNames, record.id) && {
                  name: building.name,
                  campus_id: building.campus_id,
                  name_match: "registered-campus-outline",
                }),
                ...(Object.hasOwn(registeredAddresses, record.id) && {
                  name: building.name,
                  street_address: building.street_address,
                  name_match: "registered-municipal-address",
                }),
                footprint_enu_m: building.footprint_enu_m,
                footprint_holes_enu_m: building.footprint_holes_enu_m ?? [],
                ...(building.ground_footprints_enu_m && {
                  ground_footprints_enu_m: building.ground_footprints_enu_m,
                }),
                area_m2: building.area_m2 ?? record.area_m2,
                base_z_m: building.base_z_m,
                roof_z_m: building.roof_z_m,
                height_m: building.roof_z_m - building.base_z_m,
                collision_extra_enu_m: building.support_collision_enu_m ?? [],
              }
            : record;
        });
      return records;
    },
    install(root, baseRoot, installedReviews = []) {
      if (
        prerequisiteSiteSha &&
        !installedReviews.some(
          ({ descriptorSha }) => descriptorSha === prerequisiteSiteSha,
        )
      )
        throw new Error("Exterior review prerequisite site was not installed.");
      if (
        navigationPredecessors.some(
          ({ sha256 }) =>
            !installedReviews.some((review) => review.descriptorSha === sha256),
        )
      )
        throw new Error("Exterior review path predecessor was not installed.");
      if (
        prerequisiteIds.some(
          (id) => root.getObjectByName(id)?.userData.asset_id !== id,
        )
      )
        throw new Error("Missing registered predecessor for exterior review.");
      if (addedIds.some((id) => root.getObjectByName(id)))
        throw new Error(
          "An exterior review attempted to add an existing building.",
        );
      const batchIds = new Set(batches.map(({ id }) => id));
      const sources = [
        ...ids.filter((id) => !addedIds.includes(id) && !batchIds.has(id)),
        ...absorbedIds.filter((id) => !batchIds.has(id)),
      ];
      const prior = sources.map((id) => root.getObjectByName(id));
      if (
        prior.some(
          (node, i) =>
            node?.userData.asset_id !== sources[i] ||
            !(
              node.isMesh ||
              (node.isGroup &&
                node.children.length &&
                node.children.every((child) => child.isMesh))
            ),
        )
      )
        throw new Error("Missing source building mesh for exterior review.");
      const byTarget = new Map();
      for (const item of batches) {
        if (!byTarget.has(item.target)) byTarget.set(item.target, []);
        byTarget.get(item.target).push(item);
      }
      const stagedBatches = Array.from(byTarget.values(), (items) =>
        stageBatchRemoval(root, items),
      );
      const road = corridor && stageCorridor(baseRoot, corridor);
      const treeRemoval = stageContextTreeRemoval(root, trees);
      const stagedLawnCut =
        lawnCut && stagePilotLawnCut(root, lawnCut, lawnRemainder);
      const terrainCuts = terrainGridCut
        ? stageTerrainGridCut(
            root,
            baseRoot,
            terrainGridCut.cells_enu_m,
            terrainGridCut.cut_lawn_extension,
            terrainGridCut.lawn_face_count,
          )
        : priceCourtyardCut
          ? stagePriceCourtyardCut(root, baseRoot, priceCourtyardCut)
          : [];
      if (expansionLawnCut) {
        const lawn = root.getObjectByName("campus-lawn-extension");
        terrainCuts.push(stageExpansionLawnCut(lawn, expansionLawnCut.faces));
        expansionLawnRemainder.material = lawn.material;
        expansionLawnRemainder.userData = {
          ...lawn.userData,
          ...expansionLawnRemainder.userData,
        };
      }
      if (treeRemoval) treeRemoval.geometry.setIndex(treeRemoval.index);
      for (const { mesh, ids, index, triangles, omitted } of stagedBatches) {
        if (ids.length) {
          mesh.geometry.setIndex(index);
          mesh.userData.asset_ids = ids;
          recordContextOmissions(mesh.geometry, triangles, omitted);
        } else {
          mesh.removeFromParent();
        }
      }
      if (road) {
        road.mesh.geometry.setIndex(road.index);
        roadRemainder.userData = { ...road.mesh.userData };
        roadRemainder.material = road.mesh.material;
        road.mesh.add(roadRemainder);
      }
      for (const mesh of prior) mesh.removeFromParent();
      if (terrainGridCut) {
        const surface = root.getObjectByName(
          terrainGridCut.cut_lawn_extension
            ? "campus-lawn-extension"
            : "Eugene_terrain_and_land_cover_L2",
        );
        ground.material = terrainGridCut.cut_lawn_extension
          ? surface.material.clone()
          : surface.material;
        ground.userData.context_haze_weight =
          surface.userData.context_haze_weight;
        ground.userData.surface_grain = surface.userData.surface_grain;
        if (terrainGridCut.cut_lawn_extension)
          ground.userData.lawn_tone = surface.userData.lawn_tone;
      }
      for (const { geometry, index } of terrainCuts) geometry.setIndex(index);
      root.add(scene);
      applyPilotLawnCut = stagedLawnCut;
      return trees.length;
    },
  };
}
