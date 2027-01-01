// SPDX-License-Identifier: Apache-2.0
import * as THREE from "three";
import { createHash } from "node:crypto";
// Run against the local Vite dev server, with a hardware-accelerated Chrome.
import { chromium } from "@playwright/test";
import fs from "node:fs";
import { gzipSync } from "node:zlib";
import { MeshoptEncoder } from "meshoptimizer";
import {
  createDefaultContainer,
  write,
} from "three/addons/libs/ktx-parse.module.js";
import { createCampusOverview } from "../src/campus-overview.js";

const site = new URL(process.argv[2] || "http://127.0.0.1:5173/");
if (!["localhost", "127.0.0.1"].includes(site.hostname))
  throw Error("Use local Vite.");
const dir = "public/scene/";
const data = JSON.parse(fs.readFileSync(dir + "campus-overview.json"));
const browser = await chromium.launch({ channel: "chrome" });
let result;
try {
  const page = await browser.newPage();
  page.on("pageerror", console.error);
  await page.addInitScript(() => {
    Date.now = () => Date.parse("2026-07-16T19:00:00Z");
  });
  for (const [file, token, hook] of [
    [
      "campus",
      "window.__campus = {",
      "window.bake={scene,renderer,buildings,outdoorObstacleBoxes,presentation,field,THREE,restoreDraws:()=>staticDraws?.update(false,false)};",
    ],
    [
      "scenery-blocks",
      "ready.push({ block, meshes });",
      "for(const m of meshes)m.bakeBlock=block.url;",
    ],
  ]) {
    await page.route("**/src/" + file + ".js*", async (route) => {
      const response = await route.fetch(),
        source = await response.text();
      if (!source.includes(token))
        throw Error("Missing export checkpoint: " + file);
      await route.fulfill({
        response,
        body: source.replace(token, hook + token),
      });
    });
  }
  await page.goto(site.href);
  await page.waitForFunction(
    () => window.bake && performance.getEntriesByName("campus:complete").length,
    null,
    { timeout: 120000 },
  );
  // Let the full ground mask settle before rendering the flat overview.
  // Keep dynamic parking and its collision bodies out of the baked scene.
  await page.waitForFunction(
    () => window.__campus.getState().groundCover?.painted > 0,
    null,
    { timeout: 30000 },
  );
  await page.waitForTimeout(500);
  result = await page.evaluate(
    (ids) => {
      const {
        scene,
        renderer,
        buildings,
        outdoorObstacleBoxes,
        presentation,
        field,
        THREE: T,
      } = window.bake;
      const state = window.__campus.getState();
      if (
        state.presentation.landcoverLevel !== 2 ||
        state.fallbackBuildingIds.length ||
        state.sceneryBlocks.failed.length ||
        buildings.length !== ids.length ||
        ids.some((id) => !buildings.some((b) => b.id === id))
      )
        throw Error("Incomplete source campus.");
      renderer.setAnimationLoop(null);
      // The bake filters original meshes by layer. A mixed static batch
      // cannot be filtered that way and hides its sources during display.
      window.bake.restoreDraws();
      presentation.contextFog.setEnabled(false);
      const v = new T.Vector3(),
        b = new T.Vector3(),
        c = new T.Vector3(),
        color = new T.Color();
      // Area weighting avoids letting thousands of tiny trim triangles dominate.
      const groups = new Map();
      scene.traverseVisible((m) => {
        if (m.isMesh && m.userData.asset_kind === "building") {
          const id = m.userData.asset_id || m.name;
          if (!groups.has(id)) groups.set(id, []);
          groups.get(id).push(m);
        }
      });
      const colors = ids.map((id) => {
        const walls = new Map(),
          roofs = new Map();
        for (const mesh of groups.get(id) || []) {
          const g = mesh.geometry,
            p = g.attributes.position,
            attr = g.attributes.color;
          const point = (out, i) =>
            out.fromBufferAttribute(p, i).applyMatrix4(mesh.matrixWorld);
          for (let i = 0; i < (g.index?.count ?? p.count); i += 3) {
            const a = g.index ? g.index.getX(i) : i;
            point(v, a);
            point(b, g.index ? g.index.getX(i + 1) : i + 1).sub(v);
            point(c, g.index ? g.index.getX(i + 2) : i + 2).sub(v);
            b.cross(c);
            const area = b.length();
            if (area < 0.5) continue;
            const target =
              Math.abs(b.y) < area * 0.4
                ? walls
                : b.y > area * 0.7
                  ? roofs
                  : null;
            if (!target) continue;
            color.copy(mesh.material.color);
            if (attr && mesh.material.vertexColors)
              color.multiply(new T.Color().fromBufferAttribute(attr, a));
            const key = color.getHex();
            target.set(key, (target.get(key) || 0) + area);
          }
        }
        const top = (map, defaultColor) =>
          [...map].sort((a, b) => b[1] - a[1])[0]?.[0] ?? defaultColor;
        return [top(walls, 0xc5aa90), top(roofs, 0xd8d0c1)];
      });
      // One crown per connected foliage shell. Keep the source block for retirement.
      const trees = {};
      scene.traverseVisible((m) => {
        if (!m.isMesh) return;
        const kind = m.userData.asset_kind;
        if (!["landscape-surface", "corridor"].includes(kind))
          m.visible = false;
        if (
          !["pilot-trees-foliage", "context-trees-rebuilt"].includes(m.name) &&
          kind !== "landscape-vegetation"
        )
          return;
        const g = m.geometry,
          p = g.attributes.position,
          attr = g.attributes.color;
        const parent = Array.from({ length: p.count }, (_, i) => i);
        const find = (i) =>
          parent[i] === i ? i : (parent[i] = find(parent[i]));
        const seen = new Map();
        for (let i = 0; i < p.count; i++) {
          const key = v.fromBufferAttribute(p, i).toArray().join(",");
          if (seen.has(key)) parent[i] = seen.get(key);
          else seen.set(key, i);
        }
        for (let i = 0; i < (g.index?.count ?? p.count); i += 3) {
          const index = (j) => find(g.index ? g.index.getX(i + j) : i + j);
          parent[index(1)] = index(0);
          parent[index(2)] = index(0);
        }
        const boxes = new Map();
        for (let i = 0; i < p.count; i++) {
          const key = find(i);
          if (!boxes.has(key))
            boxes.set(key, { box: new T.Box3(), green: 0, count: 0 });
          const s = boxes.get(key);
          s.box.expandByPoint(
            v.fromBufferAttribute(p, i).applyMatrix4(m.matrixWorld),
          );
          if (attr) color.fromBufferAttribute(attr, i);
          else color.copy(m.material.color);
          if (color.g > color.r * 0.95 && color.g > color.b * 1.1) s.green++;
          s.count++;
        }
        for (const { box, green, count } of boxes.values()) {
          box.getSize(v);
          box.getCenter(c);
          const radius = (v.x + v.z) / 4;
          if (
            green < count * 0.35 ||
            radius < 0.65 ||
            radius > 14 ||
            v.y < 1.6 ||
            v.y > 48
          )
            continue;
          const row = [c.x, c.y, c.z, radius, v.y / 2].map((x) =>
            Math.round(x * 10),
          );
          (trees[m.bakeBlock || "static"] ??= []).push(row);
        }
      });
      const cam = new T.OrthographicCamera(-1000, 1000, 1000, -1000, 1, 2400);
      cam.position.set(0, 1300, 0);
      cam.up.set(0, 0, -1);
      cam.lookAt(0, 0, 0);
      renderer.shadowMap.enabled = false;
      scene.traverseVisible((m) => {
        if (m.isMesh) {
          m.receiveShadow = false;
          m.material.needsUpdate = true;
        }
      });
      renderer.setPixelRatio(1);
      renderer.setSize(2048, 2048, false);
      renderer.render(scene, cam);
      const map = renderer.domElement
        .toDataURL("image/webp", 0.88)
        .split(",")[1];
      const collision = buildings.map(
        ({
          id,
          footprint_enu_m,
          ground_footprints_enu_m,
          footprint_holes_enu_m,
          collision_extra_enu_m,
        }) => ({
          id,
          footprint_enu_m,
          ground_footprints_enu_m,
          footprint_holes_enu_m,
          collision_extra_enu_m,
        }),
      );
      return {
        colors,
        trees,
        map,
        walk: {
          buildings: collision,
          boxes: outdoorObstacleBoxes,
          field: {
            ...field,
            heights_m: Array.from(
              field.heights_m,
              (x) => Math.round(x * 100) / 100,
            ),
          },
        },
      };
    },
    data.buildings.map((b) => b[0]),
  );
} finally {
  await browser.close();
}

if (process.argv.includes("--ground-only")) {
  fs.writeFileSync(
    dir + "campus-ground.webp",
    Buffer.from(result.map, "base64"),
  );
  process.exit(0);
}

// Small shared RGBA8 KTX2 tiles. Compression is on the whole packet, so
// there is no separate transcoder download or per-building texture upload.
function facade(normal) {
  const file = createDefaultContainer();
  Object.assign(file, {
    vkFormat: normal ? 37 : 43,
    pixelWidth: 32,
    pixelHeight: 32,
    levelCount: 1,
  });
  const d = file.dataFormatDescriptor[0];
  d.colorModel = 1;
  d.transferFunction = normal ? 1 : 2;
  d.bytesPlane[0] = 4;
  d.samples = [0, 1, 2, 15].map((channelType, i) => ({
    bitOffset: i * 8,
    bitLength: 7,
    channelType: channelType === 15 && !normal ? 31 : channelType,
    samplePosition: [0, 0, 0, 0],
    sampleLower: 0,
    sampleUpper: 255,
  }));
  const pixels = new Uint8Array(4096);
  for (let y = 0; y < 32; y++)
    for (let x = 0; x < 32; x++) {
      const pane = x >= 6 && x <= 25 && y >= 8 && y <= 24;
      const edge = pane && (x === 6 || x === 25 || y === 8 || y === 24);
      const rgb = normal
        ? [
            x === 6 && pane ? 180 : x === 25 && pane ? 76 : 128,
            y === 8 && pane ? 180 : y === 24 && pane ? 76 : 128,
            edge ? 244 : 255,
          ]
        : edge
          ? [202, 192, 176]
          : pane && x !== 15
            ? [93, 148, 170]
            : y === 0
              ? [215, 211, 202]
              : [255, 255, 255];
      pixels.set([...rgb, 255], (y * 32 + x) * 4);
    }
  file.levels.push({
    levelData: pixels,
    uncompressedByteLength: pixels.length,
  });
  return Buffer.from(write(file)).toString("base64");
}
await MeshoptEncoder.ready;
const overview = createCampusOverview(data);
const geometry = overview.buildings.root.children[0].children.map(
  ({ geometry }) => {
    const pos = geometry.attributes.position,
      words = new Int16Array(pos.count * 4);
    for (let i = 0; i < pos.count; i++) {
      words[4 * i] = Math.round(pos.getX(i) * 20);
      words[4 * i + 1] = Math.round(pos.getY(i) * 100);
      words[4 * i + 2] = Math.round(pos.getZ(i) * 20);
    }
    return [
      pos.count,
      Buffer.from(
        MeshoptEncoder.encodeVertexBuffer(
          new Uint8Array(words.buffer),
          pos.count,
          8,
        ),
      ).toString("base64"),
    ];
  },
);
const lengths = data.buildings.map(([, , , ring]) => {
  const outline = ring.map(([x, y]) => new THREE.Vector2(x, y));
  return [
    3 * THREE.ShapeUtils.triangulateShape(outline, []).length,
    ring.length * 6,
  ];
});
const { colors, trees, map, walk } = result;
if (!Object.keys(trees).some((k) => k.endsWith(".glb")))
  throw Error("Missing scenery blocks.");
const pack = (value) => gzipSync(JSON.stringify(value), { level: 9 });
if (new Set(colors.map((c) => c[0])).size < 100)
  throw Error("Incomplete facade palette.");
const packet = pack({
  data,
  geometry,
  lengths,
  colors,
  trees,
  facade: [facade(false), facade(true)],
});
fs.writeFileSync(dir + "campus-fast.bin", packet);
const snapshot = pack(walk);
fs.writeFileSync(dir + "campus-walk.bin", snapshot);
const sha = (bytes) => createHash("sha256").update(bytes).digest("hex");
fs.writeFileSync(
  "data/fast-campus.json",
  JSON.stringify(
    {
      overview: sha(packet),
      walk: sha(snapshot),
      model: JSON.parse(fs.readFileSync(dir + "manifest.json")).model.sha256,
      catalog: JSON.parse(fs.readFileSync(dir + "presentation.json"))
        .scenery_blocks.sha256,
    },
    null,
    2,
  ) + "\n",
);
fs.writeFileSync(dir + "campus-ground.webp", Buffer.from(map, "base64"));
console.log({
  bytes: packet.length,
  buildings: colors.length,
  trees: Object.values(trees).flat().length,
  blocks: Object.keys(trees).length,
  static: trees.static?.length,
});
