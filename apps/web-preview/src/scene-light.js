// SPDX-License-Identifier: Apache-2.0
import { Color } from "three";
import { daylight } from "./daylight.js";

// One set of uniforms for the staged preview, both material modes and the
// eventual static batches. Changing time never rebuilds a building mesh.
const night = { value: 0 },
  autumn = { value: 0 },
  frost = { value: 0 },
  bloom = { value: 0 };
export function addSeasonalMaterial(material, kind, lawn = false) {
  const facade = kind === "building" || kind === "context-building-batch";
  const foliage = kind === "vegetation" || kind === "landscape-vegetation";
  if (!facade && !foliage && !lawn) return;
  const before = material.onBeforeCompile,
    key = material.customProgramCacheKey();
  const name = facade ? "windows" : lawn ? "lawn" : "canopy";
  material.customProgramCacheKey = () => key + "|uo-" + name;
  material.onBeforeCompile = function (shader, renderer) {
    before.call(this, shader, renderer);
    shader.uniforms.uoNight = night;
    shader.uniforms.uoAutumn = autumn;
    shader.uniforms.uoFrost = frost;
    shader.uniforms.uoBloom = bloom;
    if (lawn) {
      shader.fragmentShader =
        "uniform float uoFrost;\n" +
        shader.fragmentShader.replace(
          "#include <color_fragment>",
          `
      #include <color_fragment>
      vec3 grassBase=diffuseColor.rgb;
      float onGrass=smoothstep(.04,.115,grassBase.g-max(grassBase.r,grassBase.b));
      diffuseColor.rgb=mix(grassBase,vec3(.745,.82,.835),onGrass*uoFrost*.4);
    `,
        );
    } else if (facade) {
      // The exterior GLBs combine masonry and glazing in one vertex-colour
      // mesh. Use the cool glass palette only on upright faces. Keep brick,
      // roof planes, frames and vegetation out of the emission term.
      shader.vertexShader =
        "varying float uoWall;\n" +
        shader.vertexShader.replace(
          "#include <begin_vertex>",
          "#include <begin_vertex>\nuoWall=1.0-smoothstep(.12,.42,abs(normal.y));",
        );
      shader.fragmentShader =
        "uniform float uoNight,uoFrost; varying float uoWall;\n" +
        shader.fragmentShader.replace(
          "#include <emissivemap_fragment>",
          `
    #include <emissivemap_fragment>
    if(uoFrost>0.0 && diffuseColor.r>.17)diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.84,.872,.9),(1.-uoWall)*uoFrost*.48);
    if (uoNight > 0.001 && uoWall > 0.01) {
      vec3 tint=diffuseColor.rgb;
      float glass=smoothstep(.019,.046,min(tint.g,tint.b)-tint.r)
        * (1.0-smoothstep(.46,.65,tint.g)) * smoothstep(.038,.09,tint.g);
      float variety=fract(dot(floor(tint*120.0+.5),vec3(.171,.373,.247)));
      vec3 glow=mix(vec3(1.28,.538,.132), vec3(1.1,.796,.44),variety);
      totalEmissiveRadiance+=glow*glass*uoWall*uoNight*(.36+.64*variety);
    }
   `,
        );
    } else {
      shader.fragmentShader =
        "uniform float uoAutumn,uoFrost,uoBloom;\n" +
        shader.fragmentShader.replace(
          "#include <color_fragment>",
          `
    #include <color_fragment>
    if (uoAutumn+uoFrost+uoBloom>0.001) {
      vec3 leaf=diffuseColor.rgb;
      float green=smoothstep(.012,.053,leaf.g-leaf.b)*step(leaf.r*.88,leaf.g);
      float deciduous=green*smoothstep(.095,.148,leaf.r)*smoothstep(.157,.239,leaf.g);
      float blossoming=deciduous*smoothstep(.2,.298,leaf.r);
      leaf=mix(leaf,vec3(.973,.533,.613),uoBloom*blossoming*.59);
      leaf=mix(leaf,vec3(.435,.505,.523),uoFrost*green*.25);
      float t=smoothstep(.09,.34,leaf.g);
      vec3 scarlet=mix(vec3(.25,.022,.016),vec3(.68,.047,.016),t);
      vec3 maple=mix(scarlet, vec3(.94,.32,.027),smoothstep(.205,.45,leaf.r));
      diffuseColor.rgb=mix(leaf,maple,uoAutumn*deciduous);
    }
   `,
        );
    }
  };
}

const nightSky = new Color(0x172944),
  blueHour = new Color(0xd0a397);
const moonlight = new Color(0x9abaff),
  eveningSun = new Color(0xffad6c);
const blueAmbient = new Color(0x9ebaff),
  blueGround = new Color(0x657b9a);
const summerSun = new Color(0xffe2a3),
  snowSky = new Color(0xc4d3df);
export function createLighting(scene, app, { fog, sky, indoor = false } = {}) {
  const ambient = scene.children.find((o) => o.isHemisphereLight);
  const sun = scene.children.find((o) => o.isDirectionalLight);
  const original = {
    sky: scene.background.clone(),
    fog: scene.fog?.color.clone(),
    ambient: ambient.color.clone(),
    ground: ambient.groundColor.clone(),
    sun: sun.color.clone(),
    strength: sun.intensity,
    fill: ambient.intensity,
  };
  let previous, step, season;
  let darkness = 0,
    twilight = 0,
    red = 0;
  return (now, clock, choice, reduced) => {
    const first = previous === undefined;
    const mix =
      first || reduced ? 1 : 1 - Math.exp(-Math.min(120, now - previous) / 126);
    previous = now;
    if (step === clock.minuteOfDay && choice === season) return darkness;
    const target = daylight(clock);
    const ease = (x, y) => (Math.abs(x - y) < 0.004 ? y : x + (y - x) * mix);
    darkness = ease(darkness, target.night);
    twilight = ease(twilight, target.dusk);
    red = ease(red, choice === "fall" ? 1 : 0);
    if (
      darkness === target.night &&
      twilight === target.dusk &&
      red === (choice === "fall" ? 1 : 0)
    ) {
      step = clock.minuteOfDay;
      season = choice;
    } else {
      step = null;
      season = null;
    }
    night.value = darkness;
    autumn.value = red;
    frost.value = Number(choice === "winter");
    bloom.value = Number(choice === "spring");
    const snow = choice === "winter" ? 0.39 * (1 - darkness) : 0;
    const summer = choice === "summer" ? 0.49 * (1 - darkness) : 0;
    scene.background
      .copy(original.sky)
      .lerp(snowSky, snow)
      .lerp(blueHour, twilight * 0.6)
      .lerp(nightSky, darkness);
    if (scene.fog)
      scene.fog.color
        .copy(original.fog)
        .lerp(blueHour, twilight * 0.64)
        .lerp(nightSky, darkness);
    fog?.setNight?.(darkness);
    sky?.setLight(darkness, twilight, snow);
    ambient.color.copy(original.ambient).lerp(blueAmbient, darkness);
    ambient.groundColor.copy(original.ground).lerp(blueGround, darkness);
    ambient.intensity = original.fill * (1 - (indoor ? 0.2 : 0.485) * darkness);
    sun.color
      .copy(original.sun)
      .lerp(summerSun, summer)
      .lerp(eveningSun, twilight)
      .lerp(moonlight, darkness);
    sun.intensity =
      original.strength *
      (1 + summer * 0.3 - 0.36 * twilight - 0.81 * darkness - snow * 0.55);
    app.style.setProperty(
      "--night-veil",
      String(darkness * (indoor ? 0.07 : 0.156)),
    );
    app.classList.toggle("after-dark", darkness >= 0.48);
    return darkness;
  };
}
