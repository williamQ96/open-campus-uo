// SPDX-License-Identifier: Apache-2.0
import assert from "node:assert/strict";
import test from "node:test";
import { readFile } from "node:fs/promises";
import { createHash } from "node:crypto";
import { setTimeout as delay } from "node:timers/promises";
import { PerspectiveCamera, Vector3, Box3 } from "three";
import { GLTFLoader } from "three/addons/loaders/GLTFLoader.js";
import sites from "../src/uo-art.json" with { type: "json" };
import {
  createSculptures,
  focusSculpture,
  sculptureBoxes,
} from "../src/uo-art.js";
import { createSceneryStream } from "../src/scenery-blocks.js";
import { segmentHitsBoxes } from "../src/collision-supplement.js";

const bytes = (url) =>
  readFile(new URL("../public/scene/" + url, import.meta.url));
test("campus sculpture tiles match their pins, world anchors, support elevations and LOD budgets", async () => {
  const loader = new GLTFLoader();
  assert.equal(new Set(sites.map((s) => s.id)).size, 16);
  for (const { id, e, n, ground, top, base, detail, mount } of sites) {
    assert.equal(
      segmentHitsBoxes([e, n], [e, n], sculptureBoxes, 0.42),
      mount !== "roof",
    );
    assert.ok(detail.faces > base.faces && base.faces <= 2200);
    for (const block of [base, detail]) {
      const data = await bytes(block.url);
      assert.equal(data.length, block.bytes);
      assert.ok(data.length <= 265000);
      assert.equal(
        createHash("sha256").update(data).digest("hex"),
        block.sha256,
      );
      const { scene } = await loader.parseAsync(
        data.buffer.slice(data.byteOffset, data.byteOffset + data.byteLength),
        "",
      );
      const [mesh] = scene.children;
      assert.equal(scene.children.length, 1);
      assert.equal(mesh.userData.asset_id, "UO-ART-" + id);
      assert.equal(mesh.geometry.index.count, block.faces * 3);
      const b = new Box3().setFromObject(mesh);
      assert.deepEqual([...b.min, ...b.max], block.bounds);
      assert.ok(b.min.x <= e && b.max.x >= e && b.min.z <= -n && b.max.z >= -n);
      assert.ok(
        Math.abs(b.max.y - top) < 0.015 &&
          b.min.y <= ground + 0.01 &&
          b.min.y > ground - 0.14,
      );
      assert.deepEqual(
        [block.x, block.z],
        [Math.floor(e / 120), Math.floor(-n / 120)],
      );
    }
  }
});
function cameraAtSite() {
  const camera = new PerspectiveCamera(50, 1, 0.1, 3000),
    target = new Vector3();
  const orbit = {
    target,
    update() {
      camera.lookAt(target);
      camera.updateMatrixWorld();
    },
  };
  assert.ok(focusSculpture("038", camera, orbit));
  assert.equal(focusSculpture("bad", camera, orbit), false);
  return { camera, target, orbit };
}
test("art LOD follows quality, has hysteresis, caches upgrades and hides distant pieces", () => {
  const { camera, target, orbit } = cameraAtSite(),
    art = createSculptures(camera);
  const base = {},
    detail = {};
  art.install(
    art.blocks.find((b) => b.sculpture === "038" && b.tier === "base"),
    base,
  );
  const sample = (z, quality) => {
    camera.position.copy(target);
    camera.position.z += z;
    orbit.update();
    return art.update(quality, true);
  };
  assert.equal(sample(70, "smooth"), undefined);
  assert.equal(sample(70, "balanced"), undefined);
  const request = sample(70, "fine");
  assert.equal(request.sculpture, "038");
  assert.equal(sample(12, "fine"), undefined);
  assert.ok(base.visible);
  art.install(request, detail);
  for (const [z, q, value] of [
    [70, "fine", true],
    [100, "fine", true],
    [110, "fine", false],
    [40, "balanced", true],
    [40, "smooth", false],
    [18, "smooth", true],
  ]) {
    assert.equal(sample(z, q), undefined);
    assert.equal(detail.visible, value);
    assert.equal(base.visible, !value);
  }
  sample(500, "fine");
  assert.ok(!base.visible && !detail.visible);
});
test("blocked detail retries once, preserves the installed model and completes other cells after a pan", async (t) => {
  const { camera, orbit } = cameraAtSite(),
    sculptures = createSculptures(camera);
  const calls = [],
    base = "https://example.invalid/",
    mounted = [];
  let complete = 0;
  t.mock.method(console, "warn", () => {});
  t.mock.method(globalThis, "fetch", async (url) => {
    calls.push(url);
    if (url.includes("038-detail")) {
      focusSculpture("071", camera, orbit);
      return new Response(null, { status: 503 });
    }
    return new Response(await bytes(url.slice(base.length)));
  });
  const stream = createSceneryStream({
    base,
    camera,
    sculptures,
    quality: () => "smooth",
    catalog: { blocks: [] },
    add: (meshes, p, url) => mounted.push(url),
    onComplete: () => complete++,
  });
  for (let i = 0; i < 240; i++) {
    stream.update(i * 17, false);
    assert.ok(stream.state().inFlight + stream.state().buffered <= 3);
    if (
      complete &&
      sculptures.state().failed.length &&
      mounted.some((s) => s.includes("071-detail"))
    )
      break;
    await delay(3);
  }
  assert.equal(complete, 1);
  assert.equal(calls.filter((url) => url.includes("038-detail")).length, 2);
  assert.equal(mounted.filter((u) => u.includes("-base")).length, sites.length);
  assert.equal(sculptures.state().failed.length, 1);
  assert.ok(mounted.some((s) => s.includes("071-detail")));
  focusSculpture("038", camera, orbit);
  stream.update(5000, true);
  assert.equal(
    sculptures.state().sites.find((s) => s.id === "038").visible,
    "base",
  );
});

test("Pegasus bears on the library peak and adds no pedestrian barrier below", async () => {
  const { western_pavilion: pavilion } = JSON.parse(
    await readFile(
      new URL(
        "../../../data/metadata/knight-library-exterior.json",
        import.meta.url,
      ),
      "utf8",
    ),
  );
  const vane = sites.find((s) => s.id === "045");
  assert.equal(vane.mount, "roof");
  assert.deepEqual([vane.e, vane.n], pavilion.center_enu_m);
  assert.equal(vane.ground, pavilion.peak_z_m);
  assert.deepEqual(vane.boxes, []);
});
