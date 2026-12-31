import assert from "node:assert/strict";
import test from "node:test";
import * as T from "three";
import { createClassroom } from "../src/classroom.js";
import { finishKit } from "../src/finish-kit.js";
import { installWalkJoints } from "../src/walk-joints.js";
import joints from "../data/walk-joints.json" with { type: "json" };
import kits from "../data/finish-kit.json" with { type: "json" };
import scope from "../data/building-scope.json" with { type: "json" };

test("walk detail only submits nearby supported joints and never picks", () => {
  const scene = new T.Scene(),
    camera = new T.PerspectiveCamera();
  const model = installWalkJoints(scene, camera);
  assert.equal(scene.children.length, 1);
  const [mesh] = scene.children,
    g = mesh.geometry;
  assert.equal(new Set(joints.map((r) => r[0])).size, 836);
  assert.ok(g.attributes.position.count < 65536);
  camera.position.y = 600;
  model.update("fine");
  assert.equal(mesh.visible, false);
  const [, x, z, , , h] = joints[0];
  camera.position.set(x / 1000, h / 1000 + 2, -z / 1000);
  model.update("fine");
  const full = model.state().visible;
  assert.ok(full > 0 && full < joints.length);
  assert.equal(g.drawRange.count, full * 36);
  const hits = [];
  mesh.raycast(null, hits);
  assert.deepEqual(hits, []);
  for (let i = 0; i < g.drawRange.count; i += 3) {
    const points = [0, 1, 2].map((j) =>
      new T.Vector3().fromBufferAttribute(
        g.attributes.position,
        g.index.getX(i + j),
      ),
    );
    assert.ok(new T.Triangle(...points).getNormal(new T.Vector3()).y > 0.9);
  }
  model.update("smooth");
  assert.ok(model.state().visible <= full);
  model.update("smooth", false);
  assert.equal(g.drawRange.count, 0);
  model.update("balanced");
  assert.ok(mesh.visible);
  camera.position.y = 600;
  model.update("balanced");
  assert.equal(mesh.visible, false);
});
test("anonymous trim stays outside the classroom doorway and leaves collision untouched", () => {
  assert.equal(Object.keys(kits).length, 51);
  const plain = createClassroom();
  assert.equal(finishKit("constructor"), null);
  for (const [id, parts] of Object.entries(kits)) {
    assert.ok(!Object.hasOwn(scope.backgroundOnly, id));
    assert.equal(parts.length, 2);
    for (const p of parts)
      if (p) assert.ok(p.length === 4 && p.every(Number.isInteger));
    const room = createClassroom(id);
    assert.deepEqual(room.colliders, plain.colliders);
    assert.equal(room.root.children.length, plain.root.children.length + 1);
    const g = room.root.getObjectByName("Section caps and skirting").geometry;
    const pos = g.attributes.position;
    for (let i = 0; i < pos.count; i++) {
      assert.ok(
        Number.isFinite(pos.getY(i)) && pos.getY(i) >= 0 && pos.getY(i) < 1.06,
      );
      if (pos.getZ(i) > 8.7) assert.ok(Math.abs(pos.getX(i)) > 1.29);
    }
    room.root.traverse((m) => {
      m.geometry?.dispose();
      m.material?.dispose();
    });
  }
});
