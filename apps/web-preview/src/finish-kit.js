// SPDX-License-Identifier: Apache-2.0
import * as T from "three";
import { mergeGeometries } from "three/addons/utils/BufferGeometryUtils.js";
import palettes from "../data/finish-kit.json" with { type: "json" };

// Only the most frequent accepted finish per building and part is shared.
// No floor, space identifiers, original wall dimensions or contours are used.
export function finishKit(id) {
  return Object.hasOwn(palettes, id) ? palettes[id] : null;
}

// Local X projects into the room, Y is height and Z runs along the wall.
// Stop the full section before each opening and close both ends. Corner
// treatment follows the kit: square, chamfer or a quarter round.
export function molding(kit, emit, wallTop) {
  const sections = [];
  function strip(color, tone, y, height, reach, corner) {
    const face = new T.Shape();
    const r = Math.min(height * 0.45, reach * 0.4);
    face.moveTo(0, y);
    face.lineTo(reach, y);
    if (corner === 1) face.lineTo(reach, y + height);
    else {
      face.lineTo(reach, y + height - r);
      if (corner === 3)
        face.quadraticCurveTo(reach, y + height, reach - r, y + height);
      else face.lineTo(reach - r, y + height);
    }
    face.lineTo(0, y + height);
    face.closePath();
    sections.push([face, color + tone * 0x010101]);
  }
  const [cap, shoe] = kit;
  if (cap) {
    const [width, tone, height, corner] = cap;
    strip(0xccc3ab, tone, wallTop, 0.026, 0.04 + width / 1000, corner);
    strip(
      0xa19170,
      tone,
      wallTop + 0.026,
      (height + 2) / 1000,
      0.04 + width * 0.0016,
      corner,
    );
  }
  if (shoe) {
    const [width, tone, height, corner] = shoe;
    strip(0x819a8a, tone, 0, height / 1000, width / 1000, corner);
    strip(0xafa186, tone, height / 1000, 0.006, width * 0.0016, corner);
  }
  return function run(x, z, yaw, length) {
    for (const [shape, tint] of sections) {
      const geometry = new T.ExtrudeGeometry(shape, {
        depth: length,
        bevelEnabled: false,
        curveSegments: 4,
      });
      geometry
        .translate(0, 0, -length / 2)
        .rotateY(yaw)
        .translate(x, 0, z);
      emit(geometry, tint);
    }
  };
}

export function classroomTrim(root, kit) {
  const parts = [];
  const run = molding(
    kit,
    (geo, tint) => {
      const rgb = new Float32Array(geo.attributes.position.count * 3),
        color = new T.Color(tint);
      for (let i = 0; i < rgb.length; i += 3) color.toArray(rgb, i);
      geo.setAttribute("color", new T.BufferAttribute(rgb, 3));
      parts.push(geo);
    },
    1.01,
  );
  for (const side of [-1, 1]) {
    run(side * 11.875, 0, side === 1 ? Math.PI : 0, 17.75);
    run(side * 6.55, 8.875, Math.PI / 2, 10.5);
  }
  run(0, -8.875, -Math.PI / 2, 23.6);
  const mesh = new T.Mesh(
    mergeGeometries(parts),
    new T.MeshStandardMaterial({ vertexColors: true, roughness: 0.84 }),
  );
  mesh.name = "Section caps and skirting";
  mesh.receiveShadow = true;
  root.add(mesh);
  for (const part of parts) part.dispose();
}
