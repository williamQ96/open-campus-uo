// SPDX-License-Identifier: Apache-2.0
import * as T from "three";
import { randomSource } from "./npc-templates.js";
import sites from "../data/environment-sites.json" with { type: "json" };

function particles(positions, seed, vert, frag, uniforms) {
  const g = new T.BufferGeometry();
  g.setAttribute("position", new T.Float32BufferAttribute(positions, 3));
  g.setAttribute("seed", new T.Float32BufferAttribute(seed, 1));
  const m = new T.ShaderMaterial({
    uniforms,
    vertexShader: vert,
    fragmentShader: frag,
    transparent: true,
    depthWrite: false,
  });
  const layer = new T.Points(g, m);
  layer.frustumCulled = false;
  layer.raycast = () => {};
  return layer;
}

function meadow(sample, uniforms) {
  const rng = randomSource(741),
    v = [],
    h = [],
    stem = [];
  for (const [e, n] of sites.meadows) {
    const family = Math.floor(rng() * 4);
    for (let i = 0; i < 36; i++) {
      const a = rng() * Math.PI * 2,
        r = Math.sqrt(rng()) * 2.48;
      const x = e + r * Math.cos(a),
        z = -n + r * Math.sin(a) * 0.67;
      const y = sample(x, z),
        top = y + 0.19 + rng() * 0.24;
      v.push(x, top, z);
      stem.push(x + 0.035, y, z, x, top, z);
      h.push(((i % 6 === 0 ? (family + 1) % 4 : family) + rng()) * 0.25);
    }
  }
  const petals = particles(
    v,
    h,
    `
  uniform float pixels;attribute float seed;varying float kind;
  void main(){
    vec4 eye=modelViewMatrix*vec4(position,1.);
    gl_Position=projectionMatrix*eye;
    gl_PointSize=clamp((.248+.125*fract(seed*13.))*pixels/max(.5,-eye.z),3.55,44.);
    kind=seed;
  }`,
    `
  uniform float night;varying float kind;
  void main(){
    vec2 q=gl_PointCoord*2.-1.;
    float r=length(q);
    float edge=.77+.20*cos(5.*atan(q.y,q.x)+31.*kind);
    if(r>edge)discard;
    vec3 color=kind<.25?vec3(1.,.94,.83):kind<.5?vec3(1.,.716,.115):kind<.75?vec3(.97,.446,.54):vec3(.492,.384,.937);
    color=mix(vec3(.96,.52,.07),color,smoothstep(.23,.33,r));
    gl_FragColor=vec4(color*(1.-.61*night),.98);
  }`,
    uniforms,
  );
  const g = new T.BufferGeometry();
  g.setAttribute("position", new T.Float32BufferAttribute(stem, 3));
  const stems = new T.LineSegments(
    g,
    new T.LineBasicMaterial({ color: 0x598042 }),
  );
  stems.raycast = () => {};
  const flowers = new T.Group();
  flowers.name = "Spring wildflowers";
  flowers.add(stems, petals);
  return flowers;
}

function flurries(uniforms) {
  const rng = randomSource(490),
    v = [],
    h = [];
  for (let i = 0; i < 6500; i++) {
    v.push(rng(), rng(), rng());
    h.push(rng());
  }
  // Wrap a world-aligned volume around the camera. Snow travels down
  // in world space, keeping its direction when looking across the quad.
  const snow = particles(
    v,
    h,
    `
  uniform float seconds,pixels,radius;
  attribute float seed;
  varying float alpha;
  void main(){
    float boxSize=radius*2.;
    vec3 speed=vec3(.018+seed*.009,-.046-.04*seed,.009);
    vec3 drift=speed*seconds+vec3(.008*sin(seed*53.+seconds*1.3),0.,.012*cos(seed*12.+seconds*.68));
    vec3 offset=(fract(position+drift-cameraPosition/boxSize)-.5)*boxSize;
    vec3 eye=mat3(viewMatrix)*offset;
    float d=length(eye)/radius;
    alpha=(1.-smoothstep(.69,1.,d))*smoothstep(.024,.14,d)*(.56+seed*.4);
    gl_Position=projectionMatrix*vec4(eye,1.);
    gl_PointSize=clamp((.0022+seed*.00136)*pixels/max(.18,d),1.95,6.);
  }`,
    `varying float alpha;
  void main(){
    float r=length(gl_PointCoord*2.-1.);
    gl_FragColor=vec4(.967,.987,1.,alpha*(1.-smoothstep(.36,1.,r)));
  }`,
    uniforms,
  );
  snow.name = "Winter flurries";
  return snow;
}

function sunbeams(uniforms) {
  // Perspective shafts through the air in front of the camera. The
  // projected sun determines the slope and the depth buffer hides the
  // lower rays behind nearby buildings. No full-scene post-processing.
  const g = new T.PlaneGeometry(2, 2);
  const m = new T.ShaderMaterial({
    uniforms,
    transparent: true,
    blending: T.AdditiveBlending,
    depthWrite: false,
    vertexShader: `varying vec3 vScreen; varying float slope; uniform float radius;
    void main(){

     vec3 sun=mat3(viewMatrix)*normalize(vec3(-220.,420.,-180.));
     slope=.47+sun.x*.13;
     float d=radius*(.31+.32*uv.y);
     // Keep a straight fan across both triangles of the sloping plane.
     vScreen=vec3(uv*d,d);
     gl_Position=projectionMatrix*vec4(position.x*d/projectionMatrix[0][0],position.y*d/projectionMatrix[1][1],-d,1.);
    }`,
    fragmentShader: `varying vec3 vScreen;varying float slope;uniform float night,seconds;
    float strip(float u,float center,float width){
      float x=(u-center)/width;return exp(-x*x);
    }
    void main(){
      vec2 screen=vScreen.xy/vScreen.z;
      float height=screen.y;
      float u=(screen.x-.23+slope*(height-.57))/(1.26-.58*height)+.23+.017*sin(seconds*.26);
      float beams=strip(u,.32,.095)*.56+strip(u,.36,.017)*.58+strip(u,.51,.029)*.82+
       strip(u,.575,.009)*.63+strip(u,.654,.048)*.68+strip(u,.94,.078)*.26;
      float air=(.17+.83*smoothstep(.024,.96,height))*(1.-night);
      gl_FragColor=vec4(1.,.865,.48,(.034+beams*.32)*air);
    }`,
  });
  const shaft = new T.Mesh(g, m);
  shaft.frustumCulled = false;
  shaft.raycast = () => {};
  shaft.name = "Summer sunlight";
  return shaft;
}

export function createSeasonalEffects(scene, sample) {
  const u = {
    pixels: { value: 1 },
    seconds: { value: 0 },
    radius: { value: 60 },
    night: { value: 0 },
  };
  const layers = new Map();
  let current, previous;
  return {
    update(season, night, camera, pixels, now, reduced, quality) {
      if (season !== current) {
        const old = layers.get(current);
        if (old) old.visible = false;
        current = season;
        if (!layers.has(season)) {
          const layer =
            season === "spring"
              ? meadow(sample, u)
              : season === "winter"
                ? flurries(u)
                : season === "summer"
                  ? sunbeams(u)
                  : null;
          if (layer) {
            layers.set(season, layer);
            scene.add(layer);
          }
        }
        const active = layers.get(season);
        if (active) active.visible = true;
      }
      if (!reduced && previous !== undefined)
        u.seconds.value += Math.max(0, Math.min(100, now - previous)) * 0.001;
      previous = now;
      u.pixels.value = pixels;
      u.night.value = night;
      // Limit overhead snow to a layer in front of the visible ground.
      u.radius.value = Math.max(27, Math.min(260, camera.position.y * 0.88));
      if (season === "winter")
        layers
          .get(season)
          .geometry.setDrawRange(0, quality === "smooth" ? 3800 : 6500);
      if (season === "spring")
        layers.get(season).children[0].visible = camera.position.y < 105;
    },
    state: () => ({
      season: current,
      flowers: current === "spring" ? sites.meadows.length * 36 : 0,
      snow:
        current === "winter" ? layers.get(current).geometry.drawRange.count : 0,
      beams: current === "summer" && u.night.value < 1,
    }),
  };
}
