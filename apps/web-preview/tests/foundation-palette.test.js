// SPDX-License-Identifier: Apache-2.0
import assert from "node:assert/strict";
import { readFile } from "node:fs/promises";
import test from "node:test";
import { GLTFLoader } from "three/addons/loaders/GLTFLoader.js";
import { styleFoundation } from "../src/foundation-lawn-corrections.js";
import spec from "../data/foundation-lawn-corrections.json" with { type: "json" };

for (const [file, expectedWater] of [
  ["landcover-l2/ground.glb", 12419],
  ["landcover.glb", 12453],
]) {
  test(`${file} cleans the full grid, including the fog zone, without repainting water or other layers`, async () => {
    const bytes = await readFile(
      new URL("../public/scene/" + file, import.meta.url),
    );
    const { scene } = await new GLTFLoader().parseAsync(
      bytes.buffer.slice(bytes.byteOffset, bytes.byteOffset + bytes.length),
      "",
    );
    const ground = scene.getObjectByProperty("isMesh", true);
    const { color, position } = ground.geometry.attributes;
    const old = color.clone();
    const coordinates = position.array.slice();
    const paving = ground.clone();
    paving.userData.surface_layer = "paving";
    styleFoundation(paving);
    assert.deepEqual(color.array, old.array);

    scene.traverse(styleFoundation);
    assert.deepEqual(position.array, coordinates);
    const [west, south, east, north] =
      spec.universityDistrictParking.boundsEnuM;
    let water = 0,
      parking = 0;
    for (let i = 0; i < position.count; i++) {
      const x = position.getX(i),
        n = -position.getZ(i);
      if (old.getZ(i) - old.getX(i) > 0.1) {
        water++;
        assert.equal(color.getX(i), old.getX(i));
        assert.equal(color.getY(i), old.getY(i));
        assert.equal(color.getZ(i), old.getZ(i));
      } else if (x >= west && x <= east && n >= south && n <= north) {
        parking++;
        assert.ok(Math.abs(color.getY(i) - color.getX(i)) < 0.02);
      } else {
        assert.ok(color.getY(i) > 0.44 && color.getY(i) < 0.52);
        assert.ok(color.getY(i) - color.getX(i) > 0.13);
        assert.ok(color.getX(i) - color.getZ(i) > 0.1);
      }
      if (color.itemSize === 4) assert.equal(color.getW(i), old.getW(i));
    }
    assert.equal(water, expectedWater);
    assert.ok(parking > 0);
  });
}
