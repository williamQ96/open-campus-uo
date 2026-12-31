// SPDX-License-Identifier: Apache-2.0
// Original, illustrative circulation study. The modeled stair and room fronts
// are not surveyed. No research floor plans or private room data are bundled.
import { finishKit, molding } from "./finish-kit.js";
import * as T from "three";
import { mergeGeometries } from "three/addons/utils/BufferGeometryUtils.js";

export const basementY = -3.84;
const halfWidth = 11,
  halfDepth = 16,
  run = 4.5,
  well = 2,
  radius = 0.32;
const stairHeight = (z) => (basementY * (run - z)) / (2 * run);
const roomBoxes = [];
for (const side of [-1, 1]) {
  // Three banks of closed rooms leave two lateral galleries on each level.
  for (const [z, d] of [
    [-13.4, 5.2],
    [0, 12],
    [13.4, 5.2],
  ])
    roomBoxes.push([side * 7.8, z, 6.4, d]);
  for (const z of [-8.4, 8.4]) {
    roomBoxes.push([side * 8.75, z - 1.88, 2.45, 0.66]);
    roomBoxes.push([side * 10.13, z + 1.66, 0.92, 0.92]);
  }
  roomBoxes.push([side * 3.18, -14.97, 1.06, 1.06]);
  roomBoxes.push([side * 3.18, 14.97, 1.06, 1.06]);
  roomBoxes.push([side * 2.66, 5.8, 0.76, 0.76]);
  roomBoxes.push([side * 2.66, -5.8, 0.76, 0.76]);
  roomBoxes.push([side * 4.4, 11.03, 0.54, 0.54]);
  roomBoxes.push([side * 4.4, -11.03, 0.54, 0.54]);
}
function touches(x, z, cx, cz, w, d) {
  return Math.abs(x - cx) < w / 2 + radius && Math.abs(z - cz) < d / 2 + radius;
}
// The last supporting surface, rather than jump height or a floor toggle,
// selects the valid slab on either side of the open stair.
export function straubGround(x, z, previous) {
  if (
    ![x, z, previous].every(Number.isFinite) ||
    Math.abs(x) > halfWidth - radius ||
    Math.abs(z) > halfDepth - radius
  )
    return null;
  for (const rect of roomBoxes) if (touches(x, z, ...rect)) return null;
  for (const side of [-1, 1])
    if (touches(x, z, side * well, 0, 0.14, run * 2 + 0.26)) return null;
  const lower = previous < basementY / 2;
  if (touches(x, z, 0, lower ? run : -run, well * 2, 0.14)) return null;
  const y =
    Math.abs(x) < well && Math.abs(z) < run
      ? stairHeight(z)
      : lower
        ? basementY
        : 0;
  return Math.abs(y - previous) > 0.25 ? null : y;
}

const cream = 0xf0e6ce,
  ivory = 0xfff4d9,
  dark = 0x183e39,
  wood = 0xa86438,
  oak = 0xc99255,
  bronze = 0xd5ac5a,
  coal = 0x35433e,
  stone = 0xb2a892,
  plaster = 0xe6dac1;
function maker(parent, name) {
  const parts = [];
  function piece(g, c, x, y, z, rx = 0, ry = 0, rz = 0) {
    g.applyMatrix4(
      new T.Matrix4().makeRotationFromEuler(new T.Euler(rx, ry, rz)),
    );
    g.translate(x, y, z);
    const geo = g.index ? g.toNonIndexed() : g;
    geo.deleteAttribute("uv");
    const col = new T.Color(c),
      rgb = new Float32Array(geo.attributes.position.count * 3);
    for (let i = 0; i < rgb.length; i += 3) col.toArray(rgb, i);
    geo.setAttribute("color", new T.BufferAttribute(rgb, 3));
    parts.push(geo);
  }
  function box(x, y, z, w, h, d, c, rx = 0, ry = 0, rz = 0) {
    piece(new T.BoxGeometry(w, h, d), c, x, y, z, rx, ry, rz);
  }
  function rod(x, y, z, x1, y1, z1, r, c) {
    const axis = new T.Vector3(x1 - x, y1 - y, z1 - z);
    const geo = new T.CylinderGeometry(r, r, axis.length(), 8);
    geo.applyQuaternion(
      new T.Quaternion().setFromUnitVectors(
        new T.Vector3(0, 1, 0),
        axis.normalize(),
      ),
    );
    piece(geo, c, (x + x1) / 2, (y + y1) / 2, (z + z1) / 2);
  }
  function finish() {
    const geometry = mergeGeometries(parts);
    const mesh = new T.Mesh(
      geometry,
      new T.MeshStandardMaterial({ vertexColors: true, roughness: 0.87 }),
    );
    mesh.name = name;
    parent.add(mesh);
    for (const g of parts) g.dispose();
  }
  return { box, rod, piece, finish };
}

function sign(
  parent,
  text,
  x,
  y,
  z,
  width,
  height,
  angle = 0,
  bg = "#143f38",
  fg = "#f9efd0",
) {
  const canvas = document.createElement("canvas");
  canvas.width = 768;
  canvas.height = Math.ceil((768 * height) / width);
  const ctx = canvas.getContext("2d");
  ctx.fillStyle = bg;
  ctx.fillRect(0, 0, canvas.width, canvas.height);
  ctx.fillStyle = fg;
  ctx.textAlign = "center";
  ctx.textBaseline = "middle";
  ctx.font = "600 " + Math.floor(canvas.height * 0.51) + "px Arial, sans-serif";
  ctx.fillText(text, 384, canvas.height * 0.53, 702);
  const tex = new T.CanvasTexture(canvas);
  tex.colorSpace = T.SRGBColorSpace;
  const mesh = new T.Mesh(
    new T.PlaneGeometry(width, height),
    new T.MeshBasicMaterial({ map: tex, toneMapped: false }),
  );
  mesh.position.set(x, y, z);
  mesh.rotation.y = angle;
  parent.add(mesh);
}

function level(root, ceiling, lower) {
  const floor = new T.Group();
  floor.position.y = lower ? basementY : 0;
  root.add(floor);
  const accent = lower ? 0x30576a : dark,
    wainscot = lower ? 0x436878 : 0x27564b;
  const { box, piece, rod, finish } = maker(
    floor,
    lower ? "B1 gallery" : "1F atrium",
  );
  const trim = molding(
    finishKit("roof-5ded2bf0"),
    (geo, color) => piece(geo, color, 0, 0, 0),
    0.96,
  );
  const archZ = lower ? -5.8 : 5.8;
  // Terrazzo with perimeter inlays, joints, and a clear opening over the stair.
  for (const [x, z, w, d] of [
    [0, 10.25, 22, 11.5],
    [0, -10.25, 22, 11.5],
    [-6.5, 0, 9, 9],
    [6.5, 0, 9, 9],
  ]) {
    box(x, -0.112, z, w, 0.224, d, lower ? 0xafa997 : 0xd3c9b2);
  }
  for (let i = -15; i <= 15; i += 1.5) {
    if (Math.abs(i) > run) box(0, 0.001, i, 22, 0.002, 0.014, stone);
    else
      for (const s of [-1, 1]) box(s * 3.3, 0.001, i, 2.6, 0.002, 0.014, stone);
  }
  for (let i = -10; i <= 10; i += 2) {
    if (Math.abs(i) > well) box(i, 0.001, 0, 0.012, 0.002, 32, stone);
    else
      for (const s of [-1, 1])
        box(i, 0.001, s * 10.25, 0.012, 0.002, 11.5, stone);
  }
  for (const s of [-1, 1]) {
    box(4.17 * s, 0.004, 0, 0.14, 0.006, 31.92, accent);
    box(4.02 * s, 0.005, 0, 0.035, 0.006, 31.92, bronze);
    for (const z of [-8.4, 8.4]) {
      box(s * 7.6, 0.004, z - 1.32, 6.8, 0.006, 0.1, accent);
      box(s * 7.6, 0.004, z + 1.32, 6.8, 0.006, 0.1, accent);
    }
    box(0, 1.8, s * 16.05, 22, 3.6, 0.14, plaster);
    box(0, 0.52, s * 15.95, 22, 1.04, 0.1, wainscot);
    box(0, 1.06, s * 15.885, 22, 0.07, 0.13, oak);
    box(11.06 * s, 1.8, 0, 0.14, 3.6, 32, cream);
    // Tall side windows with daylight panes on 1F. B1 gets a framed print.
    for (const z of [-8.4, 8.4]) {
      box(s * 10.94, 1.88, z, 0.12, 2.85, 3.1, accent);
      box(s * 10.86, 1.88, z, 0.06, 2.59, 2.85, lower ? 0x98afa6 : 0xc1e0e3);
      if (!lower) {
        for (const dz of [-0.48, 0.48])
          box(s * 10.79, 1.88, z + dz, 0.12, 2.6, 0.068, ivory);
        box(s * 10.78, 2.63, z, 0.15, 0.07, 2.9, ivory);
        box(s * 10.74, 0.51, z, 0.4, 0.11, 3.25, oak);
      } else {
        for (let j = 0; j < 6; j++)
          box(
            s * 10.81,
            1.54 + j * 0.095,
            z - 1.12 + 0.45 * j,
            0.035,
            1 + j * 0.065,
            0.32,
            [dark, wood, bronze, ivory, wainscot, stone][j],
          );
      }
      // Wood slat bench with a metal base.
      for (const dx of [-0.96, 0.96])
        box(s * 8.75 + dx, 0.23, z - 1.88, 0.095, 0.46, 0.58, coal);
      for (let n = 0; n < 4; n++)
        box(
          s * 8.75,
          0.47,
          z - 2.14 + n * 0.17,
          2.45,
          0.1,
          0.15,
          n % 2 ? oak : wood,
        );
      for (let n = 0; n < 3; n++)
        box(s * 8.75, 0.65 + n * 0.16, z - 2.16, 2.45, 0.13, 0.08, wood);
    }
    for (const [z, d] of [
      [-13.4, 5.2],
      [0, 12],
      [13.4, 5.2],
    ]) {
      box(7.8 * s, 1.8, z, 6.4, 3.6, d, plaster);
      box(4.55 * s, 0.48, z, 0.12, 0.96, d, wainscot);
      box(4.51 * s, 3.42, z, 0.2, 0.18, d, ivory);
      const doors = d > 6 ? [-3.8, 0, 3.8] : [0];
      // Divide the uninterrupted wall into framed panels. Each opening
      // interrupts both mouldings. Rails stop at the outer door casing.
      let start = z - d / 2;
      for (const stop of [...doors.map((dz) => z + dz - 0.72), z + d / 2]) {
        const length = stop - start,
          count = Math.ceil(length / 1.28),
          span = length / count;
        trim(s * 4.49, (start + stop) / 2, s === 1 ? Math.PI : 0, length);
        for (const y of [0.136, 0.887])
          box(4.477 * s, y, (start + stop) / 2, 0.026, 0.075, length, wainscot);
        for (let i = 0; i < count; i++) {
          const mid = start + span * (i + 0.5);
          for (const end of [-1, 1])
            box(
              4.478 * s,
              0.511,
              mid + end * (span / 2 - 0.026),
              0.024,
              0.675,
              0.052,
              wainscot,
            );
          box(
            4.484 * s,
            0.511,
            mid,
            0.012,
            0.607,
            span - 0.17,
            lower ? 0x395866 : 0x204b40,
          );
          box(4.474 * s, 0.798, mid, 0.01, 0.013, span - 0.17, bronze);
        }
        start = stop + 1.44;
      }
      for (const dz of doors) {
        box(4.46 * s, 1.22, z + dz, 0.18, 2.44, 1.44, accent);
        box(4.345 * s, 1.17, z + dz, 0.07, 2.34, 1.2, wood);
        box(4.3 * s, 1.7, z + dz, 0.06, 0.8, 0.8, coal);
        box(4.25 * s, 1.7, z + dz, 0.05, 0.69, 0.69, 0x729399);
        box(4.235 * s, 0.99, z + dz + 0.44, 0.07, 0.34, 0.1, bronze);
        rod(
          4.2 * s,
          1,
          z + dz + 0.44,
          4.2 * s,
          1,
          z + dz + 0.23,
          0.025,
          bronze,
        );
      }
    }
    for (const z of [-5.8, 5.8]) {
      box(s * 2.66, 1.8, z, 0.62, 3.6, 0.62, cream);
      box(s * 2.66, 0.23, z, 0.76, 0.46, 0.76, stone);
      box(s * 2.66, 2.84, z, 0.76, 0.21, 0.76, ivory);
      box(s * 2.66, 2.68, z, 0.71, 0.075, 0.71, bronze);
    }
    for (const z of [-11.03, 11.03]) box(4.4 * s, 1.8, z, 0.5, 3.6, 0.5, oak);
    for (const z of [-14.97, 14.97, -6.74, 10.06]) {
      const x = s * (Math.abs(z) < 12 ? 10.13 : 3.18);
      piece(new T.CylinderGeometry(0.42, 0.29, 0.65, 10), 0x995334, x, 0.33, z);
      piece(new T.CylinderGeometry(0.46, 0.46, 0.1, 10), 0xbd7151, x, 0.62, z);
      for (let n = 0; n < 11; n++) {
        const a = n * 2.4;
        piece(
          new T.IcosahedronGeometry(1, 0).scale(
            0.15,
            0.47 + 0.08 * (n % 4),
            0.18,
          ),
          [0x266344, 0x699355, 0x3a784f][n % 3],
          x + 0.24 * Math.cos(a),
          1.02 + 0.07 * (n % 3),
          z + 0.24 * Math.sin(a),
          0.5 * Math.sin(a),
          0,
          -0.5 * Math.cos(a),
        );
      }
    }
  }
  // Segmental portico motif spanning the stair approach.
  for (const z of [-5.8, 5.8]) {
    for (let i = 0; i < 24; i++) {
      const a = (i * Math.PI) / 24,
        b = ((i + 1) * Math.PI) / 24;
      const x = 2.66 * Math.cos(a),
        y = 2.87 + 0.55 * Math.sin(a);
      const dx = 2.66 * Math.cos(b) - x,
        dy = 2.87 + 0.55 * Math.sin(b) - y;
      box(
        x + dx / 2,
        y + dy / 2,
        z,
        Math.hypot(dx, dy) + 0.025,
        0.22,
        0.55,
        i % 3 === 0 ? 0xe4cc9f : ivory,
        0,
        0,
        Math.atan2(dy, dx),
      );
    }
    box(0, 3.535, z, 9.2, 0.13, 0.62, wood);
  }
  for (const s of [-1, 1]) box(0.89 * s, 3.24, archZ, 0.03, 0.63, 0.03, coal);
  box(0, 2.815, archZ, 2.74, 0.53, 0.105, bronze);
  sign(
    floor,
    lower ? "1F   /   MAIN LOBBY    ↑" : "B1   /   LOWER LEVEL    ↓",
    0,
    2.815,
    archZ + (lower ? -0.056 : 0.056),
    2.65,
    0.46,
    lower ? Math.PI : 0,
  );
  sign(
    floor,
    lower ? "B1   /   GALLERY" : "1F   /   LOBBY",
    0,
    2.815,
    archZ + (lower ? 0.056 : -0.056),
    2.65,
    0.46,
    lower ? 0 : Math.PI,
  );
  // A colored end wall helps visitors distinguish the two floors.
  const far = lower ? -1 : 1;
  box(0, 1.8, 15.77 * far, 5.18, 3.6, 0.17, accent);
  sign(
    floor,
    lower ? "B1   /   STRAUB HALL" : "1F   /   STRAUB HALL",
    0,
    2.95,
    15.67 * far,
    4.32,
    0.55,
    lower ? 0 : Math.PI,
  );
  if (lower) {
    for (let j = 0; j < 16; j++)
      box(
        -2.2 + 0.29 * j,
        1.37,
        -15.63,
        0.21,
        1.08 + 0.78 * Math.sin(j * 0.7) ** 2,
        0.12,
        [0xefd599, 0x80a99a, 0xb76c48, 0xe5b04a][j % 4],
      );
  } else {
    for (const s of [-1, 1]) {
      box(1.38 * s, 1.27, 15.56, 0.14, 2.54, 0.33, oak);
      box(0.68 * s, 1.28, 15.55, 0.065, 2.56, 0.06, wood);
      box(1.17 * s, 0.95, 15.39, 0.11, 0.4, 0.08, bronze);
    }
    box(0, 2.55, 15.55, 2.91, 0.1, 0.32, oak);
    sign(floor, "EXIT", 0, 2.34, 15.36, 1, 0.265, Math.PI);
  }
  const lid = maker(ceiling, lower ? "Lower soffit" : "Lobby ceiling"),
    h = lower ? basementY : 0;
  for (let i = -4; i <= 4; i++) {
    const z = i * 3.48;
    if (lower && Math.abs(z) < 5) continue;
    lid.box(0, h + 3.53, z, 3.8, 0.11, 0.4, oak);
    lid.box(0, h + 3.46, z, 3.65, 0.04, 0.29, 0xfff9d1);
  }
  // Keep lights and overhead beams out of the cutaway.
  if (!lower) lid.box(0, h + 3.68, 0, 22, 0.16, 32, cream);
  else
    for (const s of [-1, 1])
      lid.box(s * 3.28, h + 3.52, 0, 2.44, 0.16, 9, ivory);
  for (const z of [-8.4, 8.4])
    for (const s of [-1, 1]) lid.box(7.5 * s, h + 3.53, z, 6, 0.14, 3.6, ivory);
  lid.finish();
  finish();
  return floor;
}

export function createStraubStudy() {
  const root = new T.Group(),
    ceiling = new T.Group();
  root.add(ceiling);
  const upper = level(root, ceiling, false),
    lower = level(root, ceiling, true);
  const stairs = new T.Group();
  root.add(stairs);
  const { box, rod, piece, finish } = maker(stairs, "Illustrative stair");
  const n = 24,
    depth = (run * 2) / n,
    rise = -basementY / n;
  for (let i = 0; i < n; i++) {
    const y = -rise * (i + 1),
      z = run - (i + 0.5) * depth;
    box(0, y - 0.094, z, 4, 0.188, depth + 0.004, i % 2 ? 0xbda880 : 0xd2bb93);
    box(0, y + 0.005, z - depth / 2 + 0.033, 4, 0.01, 0.058, bronze);
    box(0, y + rise / 2, z + depth / 2 - 0.014, 4, rise, 0.03, oak);
  }
  for (const side of [-1, 1]) {
    const x = side * well;
    for (let j = 0; j <= n; j += 2) {
      const z = run - j * depth,
        y = stairHeight(z);
      if (j === 0 || j === n) {
        // Turned landing posts follow the actual stair rise on both floors.
        const profile = [
          [0, -0.05],
          [0.093, -0.05],
          [0.093, 0.12],
          [0.074, 0.15],
          [0.065, 0.24],
          [0.052, 0.72],
          [0.073, 0.78],
          [0.073, 0.85],
          [0.055, 0.89],
          [0.075, 1.02],
          [0.093, 1.065],
          [0.093, 1.09],
          [0.055, 1.115],
          [0, 1.115],
        ];
        piece(
          new T.LatheGeometry(
            profile.map(([r, h]) => new T.Vector2(r, h)),
            16,
          ),
          oak,
          x,
          y,
          z,
        );
        for (const h of [0.12, 0.805, 1.078])
          piece(
            new T.CylinderGeometry(
              h === 0.805 ? 0.079 : 0.096,
              h === 0.805 ? 0.079 : 0.096,
              0.022,
              16,
            ),
            bronze,
            x,
            y + h,
            z,
          );
      } else rod(x, y - 0.18, z, x, y + 1.03, z, 0.042, dark);
    }
    for (const y of [0.18, 0.62, 1.03])
      rod(
        x,
        y,
        run,
        x,
        y + basementY,
        -run,
        y === 1.03 ? 0.065 : 0.035,
        y === 1.03 ? wood : dark,
      );
    for (const floor of [upper, lower]) {
      const bars = maker(floor, "Stair balustrade");
      for (let j = 0; j <= n; j += 2) {
        const z = run - j * depth;
        bars.rod(x, 0, z, x, 0.99, z, 0.037, dark);
      }
      for (const y of [0.18, 0.62, 0.99])
        bars.rod(
          x,
          y,
          run,
          x,
          y,
          -run,
          y === 0.99 ? 0.06 : 0.03,
          y === 0.99 ? oak : dark,
        );
      const z = floor === upper ? -run : run;
      for (let j = 1; j <= 4; j++)
        bars.rod(side * j * 0.4, 0, z, side * j * 0.4, 0.99, z, 0.037, dark);
      for (const y of [0.18, 0.62, 0.99])
        bars.rod(
          0,
          y,
          z,
          x,
          y,
          z,
          y === 0.99 ? 0.06 : 0.03,
          y === 0.99 ? oak : dark,
        );
      bars.finish();
    }
  }
  finish();
  const exit = new T.Mesh(
    new T.BoxGeometry(2.62, 2.53, 0.095),
    new T.MeshStandardMaterial({ color: 0x799d91 }),
  );
  exit.position.set(0, 1.265, 15.58);
  upper.add(exit);
  const cast = new T.Raycaster(),
    direction = new T.Vector3();
  function clampCamera(eye, desired) {
    direction.subVectors(desired, eye);
    const length = direction.length();
    if (length < 0.01) return;
    cast.set(eye, direction.normalize());
    cast.far = length + 0.22;
    const hit = cast.intersectObject(root, true)[0];
    if (hit)
      desired
        .copy(eye)
        .addScaledVector(direction, Math.max(0.08, hit.distance - 0.22));
  }
  return {
    root,
    ceiling,
    exit,
    template: "straub-study-v1",
    clampCamera,
    cutaway(which) {
      upper.visible = which !== "B1";
      lower.visible = which !== "1F";
      stairs.visible = true;
      ceiling.visible = !which;
    },
    ground: straubGround,
    nearExit: (p) => p.y >= -0.01 && Math.hypot(p.x, p.z - 15.4) < 2.7,
  };
}
