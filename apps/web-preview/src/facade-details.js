// SPDX-License-Identifier: Apache-2.0
import * as THREE from "three";
import { GLTFLoader } from "three/addons/loaders/GLTFLoader.js";
import { readPinnedScene } from "./pinned-scene.js";
import { configureMask } from "./progressive-buildings.js";
import records from "../data/approved-facades.json";

// The host building remains authoritative for collision, picking and routing.
// These details share its verified site revision and disappear at campus scale.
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
        level: { value: 0 },
        target: 0,
        tries: 0,
        after: 0,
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
  async function load(e) {
    pending.add(e);
    const { id, sha256, mount } = e.row;
    try {
      const url =
        base + "studies/models/" + id + ".glb?v=" + sha256.slice(0, 12);
      const bytes = await readPinnedScene(url, sha256);
      const { scene: model } = await loader.parseAsync(bytes, "");
      model.name = id;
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
          configureMask(material, "in", e.level);
        }
      });
      model.visible = false;
      root.add(model);
      e.model = model;
      cache.add(e);
    } catch (error) {
      e.tries++;
      e.after = performance.now() + 3000;
      console.warn("Retaining original facade for " + id, error);
    } finally {
      pending.delete(e);
    }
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
      const near = [];
      for (const e of entries) {
        e.target = 0;
        offset.subVectors(camera.position, e.center);
        const distance = offset.length();
        if (
          distance >= 58 ||
          offset.dot(e.normal) <= 0.05 ||
          !frustum.intersectsSphere(sphere.set(e.center, 5))
        )
          continue;
        e.distance = distance;
        near.push(e);
      }
      near.sort((a, b) => a.distance - b.distance);
      for (const e of near.slice(0, 12)) {
        e.target = 1 - THREE.MathUtils.smoothstep(e.distance, 42, 58);
        e.last = now;
        if (
          !e.model &&
          !pending.has(e) &&
          pending.size < 2 &&
          e.tries < 2 &&
          now >= e.after
        )
          void load(e);
      }
    }
    const step = reduced.matches ? 1 : Math.min(64, now - previous) / 240;
    previous = now;
    for (const e of cache) {
      const v = e.level.value;
      e.level.value = v + THREE.MathUtils.clamp(e.target - v, -step, step);
      e.model.visible = e.level.value > 0;
      if (!e.model.visible && cache.size > 24 && now - e.last > 1500) {
        e.model.removeFromParent();
        e.model.traverse((m) => {
          if (m.isMesh) {
            m.geometry.dispose();
            for (const mat of [].concat(m.material)) mat.dispose();
          }
        });
        e.model = null;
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
      loading: pending.size,
      cached: cache.size,
      visible: [...cache].filter((e) => e.model.visible).map((e) => e.row.id),
      errors: entries.filter((e) => e.tries >= 2).map((e) => e.row.id),
    }),
  };
}
