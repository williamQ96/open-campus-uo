// SPDX-License-Identifier: Apache-2.0
import { addSeasonalMaterial } from "./scene-light.js";
import { applyGroundCover, surfaceKind } from "./ground-cover.js";
import { installGroves } from "./campus-groves.js";
import { applyFinishes } from "./finish-atlas.js";
// Optional authored art layer. It never rewrites the measured scene manifest.
import * as THREE from "three";
import { loadQueued } from "./campus-overview.js";
import { applyWallColorPatch } from "./wall-color-patch.js";
import { applySourceTrianglePatch } from "./source-triangle-patch.js";
import { applyBatchPalette } from "./batch-palette.js";
import { mergeBatchBuildingDetail } from "./batch-building-detail.js";
import {
  recipeSupports,
  mergePinnedBuildingOverlays,
} from "./building-overlay-batches.js";
import { applyBuildingRoofSlope } from "./building-roof-slope.js";
import { installContextRoofRefinements } from "./context-roof-refinements.js";
import {
  applyPilotTreeClearance,
  applyRegisteredPilotTrees,
  applyVegetationPatch,
} from "./vegetation-patch.js";
import { readPinnedScene } from "./pinned-scene.js";
import { applyCanopyTone } from "./canopy-tone.js";
import { varyPlanting } from "./planting-variation.js";
import { refineContextTrunks } from "./context-trunks.js";
import { varyContextTrunks } from "./context-trunk-variation.js";
import {
  installExteriorDetail,
  mergeEnvironmentDetail,
  mergeLocalDetailKind,
  mergeBuildingDetailIntoSource,
} from "./exterior-detail.js";
import {
  collisionBoxesForDetail,
  overlayCollisionBoxesForDetail,
} from "./collision-supplement.js";
import { GLTFLoader } from "three/addons/loaders/GLTFLoader.js";
import { applySurfaceGrain } from "./surface-grain.js";
import { createContextFog } from "./context-fog.js";
import { markPavingJoints, applyPavingJoints } from "./paving-joints.js";
import { markLawnTone, applyLawnTone } from "./lawn-tone.js";
import { installPilotHardscape } from "./pilot-hardscape.js";
import { installPilotTrees } from "./pilot-trees-l2.js";
import { installContextTrees } from "./context-trees-l2.js";
import { installUnderstory } from "./understory-l2.js";
import { loadSceneryCatalog } from "./scenery-blocks.js";
import { configureMask } from "./progressive-buildings.js";
import { freezeStaticTransforms } from "./render-stability.js";
import { loadFoundationL2 } from "./foundation-l2.js";
import {
  styleFoundation,
  uncoverUniversityDistrictParking,
} from "./foundation-lawn-corrections.js";

export function sceneAssetUrl(base, name) {
  if (
    typeof name !== "string" ||
    !/^[\w./-]+$/.test(name) ||
    name.startsWith("/") ||
    name.split("/").includes("..")
  )
    throw new Error("Presentation asset must stay inside the scene directory.");
  return base + name;
}

export function setEmissive(object, color) {
  object?.traverse((child) => {
    if (!child.isMesh) return;
    for (const material of Array.isArray(child.material)
      ? child.material
      : [child.material])
      material.emissive?.setHex(color);
  });
}

function pilotFurnishingBoxes(root, config) {
  const { placement_count: placementCount = 21, collision_boxes_enu_m: boxes } =
    config.pilot_furnishings;
  const original = root.getObjectByName("furniture");
  const sourceCounts = [432, 960, 2376];
  if (
    config.verify_source_sha256 !== true ||
    original?.children.length !== sourceCounts.length ||
    original.children.some(
      (child, index) =>
        child.geometry?.getAttribute("position")?.count !== sourceCounts[index],
    )
  )
    throw new Error("Source furniture batch changed.");
  if (
    !Array.isArray(boxes) ||
    !Number.isInteger(placementCount) ||
    placementCount < 1 ||
    placementCount > 64 ||
    boxes.length !== placementCount ||
    boxes.some(
      (box) =>
        !Array.isArray(box) ||
        box.length !== 4 ||
        !box.every((n) => Number.isFinite(n) && Math.abs(n) < 1000) ||
        box[2] <= box[0] ||
        box[3] <= box[1] ||
        box[2] - box[0] > 2.1 ||
        box[3] - box[1] > 0.65,
    )
  )
    throw new Error("Invalid furnishing collision envelopes.");
  return boxes;
}

async function installPilotFurnishings(root, base, config) {
  try {
    const boxes = pilotFurnishingBoxes(root, config);
    const { url, sha256 } = config.pilot_furnishings;
    const original = root.getObjectByName("furniture");
    const bytes = await readPinnedScene(sceneAssetUrl(base, url), sha256);
    const { scene } = await new GLTFLoader().parseAsync(bytes, base);
    const replacement = scene.getObjectByName("pilot-furnishings-l2");
    if (
      replacement?.children.length !== 3 ||
      replacement.children.some((child) => !child.isMesh)
    )
      throw new Error("Invalid furnishing batches.");
    replacement.userData.asset_kind = "landscape-detail";
    original.removeFromParent();
    root.add(replacement);
    return boxes;
  } catch (error) {
    console.warn(
      "Pilot furnishings unavailable; retaining the original furnishings.",
      error,
    );
    return [];
  }
}

export async function loadPresentation(
  base,
  name,
  buildingIds,
  {
    config,
    exteriorReview,
    cascadeReview,
    buildingReview,
    buildingReviews = buildingReview ? [buildingReview] : [],
    previewFog,
    sourceScene,
    manifest,
    onFoundation,
    yieldFrame,
    onInstalled,
    skipFoundationL2,
    skipContextRoofs,
    skipPilotClearance,
    skipPilotTrees,
    skipContextTrees,
    skipUnderstory,
    skipPilotFurnishings,
    skipPilotHardscape,
    skipSceneryBlocks,
  } = {},
) {
  if (!config) {
    const response = await fetch(sceneAssetUrl(base, name));
    if (!response.ok)
      throw new Error("Could not load presentation: " + response.status);
    config = await response.json();
  }
  if (config.version !== 1 || !Array.isArray(config.replaces_building_ids))
    throw new Error("Unsupported presentation contract.");
  for (const id of config.replaces_building_ids)
    if (!buildingIds.has(id))
      throw new Error("Unknown presentation building: " + id);
  const foundationTask =
    manifest && config.landcover_l2 && !skipFoundationL2
      ? loadFoundationL2(base, manifest, config, exteriorReview)
          .catch((error) => {
            console.warn(
              "Ground refinement unavailable; using the prior foundation.",
              error,
            );
            return null;
          })
          .then((land) => {
            if (land && onFoundation) {
              try {
                onFoundation(land);
              } catch (error) {
                console.warn("Ground preview unavailable.", error);
              }
            }
            return land;
          })
      : null;
  const sceneryTask = skipSceneryBlocks
    ? null
    : loadSceneryCatalog(base, config, manifest);
  const assetUrl = sceneAssetUrl(base, config.asset_url);
  let gltf;
  if (config.verify_source_sha256 === true) {
    if (
      !/^[0-9a-f]{64}$/.test(config.asset_sha256) ||
      !globalThis.crypto?.subtle
    )
      throw new Error("Source SHA-256 verification unavailable.");
    const asset = await fetch(assetUrl);
    if (!asset.ok)
      throw new Error("Could not load presentation asset: " + asset.status);
    const bytes = await asset.arrayBuffer();
    const digest = await crypto.subtle.digest("SHA-256", bytes);
    const hash = Array.from(new Uint8Array(digest), (v) =>
      v.toString(16).padStart(2, "0"),
    ).join("");
    if (hash !== config.asset_sha256)
      throw new Error("Presentation asset SHA-256 changed.");
    gltf = await new GLTFLoader().parseAsync(bytes, base);
  } else {
    gltf = await new GLTFLoader().loadAsync(assetUrl);
  }
  const batchPalettes = config.batch_palette_patches ?? [];
  if (
    !Array.isArray(batchPalettes) ||
    batchPalettes.some((entry) => !entry || typeof entry.url !== "string") ||
    new Set(batchPalettes.map((entry) => entry.url)).size !==
      batchPalettes.length
  )
    throw new Error("Invalid batch palette patches.");
  for (const entry of batchPalettes) {
    const response = await fetch(sceneAssetUrl(base, entry.url));
    if (!response.ok)
      throw new Error("Could not load batch palette patch: " + response.status);
    applyBatchPalette(gltf.scene, await response.json(), config.asset_sha256);
  }
  if (config.paving_joints_url) {
    const result = await fetch(sceneAssetUrl(base, config.paving_joints_url));
    if (!result.ok)
      throw new Error("Could not load paving joints: " + result.status);
    markPavingJoints(gltf.scene, await result.json(), config.asset_sha256);
  }
  if (config.planting_variation_url) {
    const response = await fetch(
      sceneAssetUrl(base, config.planting_variation_url),
    );
    if (!response.ok)
      throw new Error("Could not load planting variation: " + response.status);
    varyPlanting(gltf.scene, await response.json(), config.asset_sha256);
  }
  if (config.context_trunks_url) {
    const result = await fetch(sceneAssetUrl(base, config.context_trunks_url));
    if (!result.ok)
      throw new Error("Could not load context trunks: " + result.status);
    refineContextTrunks(gltf.scene, await result.json(), config.asset_sha256);
  }
  if (config.context_trunk_variation_url) {
    if (!config.context_trunks_url)
      throw new Error("Trunk variation requires refined trunks.");
    const result = await fetch(
      sceneAssetUrl(base, config.context_trunk_variation_url),
    );
    if (!result.ok)
      throw new Error("Could not load trunk variation: " + result.status);
    varyContextTrunks(gltf.scene, await result.json(), config.asset_sha256);
  }
  if (config.lawn_tone_url) {
    const result = await fetch(sceneAssetUrl(base, config.lawn_tone_url));
    if (!result.ok)
      throw new Error("Could not load lawn tone: " + result.status);
    markLawnTone(gltf.scene, await result.json(), config.asset_sha256);
  }
  const wallPatches = config.wall_color_patches ?? [];
  if (
    !Array.isArray(wallPatches) ||
    wallPatches.some((entry) => !entry || typeof entry.url !== "string") ||
    new Set(wallPatches.map((entry) => entry.url)).size !== wallPatches.length
  )
    throw new Error("Invalid wall color patches.");
  for (const entry of wallPatches) {
    const result = await fetch(sceneAssetUrl(base, entry.url));
    if (!result.ok)
      throw new Error("Could not load wall color patch: " + result.status);
    applyWallColorPatch(gltf.scene, await result.json(), config.asset_sha256);
  }
  const roofPatches = config.building_roof_patches ?? [];
  if (
    !Array.isArray(roofPatches) ||
    roofPatches.some((entry) => !entry || typeof entry.url !== "string") ||
    new Set(roofPatches.map((entry) => entry.url)).size !== roofPatches.length
  )
    throw new Error("Invalid building roof patches.");
  for (const entry of roofPatches) {
    const result = await fetch(sceneAssetUrl(base, entry.url));
    if (!result.ok)
      throw new Error("Could not load building roof patch: " + result.status);
    applyBuildingRoofSlope(
      gltf.scene,
      await result.json(),
      config.asset_sha256,
    );
  }
  let scenery = await sceneryTask;
  let stagedFurnishings;
  if (scenery && config.pilot_furnishings && !skipPilotFurnishings) {
    try {
      stagedFurnishings = pilotFurnishingBoxes(gltf.scene, config);
    } catch {
      scenery = null;
    }
  }
  let furnishingBoxes =
    stagedFurnishings ??
    (config.pilot_furnishings && !skipPilotFurnishings
      ? await installPilotFurnishings(gltf.scene, base, config)
      : []);
  const extraPatches = config.additional_environment_patches ?? [];
  if (
    !Array.isArray(extraPatches) ||
    extraPatches.some((entry) => !entry || typeof entry.url !== "string") ||
    new Set(extraPatches.map((entry) => entry.url)).size !== extraPatches.length
  )
    throw new Error("Invalid additional environment patches.");
  const treeSuppressionEntries = config.additional_tree_suppressions || [];
  const clearance = treeSuppressionEntries.find(
    (entry) => entry.operation === "pilot-tree-triangle-suppression-v1",
  );
  for (const patchUrl of [
    config.vegetation_patch_url,
    config.understory_patch_url,
    furnishingBoxes.length ? null : config.furniture_patch_url,
    config.fern_patch_url,
    config.tree_suppression_url,
    ...treeSuppressionEntries
      .filter((entry) => entry !== clearance)
      .map((entry) => entry.url),
    ...extraPatches.map((entry) => entry.url),
  ]) {
    if (
      !patchUrl ||
      (furnishingBoxes.length &&
        patchUrl === "pilot-bench-seat-suppression.json")
    )
      continue;
    const result = await fetch(sceneAssetUrl(base, patchUrl));
    if (!result.ok)
      throw new Error("Could not load vegetation patch: " + result.status);
    const patch = await result.json();
    if (patch.operation === "canopy-tone-v1")
      applyCanopyTone(gltf.scene, patch, config.asset_sha256);
    else applyVegetationPatch(gltf.scene, patch, config.asset_sha256);
  }
  let registeredPilotTrees = 0;
  const registration = config.registered_pilot_trees;
  if (registration && !skipPilotClearance) {
    try {
      if (config.verify_source_sha256 !== true)
        throw new Error("Tree registration requires source hash verification.");
      const url = sceneAssetUrl(base, registration.url);
      const patch = JSON.parse(
        new TextDecoder().decode(
          await readPinnedScene(url, registration.sha256),
        ),
      );
      registeredPilotTrees = applyRegisteredPilotTrees(
        gltf.scene,
        patch,
        config.asset_sha256,
        registration.trees,
      );
    } catch (error) {
      console.warn(
        "Pilot tree registration unavailable; retaining original tree placement.",
        error,
      );
    }
  }
  let omittedPilotTreeClearance = clearance?.suppressed_trees ?? 0;
  if (clearance && !skipPilotClearance) {
    try {
      if (config.verify_source_sha256 !== true)
        throw new Error(
          "Pilot tree clearance requires source hash verification.",
        );
      const url = sceneAssetUrl(base, clearance.url);
      const patch = JSON.parse(
        new TextDecoder().decode(await readPinnedScene(url, clearance.sha256)),
      );
      omittedPilotTreeClearance -= applyPilotTreeClearance(
        gltf.scene,
        patch,
        config.asset_sha256,
        clearance.suppressed_trees,
      );
    } catch (error) {
      console.warn(
        "Pilot tree clearance unavailable; using the prior planting.",
        error,
      );
    }
  }
  const detailUrls = [
    ...(config.exterior_detail_url ? [config.exterior_detail_url] : []),
    ...(config.exterior_details || []).map((entry) => entry.url),
  ];
  if (new Set(detailUrls).size !== detailUrls.length)
    throw new Error("Duplicate exterior detail layer.");
  const collisionSupplements = [];
  const localDetails = new Map();
  const buildingOverlayEntries = new Map();
  // Overlap the small, independent downloads with the site queue. Keep
  // the original byte order and wait for reviews before mutating geometry.
  const layers = detailUrls.filter(
    (url) =>
      !exteriorReview?.skippedDetails.has(url) &&
      !(
        furnishingBoxes.length &&
        (url === "pilot-bench-detail.json" || url === "pilot-lamp-detail.json")
      ),
  );
  const downloads = loadQueued(
    layers.map((url) => async () => {
      const response = await fetch(sceneAssetUrl(base, url));
      if (!response.ok)
        throw new Error("Could not load exterior detail: " + response.status);
      return response.arrayBuffer();
    }),
    (index) => index,
    () => {},
    4,
  );
  let layerBytes;
  [buildingReviews, cascadeReview, layerBytes] = await Promise.all([
    buildingReviews,
    cascadeReview,
    downloads,
  ]);
  const replacedDetails = new Set(
    buildingReviews.flatMap((review) => review.replacedDetails),
  );
  const detailReplacements = new Map();
  const deferredBatchDetails = new Map();
  let volcanologyOverlay;
  let layerStart = performance.now();
  const decoder = new TextDecoder();
  for (const [index, detailUrl] of layers.entries()) {
    if (yieldFrame && performance.now() - layerStart > 5) {
      await yieldFrame();
      layerStart = performance.now();
    }
    const bytes = layerBytes[index];
    if (!bytes) throw new Error("Missing exterior detail: " + detailUrl);
    const configuredSha =
      detailUrl === config.exterior_detail_url
        ? config.exterior_detail_sha256
        : config.exterior_details?.find((entry) => entry.url === detailUrl)
            ?.sha256;
    const rawBytes = recipeSupports(detailUrl, configuredSha) ? bytes : null;
    const detail = JSON.parse(decoder.decode(bytes));
    onInstalled?.(index / (layers.length + buildingReviews.length));
    const boxes = collisionBoxesForDetail(detail);
    const overlayBoxes = overlayCollisionBoxesForDetail(detail);
    if (boxes.length && overlayBoxes.length)
      throw new Error("Mixed collision envelope types.");
    if (detail.source_triangle_patch) {
      if (config.verify_source_sha256 !== true)
        throw new Error("Source triangle patch requires verified asset bytes.");
      applySourceTrianglePatch(gltf.scene, detail, config.asset_sha256);
    }
    const installed = installExteriorDetail(
      gltf.scene,
      detail,
      config.asset_sha256,
      buildingIds,
    );
    if (cascadeReview && detailUrl === "volcanology-south-detail.json")
      volcanologyOverlay = installed;
    if (rawBytes)
      buildingOverlayEntries.set(detailUrl, { rawBytes, group: installed });
    if (replacedDetails.has(detailUrl)) {
      if (detail.replace_building) {
        installed.name = detail.building_id;
        installed.userData.asset_id = detail.building_id;
      }
      detailReplacements.set(detailUrl, installed);
    }
    if (detail.merge_target)
      mergeEnvironmentDetail(gltf.scene, installed, detail);
    if (detail.merge_batch_target !== undefined) {
      // Keep replaceable details detachable until the new site is installed.
      if (replacedDetails.has(detailUrl))
        deferredBatchDetails.set(detailUrl, { installed, detail });
      else mergeBatchBuildingDetail(gltf.scene, installed, detail);
    } else if (detail.merge_source_vertex_count !== undefined)
      mergeBuildingDetailIntoSource(gltf.scene, installed, detail);
    if (
      [
        "anstett-south-detail.json",
        "anstett-lamps-detail.json",
        "chapman-west-detail.json",
        "tykeson-north-detail.json",
        "fenton-south-detail.json",
        "condon-east-detail.json",
        "peterson-south-detail.json",
        "university-hall-detail.json",
        "villard-east-detail.json",
      ].includes(detailUrl)
    ) {
      const expectedId =
        detailUrl === "chapman-west-detail.json"
          ? "roof-f5cea51d"
          : detailUrl === "tykeson-north-detail.json"
            ? "context-b0103"
            : detailUrl === "fenton-south-detail.json"
              ? "roof-4f0c798e"
              : detailUrl === "condon-east-detail.json"
                ? "roof-7ffcf31b"
                : detailUrl === "peterson-south-detail.json"
                  ? "roof-75e776d0"
                  : detailUrl === "university-hall-detail.json"
                    ? "roof-9017feee"
                    : detailUrl === "villard-east-detail.json"
                      ? "roof-399c648e"
                      : "roof-0a498bf7";
      if (detail.building_id !== expectedId)
        throw new Error("Local detail identity changed.");
      localDetails.set(detailUrl, installed);
    }
    if (boxes.length)
      collisionSupplements.push({ buildingId: detail.building_id, boxes });
    if (overlayBoxes.length)
      collisionSupplements.push({
        buildingId: detail.building_id,
        boxes: overlayBoxes,
        overlay: true,
      });
  }
  if (
    localDetails.has("anstett-south-detail.json") &&
    localDetails.has("anstett-lamps-detail.json")
  ) {
    const first = localDetails.get("anstett-south-detail.json");
    const second = localDetails.get("anstett-lamps-detail.json");
    mergeLocalDetailKind(first, second, "vegetation");
    mergeLocalDetailKind(first, second, "prop");
  }
  // Two nearby, non-selectable planting layers share the same material contract.
  if (
    localDetails.has("anstett-south-detail.json") &&
    localDetails.has("chapman-west-detail.json")
  ) {
    mergeLocalDetailKind(
      localDetails.get("anstett-south-detail.json"),
      localDetails.get("chapman-west-detail.json"),
      "vegetation",
    );
  }
  // Adjacent original source-pinned shrub layers share a static material;
  // building meshes and their selection identities remain independent.
  if (
    localDetails.has("university-hall-detail.json") &&
    localDetails.has("villard-east-detail.json")
  ) {
    mergeLocalDetailKind(
      localDetails.get("university-hall-detail.json"),
      localDetails.get("villard-east-detail.json"),
      "vegetation",
    );
  }
  let contextRoofRefinements;
  let foundationGrade;
  if (config.landcover_url) {
    let land = await foundationTask;
    foundationGrade = land?.grade;
    if (!land) {
      const url = sceneAssetUrl(base, config.landcover_url);
      land = exteriorReview
        ? await exteriorReview.loadSource(url, config.landcover_sha256, base)
        : await new GLTFLoader().loadAsync(url);
      land.scene.traverse(styleFoundation);
    }
    gltf.scene.add(land.scene);
    if (foundationGrade) {
      try {
        uncoverUniversityDistrictParking(gltf.scene, config.asset_sha256);
      } catch (error) {
        console.warn(
          "University District parking correction unavailable.",
          error,
        );
      }
    }
  }
  let siteTreeRemovals = 0;
  if (exteriorReview) {
    exteriorReview.replaceBuildings(gltf.scene, config);
    await exteriorReview.fitGrade(gltf.scene, yieldFrame);
    siteTreeRemovals += exteriorReview.fitContextTrees(gltf.scene);
    gltf.scene.add(exteriorReview.frontage);
  }
  if (cascadeReview) {
    try {
      cascadeReview.install(gltf.scene, volcanologyOverlay);
    } catch (error) {
      console.warn(
        "Cascade courtyard review unavailable; using the prior site.",
        error,
      );
      cascadeReview = null;
    }
  }
  const installedReviews = [];
  const supersededReviews = new Set();
  const replacedIds = new Set();
  const absorbedIds = [];
  let sliceStart = performance.now();
  for (const [slot, review] of buildingReviews.entries()) {
    onInstalled?.(
      (layers.length + slot) / (layers.length + buildingReviews.length),
    );
    if (supersededReviews.has(review.descriptorSha)) continue;
    try {
      // A whole-grid cut is expensive. Let the visible overview render
      // between cuts while retaining the authored installation order.
      if (
        yieldFrame &&
        (review.requiresBaseTerrain || performance.now() - sliceStart > 5)
      ) {
        await yieldFrame();
        sliceStart = performance.now();
      }
      const baseRoot =
        review.retiredCorridor || review.requiresBaseTerrain
          ? (await sourceScene)?.scene
          : undefined;
      siteTreeRemovals += review.install(
        gltf.scene,
        baseRoot,
        installedReviews,
      );
      installedReviews.push(review);
      for (const hash of review.supersedes) supersededReviews.add(hash);
      for (const id of [...review.ids, ...review.absorbedIds])
        replacedIds.add(id);
      absorbedIds.push(...review.absorbedIds);
      for (const url of review.replacedDetails) {
        detailReplacements.get(url)?.removeFromParent();
        deferredBatchDetails.delete(url);
        buildingOverlayEntries.delete(url);
        localDetails.delete(url);
      }
    } catch (error) {
      console.warn("Exterior review unavailable; using the prior site.", error);
    }
  }
  for (const { installed, detail } of deferredBatchDetails.values()) {
    try {
      mergeBatchBuildingDetail(gltf.scene, installed, detail);
    } catch (error) {
      // Another installed site may have changed this batch. Keep the facade
      // as a separate mesh when its pinned merge contract does not match.
      console.warn(
        "Deferred facade batch merge unavailable; keeping the separate facade.",
        error,
      );
    }
  }
  // Full-site reviews use the source ranges before roof caps are appended.
  // Rejected reviews leave their IDs available for the earlier roof recipe.
  if (config.context_roof_refinements && !skipContextRoofs) {
    try {
      contextRoofRefinements = await installContextRoofRefinements(
        gltf.scene,
        base,
        config,
        buildingIds,
        replacedIds,
      );
    } catch (error) {
      console.warn(
        "Context roof refinements unavailable; using the prior roofs.",
        error,
      );
    }
  }
  // Merge only after site replacements so the adopted approaches keep their own planting.
  if (
    localDetails.has("tykeson-north-detail.json") &&
    localDetails.has("fenton-south-detail.json")
  ) {
    mergeLocalDetailKind(
      localDetails.get("tykeson-north-detail.json"),
      localDetails.get("fenton-south-detail.json"),
      "vegetation",
    );
  }
  if (
    localDetails.has("condon-east-detail.json") &&
    localDetails.has("peterson-south-detail.json")
  ) {
    mergeLocalDetailKind(
      localDetails.get("condon-east-detail.json"),
      localDetails.get("peterson-south-detail.json"),
      "vegetation",
    );
  }
  await mergePinnedBuildingOverlays(
    gltf.scene,
    buildingOverlayEntries,
    config.asset_sha256,
  );
  const pilotHardscape = skipPilotHardscape
    ? null
    : await installPilotHardscape(gltf.scene, base, config, installedReviews);
  if (config.verify_source_sha256)
    await applyFinishes(gltf.scene, base, config.asset_sha256);
  const terrainSurfaces = installedReviews
    .map(({ terrainHeight }) => terrainHeight)
    .filter(Boolean);
  const siteSurfaces = installedReviews
    .map(({ walkableHeight }) => walkableHeight)
    .filter(Boolean);
  const hardscape = siteSurfaces.length
    ? {
        boxes: pilotHardscape?.boxes ?? [],
        flagpoleBoxes: pilotHardscape?.flagpoleBoxes ?? [],
        height(x, z) {
          let height = pilotHardscape?.height(x, z);
          for (const sample of siteSurfaces) {
            const surface = sample(x, z);
            if (surface !== undefined)
              height =
                height === undefined ? surface : Math.max(height, surface);
          }
          return height;
        },
      }
    : pilotHardscape;

  if (scenery) {
    const actual = installedReviews
      .map((review) => review.descriptorSha)
      .sort();
    if (
      Boolean(exteriorReview) !== scenery.ford_arena ||
      actual.length !== scenery.reviews.length ||
      actual.some((pin, i) => pin !== scenery.reviews[i]) ||
      registeredPilotTrees !== scenery.counts.registered ||
      omittedPilotTreeClearance !== scenery.counts.clearanceOmitted ||
      stagedFurnishings?.length !== scenery.counts.furnishings
    ) {
      scenery = null;
      if (stagedFurnishings)
        furnishingBoxes = await installPilotFurnishings(
          gltf.scene,
          base,
          config,
        );
    }
  }
  const groves =
    scenery && foundationGrade
      ? await installGroves(
          gltf.scene,
          base,
          installedReviews,
          config.landcover_l2.sha256,
        )
      : [];
  for (const area of groves) siteSurfaces.push(area.height);
  const pilotTreeClips = installedReviews
    .map(({ clipPilotTrees }) => clipPilotTrees)
    .filter(Boolean);
  let pilotTrees, refinedContextTrees, refinedUnderstory;
  if (scenery) {
    for (const name of [
      "vegetation",
      "campus-trees",
      "planting",
      "understory_1",
      "understory_2",
    ]) {
      const node = gltf.scene.getObjectByName(name);
      if (node) node.visible = false;
    }
    gltf.scene.getObjectByName("furniture")?.removeFromParent();
    const { counts } = scenery;
    pilotTrees = {
      visible: counts.pilot,
      omitted: counts.omitted,
      sha256: counts.pilotSha,
    };
    refinedContextTrees = counts.context;
    refinedUnderstory = counts.understory;
  } else {
    pilotTrees =
      skipPilotClearance || skipPilotTrees
        ? null
        : await installPilotTrees(
            gltf.scene,
            base,
            config,
            registeredPilotTrees,
            (clearance?.suppressed_trees ?? 0) - omittedPilotTreeClearance,
            pilotTreeClips,
          );
    if (!pilotTrees) {
      for (const clip of pilotTreeClips) {
        try {
          siteTreeRemovals += clip(gltf.scene, config.asset_sha256, false);
        } catch (error) {
          console.warn("Exterior review pilot tree clip unavailable.", error);
        }
      }
    }
    refinedContextTrees = skipContextTrees
      ? 0
      : await installContextTrees(gltf.scene, base, config);
    for (const { clipPilotUnderstory } of installedReviews) {
      if (!clipPilotUnderstory) continue;
      try {
        clipPilotUnderstory(gltf.scene);
      } catch (error) {
        console.warn("Exterior review understory clip unavailable.", error);
      }
    }
    refinedUnderstory = skipUnderstory
      ? null
      : await installUnderstory(gltf.scene, base, config);
  }
  siteTreeRemovals += pilotTrees?.omitted ?? 0;
  if (yieldFrame) await yieldFrame();
  return {
    ...createPresentation(
      gltf.scene,
      config,
      collisionSupplements.filter(
        ({ buildingId }) => !replacedIds.has(buildingId),
      ),
      absorbedIds,
      installedReviews.flatMap((review) => review.addedIds),
      JSON.stringify(previewFog?.config) === JSON.stringify(config.context_fog)
        ? previewFog
        : undefined,
    ),
    cascadeReview,
    buildingReviews: installedReviews,
    contextRoofHeights: contextRoofRefinements?.heights,
    contextBuildingRecords: contextRoofRefinements?.changedRecords,
    registeredPilotTrees,
    groves,
    scenery,
    refinedPilotTrees: pilotTrees?.visible ?? 0,
    pilotTreeSha: pilotTrees?.sha256,
    refinedContextTrees,
    refinedUnderstory,
    foundationGrade,
    omittedPilotTreeClearance,
    siteTreeRemovals,
    furnishingBoxes,
    terrainHeight(x, z) {
      for (const sample of terrainSurfaces) {
        const surface = sample(x, z);
        if (surface !== undefined) return surface;
      }
      return undefined;
    },
    hardscape,
  };
}

export function createPresentation(
  root,
  config,
  collisionSupplements = [],
  absorbedIds = [],
  addedIds = [],
  contextFog = createContextFog(config.context_fog),
) {
  const groups = new Map();
  const batchedIds = new Set();
  const registeredIds = new Set([...config.replaces_building_ids, ...addedIds]);
  const collisionMeshes = [];
  const materials = [];
  let hasFoundation = false;
  let toonEnabled = true;
  const ramp = new THREE.DataTexture(
    new Uint8Array([105, 185, 255]),
    3,
    1,
    THREE.RedFormat,
  );
  ramp.minFilter = ramp.magFilter = THREE.NearestFilter;
  ramp.needsUpdate = true;
  function styleMesh(object, progress) {
    const landscapeGlass =
      object.userData.asset_id === "price-courtyard-glass" ||
      object.userData.asset_id === "science-green-stair-glass";
    object.castShadow =
      !landscapeGlass && object.userData.asset_kind !== "landscape-surface";
    object.receiveShadow = true;
    const original = Array.isArray(object.material)
      ? object.material.map((material) => material.clone())
      : object.material.clone();
    const toToon = (source) =>
      new THREE.MeshToonMaterial({
        color: source.color.clone(),
        gradientMap: ramp,
        side: source.side,
        map: source.map,
        vertexColors: source.vertexColors,
        ...(landscapeGlass && {
          transparent: source.transparent,
          opacity: source.opacity,
          depthWrite: source.depthWrite,
        }),
      });
    const toon = Array.isArray(original)
      ? original.map(toToon)
      : toToon(original);
    for (const material of [original, toon].flat()) {
      const seasonalKind =
        object.name === "context-trees-rebuilt"
          ? "vegetation"
          : object.userData.asset_kind;
      addSeasonalMaterial(
        material,
        seasonalKind,
        Boolean(object.userData.lawn_tone) ||
          object.userData.surface_layer === "foundation",
      );
      contextFog?.apply(material, object.userData.context_haze_weight);
      if (object.userData.lawn_tone)
        applyLawnTone(material, object.userData.lawn_tone);
      if (object.userData.paving_joints)
        applyPavingJoints(material, object.userData.paving_joints);
      if (object.userData.surface_grain)
        applySurfaceGrain(material, object.userData.surface_grain);
      applyGroundCover(material, surfaceKind(object));
    }
    materials.push({ object, original, toon });
    object.material = toonEnabled ? toon : original;
    if (progress)
      for (const material of [original, toon].flat())
        configureMask(material, "in", progress);
    if (object.userData.asset_kind === "landscape-surface") {
      for (const material of [original, toon].flat()) {
        material.polygonOffset = true;
        const foundation = object.userData.surface_layer === "foundation";
        hasFoundation ||= foundation;
        material.polygonOffsetFactor = foundation ? -0.1 : -2;
        material.polygonOffsetUnits = foundation ? -0.25 : -4;
      }
    }
  }
  root.traverse((object) => {
    if (!object.isMesh) return;
    for (
      let parent = object.parent;
      parent && !object.userData.asset_kind;
      parent = parent.parent
    )
      if (parent.userData.asset_kind)
        object.userData = { ...parent.userData, ...object.userData };
    styleMesh(object);
    const id = object.userData.asset_id;
    if (object.userData.asset_kind === "context-building-batch") {
      if (!Array.isArray(object.userData.asset_ids))
        throw Error("Missing batch identities");
      for (const batchId of object.userData.asset_ids) {
        if (!registeredIds.has(batchId))
          throw Error("Unregistered context building: " + batchId);
        batchedIds.add(batchId);
      }
      collisionMeshes.push(object);
    }
    if (id && object.userData.asset_kind === "building") {
      if (!registeredIds.has(id))
        throw new Error("Unregistered authored building: " + id);
      if (!groups.has(id)) groups.set(id, new THREE.Group());
      groups.get(id).add(object.clone());
      collisionMeshes.push(object);
    }
  });
  // Groups reference the same materials, while original nodes retain their exported transforms.
  for (const id of registeredIds)
    if (!groups.has(id) && !batchedIds.has(id) && !absorbedIds.includes(id))
      throw new Error("Missing authored building geometry: " + id);
  return {
    root,
    config,
    groups,
    batchedIds,
    contextFog,
    collisionMeshes,
    collisionSupplements,
    hasFoundation,
    addLandscapeMeshes(meshes) {
      for (const mesh of meshes) {
        styleMesh(mesh);
        root.add(mesh);
      }
    },
    addSceneryMeshes(meshes, progress, wireframe, bakeHaze) {
      for (const mesh of meshes) {
        styleMesh(mesh, progress);
        for (const material of [mesh.material].flat())
          material.wireframe = wireframe;
        root.add(mesh);
        if (bakeHaze) contextFog?.bakeMesh(mesh);
        freezeStaticTransforms(mesh);
        // Upload the bounded buffers once, even when the camera has moved on.
        mesh.frustumCulled = false;
        mesh.onAfterRender = () => {
          mesh.frustumCulled = true;
          mesh.onAfterRender = () => {};
        };
      }
    },
    bakeStaticHaze() {
      for (const entry of materials)
        contextFog?.bakeMesh(entry.object, [entry.original, entry.toon].flat());
    },
    setToon(enabled) {
      toonEnabled = enabled;
      for (const entry of materials) {
        const wireframe = [entry.object.material].flat()[0].wireframe;
        entry.object.material = enabled ? entry.toon : entry.original;
        for (const material of [entry.object.material].flat())
          material.wireframe = wireframe;
      }
      // Selection uses actual scene meshes in either material mode.
      for (const [id, group] of groups) {
        group.clear();
        for (const object of collisionMeshes)
          if (object.userData.asset_id === id) group.add(object.clone());
      }
    },
  };
}
