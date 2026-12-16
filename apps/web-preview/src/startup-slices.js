// SPDX-License-Identifier: Apache-2.0
import * as THREE from "three";
import { configureMask } from "./progressive-buildings.js";

// The overview stays interactive. Borrow drawables for a scissored pass
// without reparenting them or changing their world matrices.
export async function prepareDetailFrame(
  renderer,
  scene,
  camera,
  preview,
  tick,
  progress,
  frameMs = 16,
) {
  const stage = new THREE.Scene();
  stage.matrixWorldAutoUpdate = false;
  stage.fog = scene.fog;
  const objects = [],
    lights = [],
    temporary = [],
    variants = new Set();
  // A first-use program can still block at the real draw after compileAsync.
  // Prepare the dissolve shaders too, with the final scene's lights and fog.
  function transition(mesh, mode) {
    for (const src of [].concat(mesh.material)) {
      const key = [
        mode,
        src.type,
        src.customProgramCacheKey(),
        src.side,
        src.vertexColors,
        !!src.map,
        mesh.geometry.attributes.color?.itemSize,
        !!src.flatShading,
        !!src.alphaTest,
        !!src.transparent,
      ].join("/");
      if (variants.has(key)) continue;
      variants.add(key);
      const material = src.clone();
      configureMask(material, mode, { value: 0.5 }, src);
      const probe = new THREE.Mesh(mesh.geometry, material);
      probe.frustumCulled = false;
      objects.push(probe);
      temporary.push(material);
    }
  }
  scene.updateMatrixWorld(true);
  scene.traverseVisible((object) => {
    if (object.isLight) lights.push(object);
    if (object.isMesh || object.isLine || object.isPoints || object.isSprite)
      objects.push(object);
    if (object.isMesh && object.userData.asset_kind === "building")
      transition(object, "in");
  });
  preview.traverseVisible((mesh) => {
    if (!mesh.isMesh) return;
    if (
      mesh.geometry.attributes.campusDetail ||
      mesh.parent.name !== "Early detailed buildings"
    )
      objects.push(mesh);
    else transition(mesh, "out");
  });
  const parallel = renderer.extensions.has("KHR_parallel_shader_compile");
  const scissor = new THREE.Vector4();
  const seenSkins = new Set();
  // Bound optional work when rendering slows down mid-warmup.
  const started = performance.now();
  const scale = THREE.MathUtils.clamp(frameMs / 14, 1, 4);
  let cursor = 0;
  const release = () => {
    for (const m of temporary) m.dispose();
  };
  try {
    while (cursor < objects.length && performance.now() - started < 2700) {
      let bytes = 0;
      const first = cursor;
      const limit = objects[first].isSkinnedMesh ? 8 : 80 * scale;
      while (
        cursor < objects.length &&
        cursor - first < limit &&
        bytes < 2000000 * scale
      ) {
        const mesh = objects[cursor];
        if (mesh.isSkinnedMesh) {
          const style = [
            mesh.material.type,
            mesh.material.side,
            !!mesh.material.vertexColors,
            !!mesh.material.map,
          ].join("/");
          if (!seenSkins.has(style)) {
            if (cursor > first) break;
            seenSkins.add(style);
          }
        }
        cursor++;
        for (const a of Object.values(mesh.geometry.attributes))
          bytes += a.array.byteLength;
      }
      stage.children = lights.concat(objects.slice(first, cursor));
      if (parallel) await renderer.compileAsync(stage, camera);
      else renderer.compile(stage, camera);
      await tick(() => {
        const test = renderer.getScissorTest();
        const shadow = renderer.shadowMap.needsUpdate;
        renderer.getScissor(scissor);
        try {
          renderer.shadowMap.needsUpdate = false;
          renderer.setScissorTest(true);
          renderer.setScissor(0, 0, 0, 0);
          renderer.render(stage, camera);
        } finally {
          renderer.shadowMap.needsUpdate = shadow;
          renderer.setScissor(scissor);
          renderer.setScissorTest(test);
        }
        progress(cursor / objects.length);
      });
    }
  } catch (error) {
    release();
    throw error;
  } finally {
    stage.children = [];
  }
  return release;
}
// Pace the visible reveal against completed work. Never skip ahead on a
// slow frame or continue past a stalled dependency.
export function createLoadPace() {
  let value = 0,
    last,
    previousInterval = 0;
  return (target, now, reduced = false) => {
    // Limit a single hitch, but don't require 157 frames on a slow GPU.
    // Two consecutive long frames indicate a lower sustained refresh rate.
    const interval = Math.max(0, now - (last ?? now));
    const limit = THREE.MathUtils.clamp(previousInterval * 1.5, 64, 500);
    const elapsed = Math.min(interval, limit);
    previousInterval = interval;
    last = now;
    const available = Math.min(1, Math.max(value, target));
    value = reduced ? available : Math.min(available, value + elapsed / 10000);
    return value;
  };
}

// Keep the last overview frame over the handoff for just the material fade.
// A gesture or camera motion invalidates it immediately. Never block picking.
export function captureOverview(renderer, preview, camera, orbit) {
  const source = renderer.domElement;
  if (!source.isConnected || !source.width || !source.height) return;
  const cover = document.createElement("canvas");
  cover.width = source.width;
  cover.height = source.height;
  const ctx = cover.getContext("2d");
  if (!ctx || !cover.animate) return;
  renderer.render(preview, camera);
  try {
    ctx.drawImage(source, 0, 0);
  } catch {
    return;
  }
  cover.setAttribute("aria-hidden", "true");
  cover.style.cssText =
    "position:absolute;inset:0;width:100%;height:100%;pointer-events:none;z-index:0";
  const origin = camera.matrixWorld.clone();
  return () => {
    if (!origin.equals(camera.matrixWorld)) return;
    source.parentElement.after(cover);
    const effect = cover.animate([{ opacity: 1 }, { opacity: 0 }], {
      duration: 320,
      fill: "forwards",
    });
    function remove() {
      cover.remove();
      effect.cancel();
      orbit.removeEventListener("start", remove);
      orbit.removeEventListener("change", remove);
      window.removeEventListener("resize", remove);
    }
    effect.onfinish = remove;
    orbit.addEventListener("change", remove);
    orbit.addEventListener("start", remove);
    window.addEventListener("resize", remove);
  };
}

export async function runInSlices(items, visit, yieldFrame, stride = 1) {
  let deadline = performance.now() + 5;
  for (let i = 0; i < items.length; i++) {
    if (i % stride === 0 && performance.now() >= deadline) {
      await yieldFrame();
      deadline = performance.now() + 5;
    }
    visit(items[i]);
  }
}
