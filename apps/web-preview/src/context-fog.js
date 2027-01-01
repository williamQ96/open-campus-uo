// SPDX-License-Identifier: Apache-2.0
import * as THREE from "three";

// Spatial art direction, independent of camera distance. Exported GLBs stay PBR.
export function createContextFog(config) {
  if (!config) return null;
  const ring = config.polygon_enu_m;
  if (
    !Array.isArray(ring) ||
    ring.length < 3 ||
    ring.length > 16 ||
    ring.some(
      (p) =>
        !Array.isArray(p) ||
        p.length !== 2 ||
        p.some((v) => !Number.isFinite(v)),
    ) ||
    !Number.isFinite(config.transition_m) ||
    config.transition_m <= 0 ||
    !/^#[0-9a-f]{6}$/i.test(config.color) ||
    !Number.isFinite(config.strength) ||
    config.strength < 0 ||
    config.strength > 0.95 ||
    !Number.isFinite(config.desaturation) ||
    config.desaturation < 0 ||
    config.desaturation > 1
  )
    throw Error("Invalid background haze configuration");
  const daytimeTint = new THREE.Color(config.color),
    nightTint = new THREE.Color(0x243958);
  const uniforms = {
    contextRing: { value: ring.map((p) => new THREE.Vector2(p[0], -p[1])) },
    contextTransition: { value: config.transition_m },
    contextStrength: { value: config.strength },
    contextDesaturation: { value: config.desaturation },
    contextTint: { value: new THREE.Color(config.color) },
    contextRevealFocus: { value: new THREE.Vector2() },
    contextRevealRadius: { value: 0 },
    contextRevealFeather: { value: 160 },
    contextRevealOpacity: { value: 0 },
  };
  const applied = new WeakMap();
  const bakedGeometry = new WeakMap(),
    bakedMeshes = new WeakSet();
  let cachedVertices = 0,
    cachedMeshes = 0;
  let enabled = true;
  let revealProgress = 1;
  let revealLimit = 0;
  let lastRevealFrame;
  const initialRadius = 110,
    initialOpacity = 0.16;
  const revealField = `
    varying float vContextHaze;
    uniform vec2 contextRevealFocus;
    uniform float contextRevealRadius, contextRevealFeather, contextRevealOpacity;
    float revealHaze(vec2 p) {
      return contextRevealOpacity *
        smoothstep(contextRevealRadius, contextRevealRadius + contextRevealFeather,
          distance(p, contextRevealFocus));
    }
  `;
  const field = `
    uniform vec2 contextRing[${ring.length}];
    uniform float contextTransition, contextStrength, contextDesaturation;
    uniform vec3 contextTint;
    float contextWeight(vec2 p) {
      bool inside=false;float gap=1e10;
      for(int i=0;i<${ring.length};i++) {
        vec2 a=contextRing[i],b=contextRing[(i+1)%${ring.length}];
        vec2 edge=b-a;
        float t=clamp(dot(p-a,edge)/max(dot(edge,edge),0.0001),0.0,1.0);
        gap=min(gap,length(p-a-edge*t));
        if((a.y>p.y)!=(b.y>p.y)) {
          float crossX=(b.x-a.x)*(p.y-a.y)/(b.y-a.y)+a.x;
          if(p.x<crossX)inside=!inside;
        }
      }
      return inside?0.0:smoothstep(0.0,contextTransition,gap)*contextStrength;
    }
  `;
  function weightAt(x, z) {
    let inside = false,
      gap = Infinity;
    for (let i = 0; i < ring.length; i++) {
      const a = uniforms.contextRing.value[i],
        b = uniforms.contextRing.value[(i + 1) % ring.length];
      const dx = b.x - a.x,
        dz = b.y - a.y;
      const t = Math.max(
        0,
        Math.min(
          1,
          ((x - a.x) * dx + (z - a.y) * dz) /
            Math.max(dx * dx + dz * dz, 0.0001),
        ),
      );
      gap = Math.min(gap, Math.hypot(x - a.x - dx * t, z - a.y - dz * t));
      if (
        a.y > z != b.y > z &&
        x < ((b.x - a.x) * (z - a.y)) / (b.y - a.y) + a.x
      )
        inside = !inside;
    }
    const t = Math.max(0, Math.min(1, gap / config.transition_m));
    return inside ? 0 : t * t * (3 - 2 * t);
  }
  const api = {
    config,
    get enabled() {
      return enabled;
    },
    setNight(fraction) {
      uniforms.contextTint.value.copy(daytimeTint).lerp(nightTint, fraction);
    },
    setEnabled(on) {
      enabled = !!on;
      uniforms.contextStrength.value = enabled ? config.strength : 0;
    },
    beginReveal(x, z) {
      uniforms.contextRevealFocus.value.set(x, z);
      revealLimit = Math.max(
        initialRadius,
        ...uniforms.contextRing.value.map((point) =>
          point.distanceTo(uniforms.contextRevealFocus.value),
        ),
      );
      revealProgress = 0;
      lastRevealFrame = undefined;
      uniforms.contextRevealRadius.value = initialRadius;
      uniforms.contextRevealOpacity.value = initialOpacity;
    },
    get revealing() {
      return revealProgress < 1;
    },
    updateReveal(target, now, reducedMotion = false) {
      if (!api.revealing) return;
      const elapsed = Math.min(64, Math.max(0, now - (lastRevealFrame ?? now)));
      lastRevealFrame = now;
      const requested = Math.max(revealProgress, Math.min(1, target));
      revealProgress +=
        (requested - revealProgress) * (1 - Math.exp(-elapsed / 135));
      if (reducedMotion || (requested === 1 && revealProgress > 0.997))
        revealProgress = 1;
      uniforms.contextRevealRadius.value = THREE.MathUtils.lerp(
        initialRadius,
        revealLimit,
        revealProgress,
      );
      uniforms.contextRevealOpacity.value =
        initialOpacity *
        (1 - THREE.MathUtils.smoothstep(revealProgress, 0.72, 1));
    },
    revealState: () => ({
      focus: uniforms.contextRevealFocus.value.toArray(),
      radius: uniforms.contextRevealRadius.value,
      progress: revealProgress,
    }),
    apply(material, weight = 1) {
      if (applied.has(material)) return;
      const record = { baked: false };
      applied.set(material, record);
      const previous = material.onBeforeCompile,
        cache = material.customProgramCacheKey.bind(material);
      const key = cache();
      material.onBeforeCompile = function (shader, renderer) {
        previous.call(this, shader, renderer);
        Object.assign(shader.uniforms, uniforms);
        shader.uniforms.contextMaterialWeight = { value: weight };
        shader.vertexShader = shader.vertexShader
          .replace(
            "#include <common>",
            "#include <common>\n" +
              revealField +
              (record.baked
                ? "attribute float contextHazeWeight; uniform float contextStrength;"
                : field),
          )
          .replace(
            "#include <project_vertex>",
            "#include <project_vertex>\nvec4 hazePoint=vec4(transformed,1.0);\n#ifdef USE_INSTANCING\nhazePoint=instanceMatrix*hazePoint;\n#endif\nvec2 hazeWorld=(modelMatrix*hazePoint).xz;\nvContextHaze=" +
              (record.baked
                ? "contextHazeWeight*contextStrength;"
                : "contextWeight(hazeWorld);") +
              "\nif(contextRevealOpacity>0.0) vContextHaze=max(vContextHaze,contextStrength*revealHaze(hazeWorld));",
          );
        shader.fragmentShader = shader.fragmentShader
          .replace(
            "#include <common>",
            "#include <common>\nvarying float vContextHaze;\nuniform float contextDesaturation, contextMaterialWeight;\nuniform vec3 contextTint;",
          )
          .replace(
            "#include <tonemapping_fragment>",
            `
          float contextHaze=vContextHaze*contextMaterialWeight;
          float contextLuma=dot(gl_FragColor.rgb,vec3(0.2126,0.7152,0.0722));
          gl_FragColor.rgb=mix(gl_FragColor.rgb,vec3(contextLuma),contextHaze*contextDesaturation);
          gl_FragColor.rgb=mix(gl_FragColor.rgb,contextTint,contextHaze);
          #include <tonemapping_fragment>`,
          );
      };
      material.customProgramCacheKey = () =>
        key +
        "|spatial-context-haze-v4|" +
        ring.length +
        (record.baked ? "|baked" : "|dynamic");
      material.needsUpdate = true;
    },
    // Call only after final placement of a static map layer. The shader still
    // interpolates the exact same per-vertex field; only its repeated work moves
    // to load time. Moving/skinned/instanced inputs retain the original path.
    bakeMesh(mesh, materials = [mesh.material].flat()) {
      if (
        !mesh.isMesh ||
        mesh.isSkinnedMesh ||
        mesh.isInstancedMesh ||
        mesh.morphTargetInfluences?.length
      )
        return false;
      mesh.updateWorldMatrix(true, false);
      let geometry = mesh.geometry;
      const key = mesh.matrixWorld.elements.join(",");
      let cached = bakedGeometry.get(geometry);
      if (
        (cached && cached.key !== key) ||
        (!cached && geometry.hasAttribute("contextHazeWeight"))
      ) {
        geometry = geometry.clone();
        mesh.geometry = geometry;
        cached = null;
      }
      if (!cached) {
        const pos = geometry.attributes.position,
          values = new Float32Array(pos.count),
          p = new THREE.Vector3();
        for (let i = 0; i < pos.count; i++) {
          p.fromBufferAttribute(pos, i).applyMatrix4(mesh.matrixWorld);
          values[i] = weightAt(p.x, p.z);
        }
        geometry.setAttribute(
          "contextHazeWeight",
          new THREE.BufferAttribute(values, 1),
        );
        bakedGeometry.set(geometry, { key });
        cachedVertices += pos.count;
      }
      for (const material of materials) {
        api.apply(material);
        const record = applied.get(material);
        if (!record.baked) {
          record.baked = true;
          material.needsUpdate = true;
        }
      }
      if (!bakedMeshes.has(mesh)) {
        bakedMeshes.add(mesh);
        cachedMeshes++;
      }
      return true;
    },
    state: () => ({
      cachedMeshes,
      cachedVertices,
      additionalBytes: cachedVertices * 4,
    }),
  };
  return api;
}
