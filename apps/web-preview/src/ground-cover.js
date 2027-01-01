// SPDX-License-Identifier: Apache-2.0
import { Texture, NoColorSpace } from "three";
import { readPinnedScene } from "./pinned-scene.js";
import plan from "../data/ground-cover.json" with { type: "json" };

// Bake the same surface into the fast overview. Only detailed meshes sample it live.
// Never recolour an authored plaza, field, amphitheatre, ramp or building.
const atlas = { value: null },
  reveal = { value: 0 };
export function surfaceKind(object) {
  if (object.userData.surface_layer === "foundation") return "foundation";
  if (
    object.name === "campus-lawn-extension" ||
    object.name === "landscape-lawn"
  )
    return "lawn";
  if (
    object.userData.corridor_kind === "road" ||
    object.name === "corridors-road"
  )
    return "road";
  return null;
}

export function applyGroundCover(material, kind) {
  if (!kind) return;
  const before = material.onBeforeCompile,
    key = material.customProgramCacheKey();
  material.customProgramCacheKey = () => key + "|uo-ground-v1-" + kind;
  material.onBeforeCompile = function (program, renderer) {
    before.call(this, program, renderer);
    program.uniforms.uoCover = atlas;
    program.uniforms.uoMix = reveal;
    program.vertexShader =
      "varying vec2 uoEn;\n" +
      program.vertexShader.replace(
        "#include <begin_vertex>",
        "#include <begin_vertex>\nuoEn=(modelMatrix*vec4(position,1.)).xz*vec2(1.,-1.);",
      );
    const road = kind === "road";
    program.fragmentShader =
      "varying vec2 uoEn; uniform sampler2D uoCover;uniform float uoMix;\n" +
      program.fragmentShader.replace(
        "#include <color_fragment>",
        `
    #include <color_fragment>
    if(uoMix>0.){
      vec4 data=texture2D(uoCover,uoEn/2000.+.5);
      float px=clamp(max(fwidth(uoEn.x),fwidth(uoEn.y)),.035,2.);
      // Signed distances in metres. The blue channel distinguishes planted areas and parking.
      vec2 edge=(data.rg*255.-128.)/45.;
      float aa=.026+px*.5;
      float drive=smoothstep(-aa,aa,edge.x);
      float path=smoothstep(-aa,aa,edge.y);

      float parcel=data.b;
      vec3 base=diffuseColor.rgb;
      vec3 asphalt=vec3(.120,.136,.142);
      float lot=smoothstep(.80,.94,parcel);
      vec3 paving=mix(asphalt,vec3(.174,.178,.173),lot);
      vec3 concrete=vec3(.514,.483,.391);
      float grit=fract(sin(dot(floor(uoEn*5.4),vec2(23.73,80.91)))*3171.)-.5;
      float detail=1.-smoothstep(.18,1.,px);
      ${
        road
          ? `
          vec3 finish=mix(base,asphalt,.74);

        `
          : `
          // Do not project streets, grass or walks into the Willamette or Millrace.
          float wet=smoothstep(.035,.085,min(base.b,base.g)-base.r);
          float turf=1.-smoothstep(.23,.5,parcel);
          float meadow=1.-smoothstep(.045,.115,abs(parcel-.645));
          float field=1.-smoothstep(.025,.09,abs(parcel-.341));
          float stripes=sin((uoEn.x+.21*uoEn.y)*.93);
          float stripeMix=smoothstep(-.24,.24,stripes)-.5;
          vec3 lawn=base;
          ${
            kind === "foundation"
              ? `
            vec2 gap=abs(uoEn-vec2(-694.5,-84.5))-vec2(50.,25.);
            lawn=mix(lawn,vec3(.333,.482,.212),1.-smoothstep(0.,5.,max(gap.x,gap.y)));
          `
              : ""
          }
          lawn=mix(lawn,vec3(.223,.38,.139),meadow*.62);
          lawn=mix(lawn,vec3(.112,.248,.099),turf*.89);
          lawn=mix(lawn,vec3(.201,.352,.115),field*.85);
          lawn*=1.+stripeMix*(.007+meadow*.038+field*.09)*(1.-smoothstep(.8,3.,px));
          float curb=(1.-smoothstep(.095,.17+aa,abs(edge.x+.04)));
          paving=mix(paving,vec3(.295,.309,.29),1.-smoothstep(0.,.42+aa,edge.x));
          vec3 finish=mix(lawn,paving,drive);
          finish=mix(finish,vec3(.498,.475,.397),curb*.76);
          float lip=1.-smoothstep(.055,.11+aa,abs(edge.y));
          concrete*=1.-.18*lip;
          finish=mix(finish,concrete,path);

        `
      }
      finish*=1.+.062*grit*detail;
      diffuseColor.rgb=mix(base,finish,uoMix${road ? "" : "*(1.-wet)"});
    }
    `,
      );
  };
}

export async function loadCover(base, mobile) {
  const desc = mobile ? plan.mobile : plan.desktop;
  const bytes = await readPinnedScene(base + desc.url, desc.sha256);
  const blob = new Blob([bytes], { type: "image/webp" });
  // Preserve the numerical distance fields when the browser decodes WebP.
  const bitmap = await createImageBitmap(blob, {
    premultiplyAlpha: "none",
    colorSpaceConversion: "none",
    imageOrientation: "flipY",
  });
  if (bitmap.width !== desc.size || bitmap.height !== desc.size) {
    bitmap.close();
    throw Error("Ground extent mismatch");
  }
  const tex = new Texture(bitmap);
  tex.colorSpace = NoColorSpace;
  tex.flipY = false;
  tex.needsUpdate = true;
  atlas.value = tex;
  const start = performance.now();
  function fade(now) {
    reveal.value = Math.min(1, Math.max(0, (now - start) / 480));
    if (reveal.value < 1) requestAnimationFrame(fade);
  }
  requestAnimationFrame(fade);
  return {
    pixels: desc.size,
    parking: plan.parking,
    walks: plan.walks,
    streets: plan.streets,
    planting: plan.planting,
    layout: plan.layout,
    siteBays: plan.siteBays,
  };
}

export function creditGround(base) {
  const link = document.createElement("a");
  link.className = "ground-source";
  link.href = "https://www.openstreetmap.org/copyright";
  link.target = "_blank";
  link.rel = "noopener noreferrer";
  link.textContent = "© OpenStreetMap contributors";
  document.querySelector("#app").append(link);
  const notes = document.createElement("p");
  notes.innerHTML =
    'Ground map © OpenStreetMap contributors, adapted under <a href="https://opendatacommons.org/licenses/odbl/1-0/" target="_blank" rel="noopener">ODbL 1.0</a>. Parking layouts and occupancy are estimates. <a download>Surface data</a> · <a download>Bay data</a>';
  const downloads = notes.querySelectorAll("a[download]");
  downloads[0].href = base + plan.source.url;
  downloads[1].href = base + plan.layout.url;
  document.querySelector("#about-panel").append(notes);
}
