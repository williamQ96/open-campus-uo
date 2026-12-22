// SPDX-License-Identifier: Apache-2.0
import * as THREE from "three";
import { GLTFLoader } from "three/addons/loaders/GLTFLoader.js";
import { readPinnedScene } from "./pinned-scene.js";
import { configureMask } from "./progressive-buildings.js";
import records from "../data/approved-facades.json";

// These optional layers never participate in picking, collision or routing.
export function installFacadeDetails({
  scene,
  camera,
  buildings,
  sites,
  fog,
  reduced,
  base,
}) {
  const loader = new GLTFLoader(),
    root = new THREE.Group();
  root.name = "Close-range facade details";
  scene.add(root);
  const available = records.filter((row) => buildings.has(row.buildingId));
  const links = new Map(
    available.map(({ buildingId, id }) => [buildingId, id]),
  );
  const entries = available
    .filter((row) => row.mount && sites.has(row.mount.siteSha))
    .map((row) => {
      const { center, yaw } = row.mount;
      return {
        row,
        center: new THREE.Vector3(...center),
        normal: new THREE.Vector3(Math.sin(yaw), 0, Math.cos(yaw)),
        blend: { value: 0 },
        target: 0,
        fade: 0,
        near: { tries: 0 },
        far: { tries: 0, mask: { value: 1 }, opacity: 0 },
      };
    });
  const pending = new Set(),
    cache = new Set(),
    frustum = new THREE.Frustum(),
    matrix = new THREE.Matrix4(),
    sphere = new THREE.Sphere(),
    offset = new THREE.Vector3();
  let last = -Infinity,
    previous = 0;
  async function load(e, far) {
    const slot = far ? e.far : e.near;
    pending.add(slot);
    const { id, sha256, mount, distance } = e.row;
    const hash = far ? distance : sha256;
    try {
      const url =
        base +
        "studies/" +
        (far ? "distance/" : "models/") +
        id +
        ".glb?v=" +
        hash.slice(0, 12);
      const bytes = await readPinnedScene(url, hash);
      const { scene: model } = await loader.parseAsync(bytes, "");
      model.name = far ? id + "-distance" : id;
      model.position.fromArray(mount.position);
      model.rotation.y = mount.yaw;
      model.scale.fromArray(mount.scale);
      const materials = new Set();
      model.traverse((m) => {
        if (!m.isMesh) return;
        m.receiveShadow = true;
        for (const material of [].concat(m.material)) {
          if (materials.has(material)) continue;
          materials.add(material);
          fog?.apply(material);
          if (far && material.name === "contact_shadow") {
            // The detail base sits 8 mm inside the supporting wall.
            m.position.z += 0.014 / mount.scale[2];
            material.depthWrite = false;
            material.polygonOffset = true;
            material.polygonOffsetFactor = -1;
            slot.shadow = material;
          } else {
            configureMask(
              material,
              far ? "out" : "in",
              far ? e.far.mask : e.blend,
            );
            if (far) slot.cutout = material;
          }
        }
      });
      model.visible = false;
      root.add(model);
      slot.model = model;
      cache.add(e);
    } catch (error) {
      slot.tries++;
      slot.after = performance.now() + 3000;
      console.warn("Retaining original facade for " + id, error);
    } finally {
      pending.delete(slot);
    }
  }
  function release(slot) {
    if (!slot.model) return;
    slot.model.removeFromParent();
    const materials = new Set(),
      textures = new Set();
    slot.model.traverse((m) => {
      if (!m.isMesh) return;
      m.geometry.dispose();
      for (const mat of [].concat(m.material)) materials.add(mat);
    });
    for (const mat of materials) {
      for (const value of Object.values(mat))
        if (value?.isTexture) textures.add(value);
      mat.dispose();
    }
    for (const tex of textures) {
      tex.dispose();
      tex.image?.close?.();
    }
    slot.model = slot.cutout = slot.shadow = null;
  }
  function update(now) {
    if (now - last >= 110) {
      last = now;
      camera.updateMatrixWorld();
      frustum.setFromProjectionMatrix(
        matrix.multiplyMatrices(
          camera.projectionMatrix,
          camera.matrixWorldInverse,
        ),
      );
      const candidates = [];
      for (const e of entries) {
        e.fade = e.target = 0;
        offset.subVectors(camera.position, e.center);
        const distance = offset.length();
        if (
          distance >= (e.row.distance ? 112 : 58) ||
          offset.dot(e.normal) <= 0.05 ||
          !frustum.intersectsSphere(sphere.set(e.center, 5))
        )
          continue;
        e.distance = distance;
        candidates.push(e);
      }
      candidates.sort((a, b) => a.distance - b.distance);
      const active = candidates.slice(0, 12);
      for (const e of active) {
        e.last = now;
        e.target = 1 - THREE.MathUtils.smoothstep(e.distance, 42, 58);
        e.fade = e.row.distance
          ? 1 - THREE.MathUtils.smoothstep(e.distance, 90, 112)
          : e.target;
      }
      // Fill the nearest missing primary representation before optional extras.
      for (const far of [false, true]) {
        for (const e of active) {
          if (pending.size >= 2) break;
          if (far ? !e.row.distance : e.target <= 0) continue;
          const slot = far ? e.far : e.near;
          if (
            !slot.model &&
            !pending.has(slot) &&
            slot.tries < 2 &&
            now >= (slot.after || 0)
          )
            void load(e, far);
        }
      }
    }
    const step = reduced.matches ? 1 : Math.min(64, now - previous) / 240;
    previous = now;
    for (const e of cache) {
      const target = e.near.model ? e.target : 0;
      e.blend.value += THREE.MathUtils.clamp(
        target - e.blend.value,
        -step,
        step,
      );
      if (e.near.model) e.near.model.visible = e.blend.value > 0;
      if (e.far.model) {
        e.far.opacity += THREE.MathUtils.clamp(
          e.fade - e.far.opacity,
          -step,
          step,
        );
        e.far.mask.value = Math.max(e.blend.value, 1 - e.far.opacity);
        e.far.model.visible = e.far.opacity > 0;
        if (e.far.shadow) e.far.shadow.opacity = e.far.opacity;
        if (e.far.cutout) e.far.cutout.visible = e.far.mask.value < 1;
      }
      if (
        e.blend.value === 0 &&
        !e.fade &&
        cache.size > 24 &&
        now - e.last > 1500
      ) {
        release(e.near);
        release(e.far);
        cache.delete(e);
      }
    }
  }
  return {
    links,
    update,
    state: () => ({
      eligible: entries.length,
      available: available.length,
      farEligible: entries.filter((e) => e.row.distance).length,
      loading: pending.size,
      cached: cache.size,
      visible: [...cache]
        .filter((e) => e.near.model?.visible)
        .map((e) => e.row.id),
      distant: [...cache]
        .filter((e) => e.far.model?.visible && e.far.cutout?.visible)
        .map((e) => e.row.id),
      errors: entries
        .filter((e) => Math.max(e.near.tries, e.far.tries) >= 2)
        .map((e) => e.row.id),
    }),
  };
}
