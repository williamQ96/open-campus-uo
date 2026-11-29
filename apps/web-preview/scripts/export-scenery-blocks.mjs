// SPDX-License-Identifier: Apache-2.0
// Export camera-streamed scenery from the assembled, source-pinned viewer.
import { chromium } from "@playwright/test";
import { createHash } from "node:crypto";
import fs from "node:fs";
import path from "node:path";

const [output, site = "http://127.0.0.1:4194/"] = process.argv.slice(2);
if (!output || fs.existsSync(output))
  throw Error(
    "Usage: node scripts/export-scenery-blocks.mjs <new-directory> [dev-url]",
  );
const origin = new URL(site);
const moduleUrl = new URL("src/presentation.js", origin).href;
const response = await fetch(moduleUrl);
if (!response.ok) throw Error("Start the Vite development server first.");
const source = await response.text();
const lines = source.split("\n");
const lineNumber = lines.findIndex((line) =>
  line.includes("...createPresentation("),
);
if (lineNumber < 0)
  throw Error("Could not find the scenery assembly checkpoint.");
const sha = (bytes) => createHash("sha256").update(bytes).digest("hex");
const config = JSON.parse(
  fs.readFileSync("public/scene/presentation.json", "utf8"),
);
delete config.scenery_blocks;
const manifest = JSON.parse(
  fs.readFileSync("public/scene/manifest.json", "utf8"),
);
const pavingPin = config.paving_corridors_l2;
const pavingBytes = fs.readFileSync("public/scene/" + pavingPin.url);
if (sha(pavingBytes) !== pavingPin.sha256)
  throw Error("Paving recipe pin differs.");
const oakClip = JSON.parse(pavingBytes).quad_oaks.pilot_tree_clip.refined;
const browser = await chromium.launch({
  channel: "chrome",
  args: ["--use-angle=swiftshader", "--enable-unsafe-swiftshader"],
});
try {
  const page = await browser.newPage({ viewport: { width: 820, height: 540 } });
  const network = await page.context().newCDPSession(page);
  await network.send("Debugger.enable");
  await network.send("Debugger.setBreakpointByUrl", {
    urlRegex: "^" + RegExp.escape(moduleUrl) + "(?:[?].*)?$",
    lineNumber,
  });
  const capture = new Promise((resolve, reject) =>
    network.once("Debugger.paused", async ({ callFrames }) => {
      try {
        const result = await network.send("Debugger.evaluateOnCallFrame", {
          callFrameId: callFrames[0].callFrameId,
          expression: `(() => {
            const root = gltf.scene;
            root.updateMatrixWorld(true);
            const meshes = [
              ...["pilot-trees-wood", "pilot-trees-foliage", "context-trees-rebuilt",
                  "understory-rebuilt", "understory-planting-beds", "understory_2"]
                .map(name => root.getObjectByName(name)),
              ...(root.getObjectByName("pilot-furnishings-l2")?.children ?? []),
            ];
            if (meshes.length !== 9 || meshes.some(mesh => !mesh?.isMesh || !mesh.visible))
              throw Error("Expected nine visible environment source meshes.");
            window.__sceneryExport = {
              layers: meshes.map(source => {
                const mesh = source.clone(false);
                mesh.geometry = source.geometry.clone();
                return { mesh, material: source.material };
              }),
              fordArena: Boolean(exteriorReview),
              installedReviews: installedReviews.map(review => review.descriptorSha).sort(),
              counts: {
                registered: registeredPilotTrees, clearanceOmitted: omittedPilotTreeClearance,
                pilot: pilotTrees.visible, pilotSha: pilotTrees.sha256, omitted: pilotTrees.omitted, context: refinedContextTrees,
                understory: refinedUnderstory, furnishings: furnishingBoxes.length,
              },
            };
            return true;
          })()`,
          returnByValue: true,
        });
        if (result.result.value !== true)
          throw Error(result.result.description ?? "Scenery capture failed.");
        resolve();
      } catch (error) {
        reject(error);
      } finally {
        await network.send("Debugger.resume");
      }
    }),
  );
  capture.catch(() => {});
  const url = new URL(site);
  url.searchParams.set("exterior-review", "scenery-export");
  await page.goto(url.href, { waitUntil: "commit" });
  await page.waitForFunction(() => window.__campus?.getState().ready, null, {
    timeout: 180000,
  });
  if (!(await page.evaluate(() => Boolean(window.__sceneryExport))))
    throw Error("The browser did not reach the scenery checkpoint.");
  await capture;

  const data = await page.evaluate(async (oakClip) => {
    const T = await import("/node_modules/three/build/three.module.js");
    const { GLTFExporter } =
      await import("/node_modules/three/examples/jsm/exporters/GLTFExporter.js");
    const { layers, installedReviews, counts, fordArena } =
      window.__sceneryExport;
    const cells = new Map();
    const size = 120;
    const facesPerPart = 2200;
    const point = new T.Vector3();
    const normal = new T.Vector3();
    const normalMatrix = new T.Matrix3();
    let sourceFaces = 0;
    let oakFaces = 0;
    for (const [layer, { mesh, material }] of layers.entries()) {
      const g = mesh.geometry;
      if (
        Array.isArray(material) ||
        material.map ||
        mesh.isInstancedMesh ||
        g.groups.length
      )
        throw Error("Unsupported scenery material or geometry: " + mesh.name);
      const position = g.getAttribute("position");
      const end = Math.min(
        g.index?.count ?? position.count,
        g.drawRange.start + g.drawRange.count,
      );
      if (end <= g.drawRange.start || (end - g.drawRange.start) % 3)
        throw Error("Empty or invalid captured scenery mesh: " + mesh.name);
      const vertex = (i) => g.index?.getX(i) ?? i;
      const clip = oakClip[mesh.name];
      const removed = clip && new Uint8Array(position.count);
      if (clip) {
        if (clip.vertices !== position.count)
          throw Error("Paving canopy source changed.");
        for (const [from, to] of clip.ranges) removed.fill(1, from, to);
      }
      let clipped = 0;
      for (let i = g.drawRange.start; i < end; i += 3) {
        const corners = [vertex(i), vertex(i + 1), vertex(i + 2)];
        let x = 0,
          z = 0;
        for (const id of corners) {
          point
            .fromBufferAttribute(position, id)
            .applyMatrix4(mesh.matrixWorld);
          x += point.x;
          z += point.z;
        }
        x = Math.floor(x / (size * 3));
        z = Math.floor(z / (size * 3));
        const key = x + "," + z;
        if (!cells.has(key)) cells.set(key, { x, z, triangles: [] });
        const replacedByOaks = Boolean(removed?.[corners[0]]);
        if (replacedByOaks) {
          if (!corners.every((id) => removed[id]))
            throw Error("A paving clip crosses a triangle.");
          clipped++;
        }
        cells.get(key).triangles.push({ layer, corners, replacedByOaks });
        sourceFaces++;
      }
      if (clip && clipped * 3 !== clip.removed_indices)
        throw Error("Paving clip index count differs: " + mesh.name);
      oakFaces += clipped;
    }

    function compact(layer, corners, replacedByOaks) {
      const { mesh, material } = layers[layer];
      const original = mesh.geometry;
      const ids = new Map();
      const indices = corners.map((id) => {
        if (!ids.has(id)) ids.set(id, ids.size);
        return ids.get(id);
      });
      const geometry = new T.BufferGeometry();
      normalMatrix.getNormalMatrix(mesh.matrixWorld);
      for (const [name, attr] of Object.entries(original.attributes)) {
        if (!["position", "normal", "color", "uv", "uv1"].includes(name))
          throw Error("Unexpected scenery attribute: " + name);
        const values = new Float32Array(ids.size * attr.itemSize);
        for (const [id, local] of ids) {
          const start = local * attr.itemSize;
          if (name === "position") {
            point
              .fromBufferAttribute(attr, id)
              .applyMatrix4(mesh.matrixWorld)
              .toArray(values, start);
          } else if (name === "normal") {
            normal
              .fromBufferAttribute(attr, id)
              .applyNormalMatrix(normalMatrix)
              .toArray(values, start);
          } else {
            for (let j = 0; j < attr.itemSize; j++)
              values[start + j] = attr.getComponent(id, j);
          }
        }
        geometry.setAttribute(
          name,
          new T.BufferAttribute(values, attr.itemSize),
        );
      }
      geometry.setIndex(indices);
      const piece = new T.Mesh(geometry, material);
      piece.name = mesh.name;
      piece.userData = {
        ...(replacedByOaks && { scenery_replaced_by_oaks: true }),
        asset_kind:
          mesh.userData.asset_kind ??
          (layer >= 6 ? "landscape-detail" : "vegetation"),
        ...(mesh.userData.context_haze_weight !== undefined
          ? { context_haze_weight: mesh.userData.context_haze_weight }
          : {}),
      };
      return piece;
    }

    const blocks = [];
    const writer = new GLTFExporter();
    for (const { x, z, triangles } of [...cells.values()].sort(
      (a, b) => a.x - b.x || a.z - b.z,
    )) {
      for (let start = 0; start < triangles.length; start += facesPerPart) {
        const part = start / facesPerPart;
        const byLayer = new Map();
        const group = new T.Group();
        const selected = triangles.slice(start, start + facesPerPart);
        for (const { layer, corners, replacedByOaks } of selected) {
          const key = layer * 2 + Number(replacedByOaks);
          if (!byLayer.has(key)) byLayer.set(key, []);
          byLayer.get(key).push(...corners);
        }
        for (const [key, corners] of byLayer)
          group.add(compact(Math.floor(key / 2), corners, key % 2 === 1));
        const bounds = new T.Box3().setFromObject(group);
        const raw = await writer.parseAsync(group, { binary: true });
        const encoded = new Uint8Array(raw).toBase64();
        blocks.push({
          x,
          z,
          part,
          faces: selected.length,
          bounds: [...bounds.min, ...bounds.max],
          encoded,
        });
      }
    }
    if (
      sourceFaces < 120_000 ||
      blocks.reduce((n, b) => n + b.faces, 0) !== sourceFaces
    )
      throw Error("Scenery export lost triangles.");
    return {
      size,
      sourceFaces,
      oakFaces,
      installedReviews,
      counts,
      fordArena,
      blocks,
    };
  }, oakClip);
  fs.mkdirSync(output, { recursive: true });
  const blocks = data.blocks.map(({ encoded, ...entry }) => {
    const url =
      "scenery-blocks/" + [entry.x, entry.z, entry.part].join("_") + ".glb";
    const bytes = Buffer.from(encoded, "base64");
    if (bytes.length > 265_000)
      throw Error("Scenery block exceeds byte budget: " + url);
    fs.writeFileSync(path.join(output, path.basename(url)), bytes);
    return { ...entry, url, sha256: sha(bytes), bytes: bytes.length };
  });
  const descriptor = {
    version: 1,
    block_size_m: data.size,
    source_faces: data.sourceFaces,
    paving_replaced_faces: data.oakFaces,
    presentation_sha256: sha(JSON.stringify(config)),
    base_model_sha256: manifest.model.sha256,
    reviews: data.installedReviews,
    ford_arena: data.fordArena,
    counts: data.counts,
    blocks,
  };
  const bytes = JSON.stringify(descriptor, null, 2) + "\n";
  fs.writeFileSync(path.join(output, "blocks.json"), bytes, "utf8");
  console.log(
    JSON.stringify(
      {
        blocks: blocks.length,
        cells: new Set(blocks.map(({ x, z }) => x + "," + z)).size,
        faces: data.sourceFaces,
        bytes: blocks.reduce((n, b) => n + b.bytes, 0),
        maxBytes: Math.max(...blocks.map((b) => b.bytes)),
        descriptorSha256: sha(bytes),
        counts: data.counts,
      },
      null,
      2,
    ),
  );
} finally {
  await browser.close();
}
