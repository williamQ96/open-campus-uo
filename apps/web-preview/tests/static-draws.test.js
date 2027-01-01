import { test } from "node:test";
import assert from "node:assert/strict";
import * as T from "three";
import { createStaticDraws } from "../src/static-draws.js";

function mesh() {
  const m = new T.MeshToonMaterial({ vertexColors: true });
  m.customProgramCacheKey = () =>
    "onBeforeCompile() {}|spatial-context-haze-v4|7|dynamic";
  const g = new T.BoxGeometry();
  g.setAttribute(
    "color",
    new T.Float32BufferAttribute(
      new Float32Array(g.attributes.position.count * 3).fill(1),
      3,
    ),
  );
  const obj = new T.Mesh(g, m);
  obj.userData.asset_kind = "building";
  return obj;
}
test("static draws retain source raycasts and isolate selected, wireframe and non-toon meshes", () => {
  const root = new T.Group(),
    a = mesh(),
    b = mesh();
  root.add(a, b);
  a.material.emissive.setHex(0x223311);
  const grouped = createStaticDraws(root);
  grouped.update(true, false);
  const batch = root.children.find((x) => x.isBatchedMesh);
  assert.equal(grouped.state().meshes, 2);
  assert.equal(batch.getVisibleAt(0), false);
  assert.equal(a.material.visible, true);
  assert.equal(b.material.visible, false);
  assert.ok(
    new T.Raycaster(
      new T.Vector3(0, 0, 2),
      new T.Vector3(0, 0, -1),
    ).intersectObject(b).length > 0,
  );
  a.material.emissive.setHex(0);
  grouped.update(true, false);
  assert.equal(batch.getVisibleAt(0), true);
  for (const flags of [
    [true, true],
    [false, false],
  ]) {
    grouped.update(...flags);
    assert.equal(batch.visible, false);
    assert.equal(b.material.visible, true);
    grouped.update(true, false);
    assert.equal(batch.visible, true);
    assert.equal(b.material.visible, false);
  }
});
test("hidden siblings sharing a material cannot lose visibility to a batch", () => {
  const root = new T.Group(),
    a = mesh(),
    b = mesh(),
    hidden = a.clone();
  hidden.visible = false;
  root.add(a, b, hidden);
  const grouped = createStaticDraws(root);
  grouped.update(true, false);
  assert.equal(grouped.state().meshes, 0);
  assert.equal(hidden.material.visible, true);
});
test("glass, differing fog weights, custom shaders and nonidentity transforms stay separate", () => {
  const root = new T.Group(),
    base = mesh(),
    glass = mesh(),
    fog = mesh(),
    special = mesh(),
    moved = mesh();
  glass.material.transparent = true;
  fog.userData.context_haze_weight = 0.5;
  special.material.userData.surfaceGrain = true;
  moved.position.x = 4;
  root.add(base, glass, fog, special, moved);
  root.updateMatrixWorld(true);
  const grouped = createStaticDraws(root);
  for (let i = 0; i < 5; i++) grouped.update(true, false);
  assert.equal(grouped.state().meshes, 0);
  assert.ok(root.children.every((x) => x.material.visible));
});

test("large site meshes stay independent unless verified detail grew a batchable source", () => {
  const root = new T.Group();
  function panel(source) {
    const object = mesh();
    const geo = object.geometry;
    // Grow the buffers past the single-source threshold while keeping indices valid.
    for (const [key, attr] of Object.entries(geo.attributes)) {
      const a = new Float32Array(66000 * attr.itemSize);
      a.set(attr.array);
      geo.setAttribute(key, new T.BufferAttribute(a, attr.itemSize));
    }
    if (source) geo.userData.finishSourceVertices = source;
    root.add(object);
    return object;
  }
  const enhanced = panel(48000),
    unmarked = panel(),
    tooLarge = panel(60000);
  root.add(mesh());
  const group = createStaticDraws(root);
  group.update(true, false);
  assert.equal(group.state().meshes, 2);
  assert.equal(enhanced.material.visible, false);
  assert.equal(unmarked.material.visible, true);
  assert.equal(tooLarge.material.visible, true);
  group.update(false, false);
  assert.equal(enhanced.material.visible, true);
});
