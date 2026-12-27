import { test } from "node:test";
import assert from "node:assert/strict";
import { basementY, straubGround } from "../src/straub-study.js";

test("Straub stairs have continuous support in both directions and can reverse halfway", () => {
  let y = 0;
  for (const [from, to] of [
    [118, 0],
    [0, 23],
    [23, -105],
    [-105, 118],
  ]) {
    const direction = Math.sign(to - from);
    for (let z = from + direction; z !== to + direction; z += direction) {
      const next = straubGround(0, z / 10, y);
      assert.notEqual(next, null);
      assert.ok(Math.abs(next - y) < 0.05);
      assert.ok((next - y) * direction >= 0);
      y = next;
    }
    if (to === -105) assert.equal(y, basementY);
  }
  assert.equal(y, 0);
});
test("the two floors never connect through the rails, the wrong landing or a closed room", () => {
  for (const y of [0, basementY]) {
    assert.equal(straubGround(3, 0, y), y);
    assert.equal(straubGround(2, 0, y), null);
    assert.equal(straubGround(0, 0, y), null);
    assert.equal(straubGround(4.5, 0, y), null);
    assert.equal(straubGround(0, 16, y), null);
    assert.equal(straubGround(9, 8, y), y);
    assert.equal(straubGround(8.75, 6.52, y), null);
  }
  assert.equal(straubGround(0, -4.5, 0), null);
  assert.equal(straubGround(0, 4.5, basementY), null);
  assert.equal(straubGround(0, 4.5, 0), 0);
  assert.equal(straubGround(0, -4.5, basementY), basementY);
});
