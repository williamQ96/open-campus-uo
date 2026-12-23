// SPDX-License-Identifier: Apache-2.0
import {
  Raycaster,
  Box3,
  Group,
  Mesh,
  BoxGeometry,
  MeshStandardMaterial,
  Vector3,
  Quaternion,
} from "three";
import { createCampusProp, PLAYER_SCOOTER } from "./props.js";
import { RUN_SPEED } from "./touch.js";

const { grip, deckHeight, radius, axles } = PLAYER_SCOOTER;
export const rideSpeed = 16;
export function rideInput(input, keyboard) {
  if (!input.speed) return input;
  const speed = keyboard ? rideSpeed : (rideSpeed * input.speed) / RUN_SPEED;
  const scale = speed / input.speed;
  return { speed, forward: input.forward * scale, right: input.right * scale };
}
export function createScooter() {
  const root = createCampusProp("player-scooter", 0x176452);
  const rim = new BoxGeometry(0.084, 0.012, 0.049);
  const gold = new MeshStandardMaterial({ color: 0xffc64a });
  const wheels = axles.map((z) => {
    const hub = new Group();
    hub.position.set(0, radius, z);
    root.add(hub);
    for (const sign of [-1, 1]) {
      const marker = new Mesh(rim, gold);
      marker.position.z = 0.085 * sign;
      hub.add(marker);
    }
    return hub;
  });
  // Some plazas have a visible marking layer above their walk surface.
  // Only sample nearby markings at the two tires, leaving navigation unchanged.
  const down = new Raycaster(new Vector3(), new Vector3(0, -1, 0), 0, 0.15);
  const markings = [];
  let world;
  function wheelHeight(player, yaw, z, groundAt) {
    const x = player.x + Math.sin(yaw) * z,
      depth = player.z + Math.cos(yaw) * z;
    let y = groundAt(x, depth);
    if (Math.abs(y - player.y) > 0.26) return player.y;
    down.ray.origin.set(x, y + 0.15, depth);
    for (const { mesh, box } of markings) {
      if (
        x < box.min.x ||
        x > box.max.x ||
        depth < box.min.z ||
        depth > box.max.z ||
        !mesh.visible
      )
        continue;
      const hit = down.intersectObject(mesh, false)[0];
      if (hit) y = Math.max(y, hit.point.y);
    }
    return y;
  }
  return {
    root,
    place(actor, player, groundAt, grounded) {
      if (world !== actor.parent) {
        world = actor.parent;
        markings.length = 0;
        world.traverse((mesh) => {
          if (mesh.isMesh && mesh.name.endsWith("-markings"))
            markings.push({ mesh, box: new Box3().setFromObject(mesh) });
        });
      }
      if (root.parent !== world) world.add(root);
      const yaw = actor.rotation.y;
      const back = grounded
        ? wheelHeight(player, yaw, axles[0], groundAt)
        : player.y;
      const front = grounded
        ? wheelHeight(player, yaw, axles[1], groundAt)
        : player.y;
      const grade = (front - back) / (axles[1] - axles[0]);
      root.position.set(player.x, back - axles[0] * grade, player.z);
      root.rotation.set(-Math.atan(grade), yaw, 0, "YXZ");
      actor.rotation.copy(root.rotation);
      actor.position.copy(root.position);
    },
    roll(metres) {
      for (const hub of wheels)
        hub.rotation.x = (hub.rotation.x + metres / radius) % (2 * Math.PI);
    },
  };
}

const pos = (bone) => bone.getWorldPosition(new Vector3());
const orientation = (bone) => bone.getWorldQuaternion(new Quaternion());
function orient(bone, world) {
  bone.quaternion.copy(orientation(bone.parent).invert().multiply(world));
}
function aim(bone, child, target) {
  const start = pos(bone);
  const rotation = new Quaternion().setFromUnitVectors(
    pos(child).sub(start).normalize(),
    target.clone().sub(start).normalize(),
  );
  orient(bone, rotation.multiply(orientation(bone)));
}
// Two-link IK, solved once in the idle hero's local frame. Bend hints keep
// elbows outside the torso and knees pointing toward the handlebars.
function reach(a, b, end, target, pole) {
  const origin = pos(a),
    u = origin.distanceTo(pos(b)),
    v = pos(b).distanceTo(pos(end));
  const axis = target.clone().sub(origin),
    d = axis.length();
  axis.normalize();
  const along = (u * u - v * v + d * d) / (2 * d);
  const normal = pole.addScaledVector(axis, -pole.dot(axis)).normalize();
  const joint = origin
    .addScaledVector(axis, along)
    .addScaledVector(normal, Math.sqrt(Math.max(0, u * u - along * along)));
  aim(a, b, joint);
  aim(b, end, target);
}

export function bindScooterPose(body) {
  const bone = (name) => body.getObjectByName(name);
  const limbs = ["Left", "Right"].map((side) =>
    [
      "Arm",
      "ForeArm",
      "Hand",
      "HandIndex2",
      "UpLeg",
      "Leg",
      "Foot",
      "Toes",
    ].map((name) => bone(side + name)),
  );
  if (!limbs.flat().every(Boolean)) return null;
  const nodes = [body, ...body.getObjectsByProperty("isBone", true)];
  const snapshot = () =>
    nodes.map((node) => [node.position.clone(), node.quaternion.clone()]);
  function apply(pose) {
    nodes.forEach((node, i) => {
      node.position.copy(pose[i][0]);
      node.quaternion.copy(pose[i][1]);
    });
  }
  const head = bone("Head");
  const headScale = head?.scale.clone();
  const idle = snapshot();
  body.position.y += deckHeight - 0.053;
  const contacts = [];
  limbs.forEach(([arm, forearm, hand, index, thigh, shin, foot, toes], i) => {
    const sign = i === 0 ? 1 : -1;
    const handle = new Vector3(sign * grip[0], grip[1], grip[2]);
    const wrist = handle.clone().add(new Vector3(0, 0.034, -0.078));
    reach(arm, forearm, hand, wrist, new Vector3(sign * 0.55, -1, 0));
    aim(hand, index, handle);
    const ankle = new Vector3(
      sign * 0.066,
      deckHeight + 0.091,
      i === 0 ? 0.087 : -0.247,
    );
    const heading = pos(toes).sub(pos(foot));
    const straight = new Quaternion()
      .setFromAxisAngle(new Vector3(0, 1, 0), -Math.atan2(heading.x, heading.z))
      .multiply(orientation(foot));
    reach(thigh, shin, foot, ankle, new Vector3(sign * 0.15, 0, 1));
    orient(foot, straight);
    contacts.push(pos(hand).distanceTo(wrist), pos(foot).distanceTo(ankle));
  });
  const riding = snapshot();
  apply(idle);
  let saved = null;
  return {
    error: Math.max(...contacts),
    // Skin and hands share a mesh. Hide only the head from the eye camera.
    firstPerson(enabled) {
      if (!head) return;
      if (enabled) head.scale.setScalar(0.001);
      else head.scale.copy(headScale);
    },
    set(active) {
      if (active === !!saved) return;
      if (active) {
        saved = snapshot();
        apply(riding);
      } else {
        if (head) head.scale.copy(headScale);
        apply(saved);
        saved = null;
      }
    },
  };
}
