// SPDX-License-Identifier: Apache-2.0
import * as T from "three";
import joints from "../data/walk-joints.json" with { type: "json" };

// Each row is one survey fit in millimetres. East/north endpoints, three
// surface heights and the width of the recess are independent of the camera.
const ranges = { smooth: 15, balanced: 24, fine: 36 };
export function installWalkJoints(scene, camera, fog) {
  const geometry = new T.BufferGeometry();
  const positions = [],
    colors = [],
    centers = [],
    color = new T.Color();
  for (const [
    ,
    east,
    north,
    endEast,
    endNorth,
    h0,
    hm,
    h1,
    width,
    tone,
  ] of joints) {
    const x = endEast - east,
      z = north - endNorth,
      length = Math.hypot(x, z);
    centers.push(
      new T.Vector3(
        (east + endEast) / 2000,
        hm / 1000,
        -(north + endNorth) / 2000,
      ),
    );
    // Two slopes at each joint follow the crown of the path. A narrow
    // limestone lip borders each side of the darker scored centre.
    for (const [offset, lip] of [
      [-width / 2 - 4, true],
      [-width / 2, false],
      [width / 2, false],
      [width / 2 + 4, true],
    ]) {
      const tint = 3 * (tone - 3);
      const base = lip ? [193, 181, 155] : [135, 125, 104];
      color.setRGB(...base.map((v) => (v + tint) / 255), T.SRGBColorSpace);
      for (const [j, h] of [h0, hm, h1].entries()) {
        positions.push(
          (east + (j * x) / 2 - (offset * z) / length) / 1000,
          (h + 4) / 1000,
          (-north + (j * z) / 2 + (offset * x) / length) / 1000,
        );
        colors.push(color.r, color.g, color.b);
      }
    }
  }
  geometry.setAttribute("position", new T.Float32BufferAttribute(positions, 3));
  geometry.setAttribute("color", new T.Float32BufferAttribute(colors, 3));
  const index = new T.BufferAttribute(
    new Uint16Array(36 * joints.length),
    1,
  ).setUsage(T.DynamicDrawUsage);
  geometry.setIndex(index);
  geometry.setDrawRange(0, 0);
  const material = new T.MeshBasicMaterial({
    vertexColors: true,
    polygonOffset: true,
    polygonOffsetFactor: -1,
    polygonOffsetUnits: -1,
  });
  fog?.apply(material);
  const mesh = new T.Mesh(geometry, material);
  mesh.name = "Fitted paving joints";
  mesh.raycast = () => {};
  mesh.renderOrder = 2;
  mesh.visible = false;
  scene.add(mesh);
  const last = new T.Vector3();
  let radius = 0,
    visible = 0;
  function update(level, enabled = true) {
    const range = enabled ? (ranges[level] ?? ranges.balanced) : 0;
    if (range === radius && last.distanceToSquared(camera.position) < 1) return;
    radius = range;
    last.copy(camera.position);
    let n = 0;
    for (let i = 0; i < centers.length; i++) {
      if (centers[i].distanceToSquared(last) >= range * range) continue;
      for (const start of [0, 1, 3, 4, 6, 7]) {
        const a = 12 * i + start;
        index.array.set([a, a + 3, a + 1, a + 1, a + 3, a + 4], n);
        n += 6;
      }
    }
    visible = n / 36;
    mesh.visible = n > 0;
    geometry.setDrawRange(0, n);
    if (n) {
      index.clearUpdateRanges();
      index.addUpdateRange(0, n);
      index.needsUpdate = true;
    }
  }
  return { update, state: () => ({ total: joints.length, visible, radius }) };
}
