// SPDX-License-Identifier: Apache-2.0
import * as T from "three";
import { mergeGeometries } from "three/addons/utils/BufferGeometryUtils.js";
import sites from "../data/environment-sites.json" with { type: "json" };

// The original posts are part of the scenery GLBs. Only add luminous
// heads there. Add physical poles and small colliders to empty verges.
export function streetSites(groves, clear) {
  const fixtures = sites.fixtures.concat(
    (groves ?? []).flatMap(({ id }) =>
      (sites.courts[id] ?? []).map(([x, n]) => [x, n, 3.84]),
    ),
  );
  const posts = sites.posts.filter(([x, n]) => clear(x, n));
  return {
    fixtures,
    posts,
    boxes: posts.map(([x, n]) => [x - 0.14, n - 0.14, x + 0.14, n + 0.14]),
  };
}

function pole() {
  const parts = [];
  function section(a, b, h, y, color) {
    const g = new T.CylinderGeometry(a, b, h, 7);
    g.translate(0, y, 0);
    const c = new T.Color(color),
      rgb = new Float32Array(g.attributes.position.count * 3);
    for (let j = 0; j < rgb.length; j += 3) c.toArray(rgb, j);
    g.setAttribute("color", new T.BufferAttribute(rgb, 3));
    parts.push(g);
  }
  section(0.16, 0.24, 0.4, 0.05, 0x394c43);
  section(0.075, 0.123, 0.56, 0.53, 0x325247);
  section(0.053, 0.076, 2.53, 2.02, 0x2a473d);
  section(0.146, 0.078, 0.21, 3.31, 0x486056);
  section(0.16, 0.146, 0.06, 3.443, 0xba9457);
  section(0.04, 0.186, 0.109, 3.913, 0x364c43);
  return mergeGeometries(parts);
}
function instances(geometry, material, places, name) {
  const m = new T.InstancedMesh(geometry, material, places.length);
  const matrix = new T.Matrix4();
  places.forEach(([x, y, z], k) =>
    m.setMatrixAt(k, matrix.makeTranslation(x, y, z)),
  );
  m.name = name;
  m.raycast = () => {};
  return m;
}
function glow(centers) {
  const g = new T.BufferGeometry();
  g.setAttribute("position", new T.Float32BufferAttribute(centers.flat(), 3));
  return new T.Points(
    g,
    new T.ShaderMaterial({
      transparent: true,
      depthWrite: false,
      blending: T.AdditiveBlending,
      uniforms: { strength: { value: 0 }, pixels: { value: 1 } },
      vertexShader: `uniform float pixels;varying float fade;
  void main(){
    vec4 eye=modelViewMatrix*vec4(position,1.);
    float d=length(eye.xyz);
    fade=1.-smoothstep(670.,1230.,d);
    eye.xyz-=normalize(eye.xyz)*.39;
    gl_Position=projectionMatrix*eye;
    gl_PointSize=clamp(6.3*pixels/max(1.,-eye.z),10.,148.);
  }`,
      fragmentShader: `uniform float strength;varying float fade;
    void main(){
      float d=length(gl_PointCoord-.5)*2.;
      float a=(1.-smoothstep(.05,1.,d))*(.72*exp(-5.*d)+.13)+.7*exp(-65.*d*d);
      gl_FragColor=vec4(1.,.70,.31,strength*fade*a);
    }`,
    }),
  );
}
function lightPools(bases, ground) {
  const vertices = [],
    uv = [],
    idx = [];
  // Drape a radial fan with a second ring. Depth testing lets buildings,
  // trees, walkers and street furniture occlude these low-cost light pools.
  for (const [x, y, z] of bases) {
    const center = vertices.length / 3;
    vertices.push(x, y + 0.15, z);
    uv.push(0, 0);
    for (const f of [0.45, 1])
      for (let i = 0; i < 12; i++) {
        const a = (i * Math.PI) / 6,
          u = Math.cos(a) * f,
          v = Math.sin(a) * f,
          e = x + u * 5.9,
          s = z + v * 5.9;
        vertices.push(e, ground(e, s) + 0.165, s);
        uv.push(u, v);
      }
    for (let i = 0; i < 12; i++) {
      const a = center + i + 1,
        b = center + ((i + 1) % 12) + 1;
      idx.push(center, b, a, a, b, b + 12, a, b + 12, a + 12);
    }
  }
  const g = new T.BufferGeometry();
  g.setAttribute("position", new T.Float32BufferAttribute(vertices, 3));
  g.setAttribute("uv", new T.Float32BufferAttribute(uv, 2));
  g.setIndex(idx);
  const mesh = new T.Mesh(
    g,
    new T.ShaderMaterial({
      transparent: true,
      depthWrite: false,
      blending: T.AdditiveBlending,
      uniforms: { strength: { value: 0 } },
      vertexShader: `varying vec2 disc;
   void main(){disc=uv;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}`,
      fragmentShader: `varying vec2 disc;uniform float strength;
   void main(){float r=length(disc);
    float a=(1.-smoothstep(.0,1.,r))*.34+exp(-10.*r*r)*.09;
    gl_FragColor=vec4(1.,.692,.265,strength*a);}`,
    }),
  );
  mesh.raycast = () => {};
  mesh.name = "Lamp pools";
  return mesh;
}

export function installStreetLights(scene, sites, ground, footing) {
  const bases = [],
    heads = [];
  for (const [e, n, h] of sites.fixtures) {
    const y = footing(e, -n);
    bases.push([e, y, -n]);
    heads.push([e, y + h, -n]);
  }
  const poles = [];
  for (const [e, n] of sites.posts) {
    const y = ground(e, -n) + 0.057;
    poles.push([e, y, -n]);
    heads.push([e, y + 3.66, -n]);
    bases.push([e, y, -n]);
  }
  const posts = instances(
    pole(),
    new T.MeshStandardMaterial({ vertexColors: true, roughness: 0.74 }),
    poles,
    "Campus path lights",
  );
  const lit = new T.MeshBasicMaterial({ color: 0xffe7a2 });
  const bulbs = instances(
    new T.IcosahedronGeometry(0.282, 1),
    lit,
    heads,
    "Lit globes",
  );
  const day = instances(
    new T.IcosahedronGeometry(0.236, 1),
    new T.MeshStandardMaterial({ color: 0xe6debd }),
    heads.slice(sites.fixtures.length),
    "Opal glass",
  );
  const halos = glow(heads),
    pools = lightPools(bases, ground);
  halos.name = "Lamp halos";
  halos.raycast = () => {};
  scene.add(posts, day, bulbs, pools, halos);
  const white = new T.Color(0xfff4ca);
  return {
    count: heads.length,
    added: poles.length,
    update(dark, pixels) {
      day.visible = dark < 0.18;
      bulbs.visible = pools.visible = halos.visible = dark > 0.075;
      lit.color.setHex(0xb8ac82).lerp(white, Math.min(1, dark * 1.7));
      halos.material.uniforms.strength.value = dark;
      halos.material.uniforms.pixels.value = pixels;
      pools.material.uniforms.strength.value = dark;
    },
  };
}
