// SPDX-License-Identifier: Apache-2.0
import * as T from "three";
import { mergeGeometries } from "three/addons/utils/BufferGeometryUtils.js";

// One indexed silhouette. The joint coordinate is signed for left/right.
// A per-instance gait drives both arm swing and knee flexion on the GPU.
function studentGeometry() {
  const pieces = [];
  function part(g, x, y, z, colour, joint = 0) {
    g.deleteAttribute("uv");
    g.translate(x, y, z);
    const tags = new Float32Array(g.attributes.position.count * 2);
    for (let i = 0; i < tags.length; i += 2) {
      tags[i] = colour;
      tags[i + 1] = joint;
    }
    g.setAttribute("wardrobe", new T.BufferAttribute(tags, 2));
    pieces.push(g);
  }
  function taper(rt, rb, h) {
    return new T.CylinderGeometry(rt, rb, h, 7);
  }
  function oval(x, y, z, w, h, d, colour) {
    part(new T.SphereGeometry(1, 8, 5).scale(w, h, d), x, y, z, colour);
  }
  part(taper(0.242, 0.188, 0.52).scale(1, 1, 0.676), 0, 1.175, 0, 0);
  part(taper(0.18, 0.164, 0.16).scale(1, 1, 0.73), 0, 0.9, 0, 2);
  part(taper(0.062, 0.072, 0.142), 0, 1.466, 0, 1);
  oval(0, 1.61, 0.012, 0.123, 0.161, 0.132, 1);
  oval(0, 1.698, -0.012, 0.136, 0.101, 0.139, 3);
  // Back of the hair and an optional bag against the spine.
  part(new T.BoxGeometry(0.202, 0.144, 0.08), 0, 1.612, -0.087, 3);
  part(new T.BoxGeometry(0.316, 0.39, 0.144), 0, 1.191, -0.18, 4);
  part(new T.BoxGeometry(0.236, 0.157, 0.06), 0, 1.127, -0.269, 5);
  for (const side of [-1, 1]) {
    part(taper(0.092, 0.073, 0.46), side * 0.104, 0.668, 0.001, 2, side);
    part(taper(0.072, 0.055, 0.4), side * 0.104, 0.277, 0.002, 2, side * 2);
    part(
      new T.BoxGeometry(0.129, 0.106, 0.247),
      side * 0.104,
      0.056,
      0.045,
      6,
      side * 2,
    );
    part(taper(0.084, 0.067, 0.294), side * 0.23, 1.26, 0, 0, side * 3);
    part(taper(0.062, 0.046, 0.282), side * 0.238, 0.992, 0.03, 1, side * 4);
    part(taper(0.047, 0.043, 0.098), side * 0.238, 0.824, 0.048, 1, side * 4);
  }
  const merged = mergeGeometries(pieces);
  for (const part of pieces) part.dispose();
  return merged;
}

function walkingMaterial() {
  const material = new T.MeshLambertMaterial({ color: 0xffffff });
  material.customProgramCacheKey = () => "uo-instanced-pedestrians-v1";
  material.onBeforeCompile = (shader) => {
    shader.vertexShader =
      `
    attribute vec2 wardrobe;
    attribute vec4 stride;
    attribute vec3 skin;
    attribute vec3 hair;
    attribute vec3 trousers;
    attribute vec3 pack;
    void swing(inout vec3 p, inout vec3 n, float pivot,float angle) {
      float c=cos(angle),s=sin(angle);
      mat2 turn=mat2(c,s,-s,c);
      p.yz=turn*(p.yz-vec2(pivot,0.))+vec2(pivot,0.);
      n.yz=turn*n.yz;
    }
  ` +
      shader.vertexShader
        .replace(
          "#include <color_vertex>",
          `
    #include <color_vertex>
    float zone=wardrobe.x;
    if(zone==1.)vColor.rgb=skin;
    if(zone==2.)vColor.rgb=trousers;
    if(zone==3.)vColor.rgb=hair;
    if(zone==4.)vColor.rgb=pack;
    if(zone==5.)vColor.rgb=pack*.68;
    if(zone==6.)vColor.rgb=vec3(.066,.062,.054);
  `,
        )
        .replace(
          "#include <beginnormal_vertex>",
          `
    #include <beginnormal_vertex>
    vec3 posed=position;
    float side=sign(wardrobe.y), bone=abs(wardrobe.y);
    float phase=stride.x, weight=stride.y, run=stride.z;
    float forward=side*sin(phase), recovery=max(0.,side*cos(phase));
    if(zone>=4.&&zone<=5.&&stride.w<.5)posed=vec3(0.,1.1,0.);
    if(bone>0.&&bone<3.){
      if(bone==2.)swing(posed,objectNormal,.465,(.08+recovery*(.54+.41*run))*weight);
      swing(posed,objectNormal,.885,-forward*(.37+.21*run)*weight);
    }else if(bone>=3.){
      if(bone==4.)swing(posed,objectNormal,1.13,-.15-(.15+.74*run)*weight);
      swing(posed,objectNormal,1.39,forward*(.31+.22*run)*weight);
    }
    posed.y+=weight*(.011-.031*forward*forward);
    if(zone==6.)posed.y=max(.004,posed.y);
  `,
        )
        .replace("#include <begin_vertex>", "vec3 transformed=posed;");
  };
  return material;
}

export function createCrowd(group, camera, mobile, studentFactory) {
  const capacity = mobile ? 96 : 200;
  const geometry = studentGeometry(),
    material = walkingMaterial();
  const batch = new T.InstancedMesh(geometry, material, capacity);
  batch.name = "Students on campus paths";
  batch.instanceMatrix.setUsage(T.DynamicDrawUsage);
  batch.instanceColor = new T.InstancedBufferAttribute(
    new Float32Array(3 * capacity),
    3,
  ).setUsage(T.DynamicDrawUsage);
  for (const key of ["skin", "hair", "trousers", "pack", "stride"]) {
    const size = key === "stride" ? 4 : 3;
    geometry.setAttribute(
      key,
      new T.InstancedBufferAttribute(
        new Float32Array(size * capacity),
        size,
      ).setUsage(T.DynamicDrawUsage),
    );
  }
  batch.frustumCulled = false;
  batch.count = 0;
  batch.visible = false;
  group.add(batch);
  const proxyShape = new T.BoxGeometry(0.49, 1.76, 0.46).translate(0, 0.88, 0);
  const proxyMat = new T.MeshBasicMaterial();
  const frustum = new T.Frustum(),
    matrix = new T.Matrix4(),
    sphere = new T.Sphere(new T.Vector3(), 1.45);
  const detailed = new Map();
  let nextDetail = 0;
  function drop(id) {
    const rig = detailed.get(id);
    if (rig) {
      rig.dispose?.();
      rig.root.removeFromParent();
      detailed.delete(id);
    }
  }
  function create(id, p) {
    // Lightweight raycast target for the developer inspector. It is not
    // inserted in the render tree and shares its geometry and material.
    const root = new T.Mesh(proxyShape, proxyMat);
    root.scale.setScalar(p.heightM / 1.78);
    root.scale.x *= p.bodyWidth;
    const outfit = [
      p.shirtColor,
      p.skinColor,
      p.hairColor,
      p.trouserColor,
      p.bagColor,
    ].map((c) => new T.Color(c));
    return { root, outfit, dispose: () => drop(id) };
  }
  function render(entities, clock, walking) {
    matrix.multiplyMatrices(camera.projectionMatrix, camera.matrixWorldInverse);
    frustum.setFromProjectionMatrix(matrix);
    let count = 0,
      candidate = null,
      best = 14 * 14;
    for (const e of entities.values()) {
      if (!e.outfit) continue;
      const p = e.root.position;
      const dist = p.distanceToSquared(camera.position);
      if (!walking || dist > 21 * 21) drop(e.id);
      const rig = detailed.get(e.id);
      if (rig) {
        rig.root.position.copy(p);
        rig.root.rotation.y = e.body.yaw;
        continue;
      }
      sphere.center.copy(p);
      sphere.center.y += 0.89;
      if (!frustum.intersectsSphere(sphere)) continue;
      if (walking && dist < best) {
        candidate = e;
        best = dist;
      }
      const i = count++,
        [shirt, skin, hair, pants, pack] = e.outfit;
      batch.setMatrixAt(
        i,
        matrix.makeRotationY(e.body.yaw).scale(e.root.scale).setPosition(p),
      );
      batch.setColorAt(i, shirt);
      const a = geometry.attributes;
      a.skin.setXYZ(i, skin.r, skin.g, skin.b);
      a.hair.setXYZ(i, hair.r, hair.g, hair.b);
      a.trousers.setXYZ(i, pants.r, pants.g, pants.b);
      a.pack.setXYZ(i, pack.r, pack.g, pack.b);
      a.stride.setXYZW(
        i,
        e.phase,
        e.weight,
        e.properties.gait === "run" ? 1 : 0,
        e.properties.bag === "none" ? 0 : 1,
      );
    }
    batch.count = count;
    batch.visible = count > 0;
    if (count) {
      for (const attr of [
        batch.instanceMatrix,
        batch.instanceColor,
        ...["skin", "hair", "trousers", "pack", "stride"].map(
          (k) => geometry.attributes[k],
        ),
      ]) {
        attr.clearUpdateRanges();
        attr.addUpdateRange(0, count * attr.itemSize);
        attr.needsUpdate = true;
      }
    }
    // Promote at most one nearby person per interval. Keep the same
    // simulation body, route and stride through changes of representation.
    if (candidate && clock >= nextDetail && detailed.size < (mobile ? 1 : 2)) {
      const rig = studentFactory(candidate.properties, { plantFeet: true });
      rig.root.position.copy(candidate.root.position);
      rig.root.rotation.y = candidate.body.yaw;
      rig.root.visible = false;
      group.add(rig.root);
      detailed.set(candidate.id, rig);
      nextDetail = clock + 0.35;
    }
  }
  function animate(e, clock, gait) {
    e.phase = gait.phase;
    const rig = detailed.get(e.id);
    if (rig) {
      rig.root.visible = true;
      rig.animate?.(clock, e.moving, {
        ...gait,
        speed: e.properties.speedMps,
        distanceM: e.distanceMoved,
      });
    }
  }
  return {
    create,
    render,
    animate,
    state: () => ({
      visible: batch.count,
      nearby: detailed.size,
      draws: Number(batch.visible),
    }),
    dispose() {
      for (const id of detailed.keys()) drop(id);
      batch.removeFromParent();
      batch.dispose();
      geometry.dispose();
      material.dispose();
      proxyShape.dispose();
      proxyMat.dispose();
    },
  };
}
