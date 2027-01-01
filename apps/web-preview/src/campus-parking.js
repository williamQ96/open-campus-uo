// SPDX-License-Identifier: Apache-2.0
import * as T from "three";
import { mergeGeometries } from "three/addons/utils/BufferGeometryUtils.js";
import { createCampusProp } from "./props.js";
import { isBlocked, sampleGround } from "./world.js";
import { readPinnedScene } from "./pinned-scene.js";
import { seedNumber } from "./npc-templates.js";

const nextFrame = () =>
  new Promise((resolve) => requestAnimationFrame(resolve));
const palette = [
  0xf2f1e7, 0x344855, 0x613738, 0x8b9b9e, 0x304f72, 0xd2cebf, 0x282c30,
  0x426658, 0xb0b9b3, 0xe4e2d6, 0x994839, 0x414749,
];
const models = ["car", "suv", "van"];

// Cache static candidates by 16 m grid cell. The painted bays are not
// colliders. A parked car has one oriented footprint even on sloping lots.
export function carIndex() {
  const cells = new Map();
  function cell(x, z) {
    return Math.floor(x / 16) * 65536 + Math.floor(z / 16);
  }
  return {
    add(car) {
      for (
        let x = Math.floor((car.x - 3.4) / 16);
        x <= Math.floor((car.x + 3.4) / 16);
        x++
      )
        for (
          let z = Math.floor((car.z - 3.4) / 16);
          z <= Math.floor((car.z + 3.4) / 16);
          z++
        ) {
          const key = x * 65536 + z;
          if (!cells.has(key)) cells.set(key, []);
          cells.get(key).push(car);
        }
    },
    hit(x, z) {
      for (const c of cells.get(cell(x, z)) ?? []) {
        const dx = x - c.x,
          dz = z - c.z;
        if (
          Math.abs(dx * c.cos - dz * c.sin) < 1.42 &&
          Math.abs(dx * c.sin + dz * c.cos) < 2.76
        )
          return true;
      }
      return false;
    },
  };
}

export function validLayout(data, plan) {
  const inRange = (x, limit) => Number.isFinite(x) && Math.abs(x) <= limit;
  return (
    data.bays?.length === plan.bays &&
    data.roadPaintCm?.length === plan.paint &&
    data.bays.every(
      ([id, x, n, yaw, paint]) =>
        /^[wr]\d+$/.test(id) &&
        inRange(x, 1000) &&
        inRange(n, 1000) &&
        inRange(yaw, 3.142) &&
        [0, 1].includes(paint),
    ) &&
    data.roadPaintCm.every(
      ([k, ...coords]) =>
        [0, 1, 2].includes(k) &&
        coords.length === 4 &&
        coords.every((v) => inRange(v, 100000)),
    )
  );
}

function roadPainter(field) {
  const pos = [],
    rgb = [],
    index = [];
  const white = new T.Color(0xe2dfcb),
    gold = new T.Color(0xe9b94f),
    gray = new T.Color(0xc8c5b4);
  function point(x, n, offset, color) {
    pos.push(x, sampleGround(field, x, -n) + offset, -n);
    rgb.push(color.r, color.g, color.b);
  }
  // Subdivide the stripes so they follow the SW–NE ground triangulation.
  function ribbon(x, n, X, N, width, offset, color) {
    const dx = X - x,
      dn = N - n,
      d = Math.hypot(dx, dn);
    if (d < 0.01) return;
    const steps = Math.ceil(d / 1.1),
      a = (width * dn) / (2 * d),
      b = (-width * dx) / (2 * d);
    for (let j = 0; j <= steps; j++) {
      const u = x + (dx * j) / steps,
        v = n + (dn * j) / steps,
        i = pos.length / 3;
      point(u + a, v + b, offset, color);
      point(u - a, v - b, offset, color);
      if (j) index.push(i - 2, i, i - 1, i - 1, i, i + 1);
    }
  }
  return {
    street([k, x, y, X, Y]) {
      ribbon(
        x / 100,
        y / 100,
        X / 100,
        Y / 100,
        [0.155, 0.178, 0.42][k],
        0.074,
        k === 1 ? gold : white,
      );
    },
    bay(x, n, s, c, y) {
      for (const dir of [-1, 1]) {
        const u = x + dir * c * 1.35,
          v = n + dir * s * 1.35;
        ribbon(
          u - s * 2.44,
          v + c * 2.44,
          u + s * 2.44,
          v - c * 2.44,
          0.092,
          y,
          gray,
        );
      }
      ribbon(
        x + s * 2.44 - c * 1.35,
        n - c * 2.44 - s * 1.35,
        x + s * 2.44 + c * 1.35,
        n - c * 2.44 + s * 1.35,
        0.096,
        y,
        gray,
      );
    },
    finish() {
      const g = new T.BufferGeometry();
      g.setAttribute("position", new T.Float32BufferAttribute(pos, 3));
      g.setAttribute("color", new T.Float32BufferAttribute(rgb, 3));
      g.setIndex(index);
      const m = new T.Mesh(
        g,
        new T.MeshLambertMaterial({
          vertexColors: true,
          side: T.DoubleSide,
          polygonOffset: true,
          polygonOffsetFactor: -2,
          polygonOffsetUnits: -4,
        }),
      );
      // Authored at ground level. Bright top faces need no per-strip seams.
      const normals = new Float32Array(pos.length);
      for (let i = 1; i < normals.length; i += 3) normals[i] = 1;
      g.setAttribute("normal", new T.BufferAttribute(normals, 3));
      m.name = "Campus parking and traffic paint";
      m.receiveShadow = true;
      m.raycast = () => {};
      return m;
    },
  };
}

// Simple two-tone silhouettes for cars too small to see their wheels.
// All distant models share the same five boxes and one draw.
function silhouette() {
  const parts = [];
  function box(x, y, z, w, h, d, tint) {
    const p = new T.BoxGeometry(w, h, d).toNonIndexed();
    p.translate(x, y, z);
    const color = new T.Color(tint),
      attr = new T.Float32BufferAttribute(
        new Float32Array(p.attributes.position.count * 3),
        3,
      );
    for (let i = 0; i < attr.count; i++)
      attr.setXYZ(i, color.r, color.g, color.b);
    p.setAttribute("color", attr);
    parts.push(p);
  }
  box(0, 0.595, 0, 1.8, 0.64, 4.55, 0xffffff);
  box(0, 1.08, -0.23, 1.62, 0.51, 2.54, 0x42545b);
  box(0, 1.373, -0.23, 1.58, 0.105, 2.25, 0xffffff);
  for (const z of [-1.45, 1.4]) box(0, 0.23, z, 1.79, 0.46, 0.51, 0x293032);
  const geometry = mergeGeometries(parts);
  for (const part of parts) part.dispose();
  return {
    geometry,
    material: new T.MeshStandardMaterial({
      vertexColors: true,
      roughness: 0.9,
    }),
  };
}

function vehicles(kind, items) {
  const prop = kind ? createCampusProp(kind, 0xffffff) : silhouette(),
    material = prop.material;
  // Only recolour the white body panels. Glass, wheels, lights and trim
  // retain their original colours regardless of the instance paint.
  material.customProgramCacheKey = () => "uo-parked-v1";
  material.onBeforeCompile = (program) => {
    program.vertexShader = program.vertexShader.replace(
      "#include <color_vertex>",
      "#include <color_vertex>\nif(min(color.r,min(color.g,color.b))<.99) vColor.rgb=color.rgb;",
    );
  };
  const batch = new T.InstancedMesh(prop.geometry, material, items.length);
  batch.name = "Parked " + (kind || "silhouettes");
  batch.frustumCulled = false;
  batch.receiveShadow = true;
  batch.castShadow = false;
  batch.raycast = () => {};
  batch.count = 0;
  batch.instanceMatrix.setUsage(T.DynamicDrawUsage);
  batch.instanceColor = new T.InstancedBufferAttribute(
    new Float32Array(items.length * 3),
    3,
  ).setUsage(T.DynamicDrawUsage);
  return batch;
}

function contactShadows(cars) {
  const shape = new T.PlaneGeometry(2.44, 4.98).rotateX(-Math.PI / 2);
  const mat = new T.MeshBasicMaterial({
    color: 0x211e17,
    opacity: 0.42,
    transparent: true,
    depthWrite: false,
    polygonOffset: true,
    polygonOffsetFactor: -1,
    polygonOffsetUnits: -2,
  });
  mat.onBeforeCompile = (s) => {
    s.vertexShader =
      "varying vec2 parkingUV;\n" +
      s.vertexShader.replace(
        "#include <begin_vertex>",
        "#include <begin_vertex>\nparkingUV=(uv-.5)*2.;",
      );
    s.fragmentShader =
      "varying vec2 parkingUV;\n" +
      s.fragmentShader.replace(
        "#include <color_fragment>",
        "#include <color_fragment>\ndiffuseColor.a*=1.-smoothstep(.67,1.,max(abs(parkingUV.x),abs(parkingUV.y)));",
      );
  };
  const shadows = new T.InstancedMesh(shape, mat, cars.length);
  cars.forEach(({ matrix }, i) => shadows.setMatrixAt(i, matrix));
  shadows.name = "Parked vehicle contact shade";
  shadows.raycast = () => {};
  return shadows;
}

export async function installParking({
  base,
  layout,
  siteBays,
  scene,
  camera,
  fog,
  field,
  standingGround,
  mobile,
  player,
  boxes,
  buildings,
  enabled,
}) {
  const [blob, sites] = await Promise.all([
    readPinnedScene(base + layout.url, layout.sha256),
    readPinnedScene(base + siteBays.url, siteBays.sha256)
      .then((buf) => JSON.parse(new TextDecoder().decode(buf)))
      .catch(() => ({})),
  ]);
  const data = JSON.parse(new TextDecoder().decode(blob));
  if (!validLayout(data, layout)) throw Error("Invalid campus parking data");
  let reused = 0;
  for (const [name, bays] of Object.entries(sites)) {
    if (!scene.getObjectByName(name)) continue;
    for (const [e, n, yaw, height] of bays) {
      data.bays.push([name, e, n, yaw, 0, height]);
      reused++;
    }
  }
  const painter = roadPainter(field);
  const cars = [],
    index = carIndex();
  let deadline = performance.now() + 1.6;
  let painted = 0;
  for (const line of data.roadPaintCm) {
    painter.street(line);
    if (performance.now() >= deadline) {
      await nextFrame();
      deadline = performance.now() + 1.6;
    }
  }
  const occupied = new Set(),
    modelLists = models.map(() => []);
  for (const [key, x, n, yaw, paint, siteHeight] of data.bays) {
    if (performance.now() >= deadline) {
      await nextFrame();
      deadline = performance.now() + 1.6;
    }
    // Check the installed site boxes, including late tree blocks and lamps.
    if (
      boxes.some(
        ([w, b, e, t]) =>
          x >= w - 1.28 && x <= e + 1.28 && n >= b - 1.28 && n <= t + 1.28,
      )
    )
      continue;
    const c = Math.cos(yaw),
      s = Math.sin(yaw),
      z = -n;
    const offset =
      siteHeight ??
      (x >= -644 && x <= -145 && n >= -340 && n <= 20
        ? 0.082
        : x >= -699 && x <= 469 && n >= -604 && n <= 359 && key !== "w245586429"
          ? 0.053
          : 0.036);
    if (paint) {
      painter.bay(x, n, s, c, offset);
      painted++;
    }
    const seed = seedNumber(key + ":" + x + ":" + n);
    if (seed % 100 >= (paint ? (mobile ? 8 : 15) : mobile ? 19 : 28)) continue;
    if (
      Math.hypot(player.x - x, player.z - z) < 4 ||
      isBlocked(x, z, buildings, 1000, 2.68)
    )
      continue;
    const fx = s * 2.35,
      fz = c * 2.35;
    if (
      boxes.some(
        ([w, b, e, t]) =>
          x >= w - Math.abs(fx) - 1.12 &&
          x <= e + Math.abs(fx) + 1.12 &&
          n >= b - Math.abs(fz) - 1.12 &&
          n <= t + Math.abs(fz) + 1.12,
      )
    )
      continue;
    const ground = (e, z) => sampleGround(field, e, z);
    const along = (ground(x + fx, z + fz) - ground(x - fx, z - fz)) / 4.7;
    const across = (ground(x + c, z - s) - ground(x - c, z + s)) / 2;
    if (Math.abs(along) > 0.13 || Math.abs(across) > 0.12) continue;
    const y = ground(x, z);
    if (
      [-1, 1].some(
        (q) =>
          Math.abs(ground(x + q * fx, z + q * fz) - y - q * along * 2.35) >
          0.135,
      )
    )
      continue;
    // The existing site mesh can sit a few cm above the height grid.
    const lift = siteHeight === undefined ? offset - 0.007 : siteHeight + 0.008;
    const base = Math.max(y + lift, standingGround(x, z) + 0.003);
    const matrix = new T.Matrix4()
      .makeBasis(
        new T.Vector3(c, across, -s),
        new T.Vector3(0, 1, 0),
        new T.Vector3(s, along, c),
      )
      .setPosition(x, base, z);
    if (seed & 256) matrix.multiply(new T.Matrix4().makeRotationY(Math.PI));
    const kind = (seed >>> 10) % 10;
    const car = {
      x,
      z,
      cos: c,
      sin: s,
      matrix,
      model: kind < 6 ? 0 : kind < 9 ? 1 : 2,
      paint: new T.Color(palette[(seed >>> 16) % palette.length]),
    };
    cars.push(car);
    modelLists[car.model].push(car);
    index.add(car);
    occupied.add(key);
  }
  const group = new T.Group();
  group.name = "Campus parking";
  const paint = painter.finish();
  fog?.apply(paint.material);
  scene.add(paint);
  const batches = [];
  for (const [i, list] of [...modelLists, cars].entries()) {
    if (!list.length) continue;
    await nextFrame();
    const batch = vehicles(models[i], list);
    fog?.apply(batch.material);
    batches[i] = batch;
    group.add(batch);
  }
  if (cars.length) {
    const shade = contactShadows(cars);
    fog?.apply(shade.material);
    group.add(shade);
  }
  const frustum = new T.Frustum(),
    vp = new T.Matrix4(),
    last = new T.Matrix4(),
    sphere = new T.Sphere(new T.Vector3(), 3.4);
  const near = mobile ? 125 : 205;
  let visible = 0,
    close = 0;
  group.visible = false;
  function update() {
    // If activity was switched off while walking among cars, allow the
    // player to leave an occupied stall before restoring collisions.
    group.visible =
      enabled() && (group.visible || !index.hit(player.x, player.z));
    if (!group.visible) return;
    vp.multiplyMatrices(camera.projectionMatrix, camera.matrixWorldInverse);
    if (last.equals(vp)) return;
    last.copy(vp);
    frustum.setFromProjectionMatrix(vp);
    batches.forEach((m) => (m.count = 0));
    visible = close = 0;
    for (const car of cars) {
      sphere.center.setFromMatrixPosition(car.matrix);
      if (!frustum.intersectsSphere(sphere)) continue;
      visible++;
      const cutoff = car.near ? near + 25 : near;
      car.near =
        camera.position.distanceToSquared(sphere.center) < cutoff * cutoff;
      if (car.near) close++;
      const mesh = batches[car.near ? car.model : 3],
        index = mesh.count++;
      mesh.setMatrixAt(index, car.matrix);
      mesh.setColorAt(index, car.paint);
    }
    batches.forEach((m) => {
      m.visible = m.count > 0;
      if (!m.visible) return;
      for (const attribute of [m.instanceMatrix, m.instanceColor]) {
        attribute.clearUpdateRanges();
        attribute.addUpdateRange(0, m.count * attribute.itemSize);
        attribute.needsUpdate = true;
      }
    });
  }
  update();
  scene.add(group);
  return {
    blocked: (x, z) => group.visible && index.hit(x, z),
    update,
    state: () => ({
      painted,
      reused,
      cars: group.visible ? cars.length : 0,
      visible: group.visible ? visible : 0,
      close: group.visible ? close : 0,
      occupiedLots: group.visible ? occupied.size : 0,
      draws:
        1 +
        (group.visible ? group.children.filter((o) => o.visible).length : 0),
    }),
  };
}
