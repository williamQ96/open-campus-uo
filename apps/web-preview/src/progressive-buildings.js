// SPDX-License-Identifier: Apache-2.0
import * as THREE from "three";

const INTRO_MS = 200;
const SWAP_MS = 300;
const screenMask = `
  float campusNoise = fract(52.9829189 *
    fract(dot(floor(gl_FragCoord.xy), vec2(0.06711056, 0.00583715))));
`;

export function configureMask(material, mode, level, source = material) {
  const compile = source.onBeforeCompile;
  const cacheKey = source.customProgramCacheKey();
  material.customProgramCacheKey = () => `${cacheKey}:campus-mask:${mode}`;
  material.onBeforeCompile = (shader, renderer) => {
    compile.call(material, shader, renderer);
    shader.uniforms.campusLevel = level;
    shader.fragmentShader =
      "uniform float campusLevel;\n" + shader.fragmentShader;
    let discard = "campusNoise >= campusLevel";
    if (mode === "out") discard = "campusNoise < campusLevel";
    if (mode === "proxy") {
      shader.vertexShader = shader.vertexShader
        .replace(
          "#include <common>",
          "#include <common>\nattribute float campusDetail; varying float vCampusDetail;",
        )
        .replace(
          "#include <begin_vertex>",
          "#include <begin_vertex>\nvCampusDetail = campusDetail;",
        )
        .replace(
          "#include <project_vertex>",
          "#include <project_vertex>\nif (campusDetail >= 1.0) gl_Position = vec4(2.0, 2.0, 2.0, 1.0);",
        );
      shader.fragmentShader =
        "varying float vCampusDetail;\n" + shader.fragmentShader;
      discard = "campusNoise >= campusLevel || campusNoise < vCampusDetail";
    }
    shader.fragmentShader = shader.fragmentShader.replace(
      "#include <alphatest_fragment>",
      `#include <alphatest_fragment>\n${screenMask}\nif (${discard}) discard;`,
    );
  };
}

export function createProgressiveBuildings(proxyRoot, batches, ranges) {
  const parent = new THREE.Group();
  parent.name = "Progressive campus buildings";
  parent.add(proxyRoot);
  const detail = new THREE.Group();
  detail.name = "Early detailed buildings";
  parent.add(detail);
  const level = { value: 0 };
  const early = new Map();
  const transitions = [];
  let introStart;
  let adopted = false;
  let firstDetailMs = null,
    firstDetailId = null;
  const shown = new Set();
  for (const batch of batches) {
    const count = batch.geometry.attributes.position.count;
    batch.geometry.setAttribute(
      "campusDetail",
      new THREE.BufferAttribute(new Float32Array(count), 1).setUsage(
        THREE.DynamicDrawUsage,
      ),
    );
    configureMask(batch.material, "proxy", level);
  }

  function setProxy(id, value) {
    for (const [batch, first, count] of ranges.get(id)) {
      if (!count) continue;
      const attribute = batch.geometry.attributes.campusDetail;
      attribute.array.fill(value, first, first + count);
      attribute.addUpdateRange(first, count);
      attribute.needsUpdate = true;
    }
  }

  function mask(mesh, kind, progress) {
    const original = mesh.material;
    const clone = (from) => {
      const material = from.clone();
      configureMask(material, kind, progress, from);
      return material;
    };
    const masked = Array.isArray(original)
      ? original.map(clone)
      : clone(original);
    mesh.material = masked;
    return () => {
      if (mesh.material === masked) mesh.material = original;
      for (const temporary of [].concat(masked)) temporary.dispose();
    };
  }

  function observe(mesh, id, progress) {
    const original = mesh.onAfterRender;
    mesh.onAfterRender = function (...args) {
      original.apply(this, args);
      if (!progress.value) return;
      shown.add(id);
      if (firstDetailMs === null) {
        firstDetailMs = performance.now();
        firstDetailId = id;
        performance.mark("campus:first-detail");
      }
      this.onAfterRender = original;
    };
  }

  function swap(id, meshes, outgoing, reduced, startProgress = 0) {
    const progress = { value: reduced ? 1 : startProgress };
    const release = meshes.map((mesh) => mask(mesh, "in", progress));
    if (outgoing) release.push(mask(outgoing, "out", progress));
    for (const mesh of meshes) observe(mesh, id, progress);
    const update = (value) => {
      progress.value = value;
      if (!outgoing) setProxy(id, value);
    };
    update(progress.value);
    const finish = () => {
      for (const restore of release) restore();
      outgoing?.removeFromParent();
    };
    if (reduced) finish();
    else transitions.push({ id, progress, startProgress, update, finish });
  }

  return {
    root: parent,
    promote(id, source, reduced) {
      if (!ranges.has(id) || early.has(id)) return;
      const visual = new THREE.Mesh(source.geometry, source.material);
      visual.matrix.copy(source.matrixWorld);
      visual.matrixAutoUpdate = false;
      detail.add(visual);
      early.set(id, visual);
      swap(id, [visual], null, reduced);
    },
    adopt(world, model, reduced) {
      const assembling = new Map();
      for (const transition of transitions) {
        assembling.set(transition.id, transition.progress.value);
        transition.finish();
      }
      transitions.length = 0;
      const finals = new Map();
      model.traverseVisible((mesh) => {
        const id = mesh.userData.asset_id || mesh.name;
        if (
          !mesh.isMesh ||
          mesh.userData.asset_kind !== "building" ||
          !ranges.has(id)
        )
          return;
        if (!finals.has(id)) finals.set(id, []);
        finals.get(id).push(mesh);
      });
      level.value = 1;
      adopted = true;
      world.add(parent);
      for (const id of ranges.keys()) {
        const meshes = finals.get(id);
        const temporary = early.get(id);
        if (!meshes) {
          setProxy(id, 1);
          temporary?.removeFromParent();
          continue;
        }
        const sameGeometry =
          temporary &&
          meshes.some((mesh) => mesh.geometry === temporary.geometry);
        const progress = assembling.get(id);
        if (sameGeometry && progress === undefined) {
          temporary.removeFromParent();
          continue;
        }
        if (!sameGeometry && temporary && progress === undefined) {
          swap(id, meshes, temporary, reduced);
        } else {
          temporary?.removeFromParent();
          swap(id, meshes, null, reduced, progress ?? 0);
        }
      }
      early.clear();
    },
    update(now, reduced) {
      introStart ??= now;
      if (!adopted)
        level.value = reduced ? 1 : Math.min((now - introStart) / INTRO_MS, 1);
      for (let index = transitions.length - 1; index >= 0; index--) {
        const transition = transitions[index];
        transition.start ??= now;
        const progress = reduced
          ? 1
          : Math.min(
              transition.startProgress + (now - transition.start) / SWAP_MS,
              1,
            );
        transition.update(progress);
        if (progress < 1) continue;
        transition.finish();
        transitions.splice(index, 1);
      }
      if (!adopted || transitions.length || !parent.parent) return;
      parent.removeFromParent();
      for (const batch of batches) {
        batch.geometry.dispose();
        batch.material.dispose();
      }
    },
    state() {
      return {
        introduction: level.value,
        visibleUpgrades: shown.size,
        active: transitions.length,
        firstDetailMs,
        firstDetailId,
      };
    },
  };
}
