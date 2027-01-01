// SPDX-License-Identifier: Apache-2.0
import { GLTFLoader } from "three/addons/loaders/GLTFLoader.js";
import { createReviewPriority } from "./campus-overview.js";
import { readPinnedScene } from "./pinned-scene.js";

const directory = "scenery-blocks/";
const catalogUrl = directory + "blocks.json";
const sha256 = /^[0-9a-f]{64}$/;
const fadeMs = 260;
const maxReady = 3;
const frameBytes = 265_000;

export async function loadSceneryCatalog(base, config, manifest) {
  const { scenery_blocks: descriptor, ...source } = config;
  if (!descriptor || !manifest) return null;
  try {
    if (descriptor.url !== catalogUrl || !sha256.test(descriptor.sha256))
      throw Error("Invalid scenery catalog pin.");
    const data = JSON.parse(
      new TextDecoder().decode(
        await readPinnedScene(base + catalogUrl, descriptor.sha256),
      ),
    );
    const digest = await crypto.subtle.digest(
      "SHA-256",
      new TextEncoder().encode(JSON.stringify(source)),
    );
    const sourceHash = Array.from(new Uint8Array(digest), (part) =>
      part.toString(16).padStart(2, "0"),
    ).join("");
    if (
      data.version !== 1 ||
      data.presentation_sha256 !== sourceHash ||
      data.base_model_sha256 !== manifest.model.sha256 ||
      data.block_size_m !== 120 ||
      typeof data.ford_arena !== "boolean" ||
      !Array.isArray(data.reviews) ||
      !data.reviews.every((pin) => sha256.test(pin)) ||
      !data.counts?.understory ||
      !Array.isArray(data.blocks) ||
      !data.blocks.length ||
      data.blocks.length > 300
    )
      throw Error("Scenery catalog does not match the campus inputs.");
    const seen = new Set();
    let faces = 0;
    for (const block of data.blocks) {
      const { x, z, part, url, bounds, bytes } = block;
      if (
        ![x, z, part].every(Number.isInteger) ||
        Math.abs(x) > 12 ||
        Math.abs(z) > 12 ||
        part < 0 ||
        part > 25 ||
        url !== directory + [x, z, part].join("_") + ".glb" ||
        seen.has(url) ||
        !sha256.test(block.sha256) ||
        !Number.isInteger(bytes) ||
        bytes < 1 ||
        bytes > frameBytes ||
        !Array.isArray(bounds) ||
        bounds.length !== 6 ||
        !bounds.every(Number.isFinite) ||
        !bounds.slice(0, 3).every((v, i) => v <= bounds[i + 3]) ||
        !Number.isInteger(block.faces) ||
        block.faces < 1 ||
        block.faces > 2200
      )
        throw Error("Invalid scenery block.");
      seen.add(url);
      faces += block.faces;
    }
    if (faces !== data.source_faces) throw Error("Incomplete scenery catalog.");
    return data;
  } catch (error) {
    console.warn(
      "Scenery blocks unavailable; using the preceding landscape.",
      error,
    );
    return null;
  }
}

function priorityInputs(blocks) {
  const footprints = [];
  const locations = {};
  for (const { url, bounds } of blocks) {
    const [west, bottom, southZ, east, top, northZ] = bounds;
    const north = -southZ;
    const south = -northZ;
    locations[url] = [west, south, east, north];
    footprints.push([
      url,
      bottom,
      top,
      [
        [west, south],
        [east, south],
        [east, north],
        [west, north],
      ],
    ]);
  }
  return [locations, footprints];
}

export function createSceneryStream({
  base,
  camera,
  catalog,
  add,
  onComplete,
  sculptures,
  groves = [],
  quality,
}) {
  // Extra pieces use the same view ordering, three fetch slots, byte budget,
  // pin verification and retry as the original 120 m cells.
  const pieces = sculptures?.blocks || [];
  const waiting = [
    ...catalog.blocks,
    ...groves.map((block) => ({ ...block, grove: true })),
    ...pieces.filter((b) => b.tier === "base"),
  ];
  const priority = createReviewPriority(
    camera,
    ...priorityInputs([...catalog.blocks, ...groves, ...pieces]),
  );
  const loader = new GLTFLoader();
  const fades = [];
  const failed = [];
  const ready = [];
  const loading = new Set();
  let installed = 0,
    shown = 0,
    groveShown = 0,
    completed = false;
  let firstBlockMs = null;
  let lastBlockMs = null;

  async function load(block) {
    try {
      const data = await readPinnedScene(base + block.url, block.sha256);
      if (data.byteLength > frameBytes || data.byteLength !== block.bytes)
        throw Error("Unexpected scenery block size.");
      const { scene } = await loader.parseAsync(data, base);
      const meshes = [];
      let faces = 0;
      scene.traverse((mesh) => {
        if (!mesh.isMesh) return;
        if (
          !mesh.geometry.index ||
          !mesh.geometry.attributes.position ||
          mesh.material.map ||
          (block.sculpture
            ? mesh.userData.asset_kind !== "sculpture" ||
              mesh.userData.asset_id !== "UO-ART-" + block.sculpture
            : !["vegetation", "landscape-detail"].includes(
                mesh.userData.asset_kind,
              ))
        )
          throw Error("Unexpected scenery block geometry.");
        faces += mesh.geometry.index.count / 3;
        if (
          !catalog.pavingOaksInstalled ||
          !mesh.userData.scenery_replaced_by_oaks
        )
          meshes.push(mesh);
      });
      if (faces !== block.faces || (block.sculpture && meshes.length !== 1))
        throw Error("Incomplete scenery block geometry.");
      ready.push({ block, meshes });
    } catch (error) {
      if (!block.retried) {
        waiting.push({ ...block, retried: true });
      } else {
        if (block.sculpture) sculptures.fail(block);
        else failed.push(block.url);
        console.warn("Could not load scenery block " + block.url, error);
      }
    } finally {
      loading.delete(block);
      setTimeout(startNext, 0);
    }
  }

  function startNext() {
    // Give the first focal block exclusive priority. Then overlap network
    // latency within the same three-slot buffer and per-frame GPU budget.
    if (
      !waiting.length ||
      loading.size + ready.length >= (installed ? maxReady : 1)
    )
      return;
    let best = 0;
    let score = priority(waiting[0].url, [waiting[0].url]);
    for (let i = 1; i < waiting.length; i++) {
      const block = waiting[i];
      const candidate = priority(block.url, [block.url]);
      if (candidate < score) {
        score = candidate;
        best = i;
      }
    }
    const [next] = waiting.splice(best, 1);
    loading.add(next);
    void load(next);
  }

  return {
    update(now, reducedMotion) {
      for (let i = fades.length - 1; i >= 0; i--) {
        const fade = fades[i];
        fade.progress.value = reducedMotion
          ? 1
          : Math.min((now - fade.start) / fadeMs, 1);
        if (fade.progress.value === 1) fades.splice(i, 1);
      }
      let remaining = frameBytes;
      // A slow frame can retire a small buffered group without publishing a
      // full cell's worth of GPU uploads at once.
      while (ready.length && ready[0].block.bytes <= remaining) {
        const { block, meshes } = ready.shift();
        const progress = { value: reducedMotion ? 1 : 0 };
        const reveal = block.tier !== "detail";
        add(meshes, reveal ? progress : null, block.url, block.trunks);
        installed++;
        if (block.sculpture) sculptures.install(block, meshes[0]);
        else if (block.grove) groveShown++;
        else shown++;
        if (reveal && !reducedMotion) fades.push({ start: now, progress });
        firstBlockMs ??= now;
        lastBlockMs = now;
        remaining -= block.bytes;
      }
      // Claim only the nearest upgrade when a slot is free. Camera motion
      // never cancels a claimed request or a retry. Optional detail does not
      // hold the progress indicator open or restart the completion callback.
      const upgrade = sculptures?.update(
        quality(),
        loading.size + ready.length < (installed ? maxReady : 1),
      );
      if (upgrade) waiting.push(upgrade);
      startNext();
      if (
        !completed &&
        waiting.every((block) => block.tier === "detail") &&
        [...loading].every((block) => block.tier === "detail") &&
        ready.every(({ block }) => block.tier === "detail") &&
        !fades.length
      ) {
        completed = true;
        onComplete();
      }
    },
    state: () => ({
      total: catalog.blocks.length,
      groveTotal: groves.length,
      groveShown,
      shown,
      pending: waiting.length,
      active: loading.values().next().value?.url ?? null,
      inFlight: loading.size,
      buffered: ready.length,
      failed: [...failed],
      firstBlockMs,
      lastBlockMs,
      completed,
    }),
  };
}
