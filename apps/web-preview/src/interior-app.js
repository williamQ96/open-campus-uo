// SPDX-License-Identifier: Apache-2.0
import * as THREE from "three";
import { installWorldLifecycle } from "./world-lifecycle.js";
import { campusTime } from "./campus-time.js";
import { createLighting } from "./scene-light.js";
import { installTimePanel } from "./time-panel.js";
import { installFrameProfile } from "./frame-profile.js";
import { installRenderQuality } from "./render-quality.js";
import { OrbitControls } from "three/addons/controls/OrbitControls.js";
import { finishKit } from "./finish-kit.js";
import { createClassroom } from "./classroom.js";
import { createCharacter } from "./character.js";
import { loadStudentFactory } from "./student.js";
import { sceneAssetUrl } from "./presentation.js";
import { createTouchControls, movementInput, RUN_THRESHOLD } from "./touch.js";
import { readReturn, leaveInterior } from "./scene-transition.js";
import { createWalkMotion } from "./ambience.js";
import { createSound } from "./sound.js";
import { startJump, stepVertical } from "./world.js";

const inspection =
  new URL(location.href).searchParams.get("interior_mode") === "overview";
const snapshot = readReturn(),
  buildingId = new URL(location.href).searchParams.get("interior");
const study = buildingId === "roof-5ded2bf0";
const name = study
  ? "Straub Hall"
  : snapshot?.buildingId === buildingId
    ? snapshot.buildingName
    : "Campus building";
// Replace outdoor chrome before any renderer/resources are constructed.
document.body.innerHTML = `<main id="app" data-view="first" data-space="interior"><div id="viewport" tabindex="0" aria-label="Classroom explorer"></div><header class="interior-header"><div><strong id="room-name"></strong><small>Shared classroom · Inferred interior</small></div><button id="sound-toggle" hidden class="icon-button" aria-label="Mute sound" aria-pressed="true">♪</button><button id="room-return" aria-label="Return to campus" title="Return to campus">←<span> Return to campus</span></button></header><nav class="view-switch" aria-label="Camera view"><button data-view="third">1 Follow</button><button data-view="first">2 First person</button><button data-view="aerial">3 Overview</button></nav><p class="interior-hint">WASD move · Shift run · Space jump · Drag to look</p><p class="touch-hint">Lower half: drag to walk / run · Upper half: look</p><button class="entrance-action" id="room-exit" hidden>Exit classroom · E</button><p id="room-loading" class="interior-loading" role="status">Preparing classroom…</p></main>`;
document.querySelector("#room-name").textContent = name;
document.title = `${name} · Classroom`;
const viewport = document.querySelector("#viewport"),
  app = document.querySelector("#app"),
  keys = new Set();
const scene = new THREE.Scene();
scene.background = new THREE.Color(0xbdd8e5);
scene.add(new THREE.HemisphereLight(0xffffff, 0x938878, 2.4));
const sun = new THREE.DirectionalLight(0xfff0d5, 2);
sun.position.set(8, 15, 4);
scene.add(sun);
const frameProfile = installFrameProfile();
const studyKit = study ? await import("./straub-study.js") : null;
const roomStart = frameProfile && performance.now();
const room = study ? studyKit.createStraubStudy() : createClassroom(buildingId);
const template = room.template ?? "classroom-v1";
scene.add(room.root);
frameProfile?.event("interior", roomStart, performance.now(), template);
const camera = new THREE.PerspectiveCamera(55, 1, 0.08, study ? 240 : 120);
const renderer = new THREE.WebGLRenderer({ antialias: true });
const qualityHost = document.createElement("label");
qualityHost.className = "interior-quality";
qualityHost.innerHTML = `<svg aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6"><rect x="2.5" y="4" width="19" height="13" rx="2"/><path d="M8 21h8m-4-4v4M7 13v-2m5 2V9m5 4V7"/></svg>`;
document.querySelector("#sound-toggle").before(qualityHost);
const quality = installRenderQuality(renderer, qualityHost, frameProfile);
qualityHost.addEventListener("focusin", pause);
qualityHost.addEventListener("change", () =>
  viewport.focus({ preventScroll: true }),
);
renderer.toneMapping = THREE.ACESFilmicToneMapping;
viewport.append(renderer.domElement);
installWorldLifecycle(renderer, scene);
const orbit = new OrbitControls(camera, renderer.domElement);
orbit.enableDamping = true;
orbit.minDistance = 4;
orbit.maxDistance = study ? 160 : 45;
orbit.maxPolarAngle = Math.PI * 0.47;
const player = new THREE.Vector3(0, 0, study ? 11.8 : 7),
  vertical = { velocity: 0, grounded: true };
let footing = 0,
  cutFloor = "1F",
  floorPanel;
let character = inspection ? null : createCharacter();
if (character) scene.add(character.root);
if (inspection) {
  app.dataset.inspection = "true";
  document.querySelector(".interior-header small").textContent =
    "Overview visit · Hero stays on campus";
  document.querySelector(".interior-hint").textContent =
    "Drag to orbit · Scroll to zoom";
  document.querySelectorAll("button[data-view]").forEach((button) => {
    if (button.dataset.view !== "aerial") button.hidden = true;
  });
}
if (study) {
  document.title = "Straub Hall · Interior study";
  viewport.setAttribute("aria-label", "Straub Hall schematic interior");
  document.querySelector(".interior-header small").textContent =
    "Illustrative layout · Not for navigation";
  document.querySelector("#room-exit").textContent = "Exit model · E";
  floorPanel = document.createElement("section");
  floorPanel.className = "study-levels";
  floorPanel.setAttribute("aria-label", "Study floors");
  floorPanel.innerHTML =
    '<b>1F</b><span>Lobby</span><button data-floor="1F">1F</button><button data-floor="B1">B1</button>';
  for (const button of floorPanel.querySelectorAll("button"))
    button.onclick = () => {
      cutFloor = button.dataset.floor;
      setView("aerial");
    };
  if (inspection) {
    const visit = document.createElement("button");
    visit.className = "study-walk";
    visit.textContent = "Walk through";
    visit.onclick = () => {
      const url = new URL(location.href);
      url.searchParams.set("interior_mode", "visit");
      location.replace(url.href);
    };
    floorPanel.append(visit);
  }
  app.append(floorPanel);
  scene.background.setHex(0xdbe5dc);
  lamp(0, 2.99, 8.1, 0xffedd0);
  lamp(0, -1.05, -8.1, 0xffe5b8);
}
function lamp(x, y, z, color) {
  const light = new THREE.PointLight(color, 13, 9, 1.8);
  light.position.set(x, y, z);
  scene.add(light);
}
let view = "first",
  yaw = 0,
  pitch = study ? 0.02 : 0,
  drag = null,
  last = 0,
  time = 0,
  nearExit = false,
  followDistance = study ? 3.1 : 4.5;
let sound = { step() {}, state: () => ({ enabled: false }) };
const walk = createWalkMotion(),
  reduced = matchMedia("(prefers-reduced-motion: reduce)");
const touch = createTouchControls(renderer.domElement, {
  enabled: () => view !== "aerial",
  onLook: (dx, dy) => {
    yaw -= dx * 0.004;
    pitch = THREE.MathUtils.clamp(pitch + dy * 0.003, -0.7, 0.9);
  },
  onMove() {},
  onTap: pickExit,
});
function pause() {
  keys.clear();
  touch.reset();
  drag = null;
  walk.reset();
}
const timePanel = installTimePanel(
  document.querySelector(".interior-header div"),
  { indoor: true, onOpen: pause },
);
timePanel.addEventListener("close", () =>
  viewport.focus({ preventScroll: true }),
);
function setView(next) {
  if (
    !["first", "third", "aerial"].includes(next) ||
    (inspection && next !== "aerial")
  )
    return;
  pause();
  if (study && view !== "aerial" && !inspection)
    cutFloor = footing < studyKit.basementY / 2 ? "B1" : "1F";
  view = next;
  viewport.focus({ preventScroll: true });
  app.dataset.view = view;
  orbit.enabled = view === "aerial";
  room.ceiling.visible = view !== "aerial";
  if (study) {
    floorPanel.classList.toggle("cutaway", orbit.enabled);
    room.cutaway(orbit.enabled ? cutFloor : null);
    for (const b of floorPanel.querySelectorAll("[data-floor]"))
      b.setAttribute("aria-pressed", String(b.dataset.floor === cutFloor));
    if (view !== "aerial")
      camera.position.copy(player).add(new THREE.Vector3(0, 1.58, 0));
  }
  if (character) character.root.visible = view !== "first";
  document
    .querySelectorAll("[data-view]")
    .forEach((b) =>
      b.setAttribute("aria-pressed", String(b.dataset.view === view)),
    );
  if (orbit.enabled) {
    orbit.target.set(0, 0, 0);
    camera.position.set(18, 24, 20);
    if (study) fitStudy();
    orbit.update();
  }
}
function fitStudy() {
  const y = cutFloor === "B1" ? studyKit.basementY : 0;
  orbit.target.set(0, y, 0);
  camera.position
    .set(14, 35, 29)
    .multiplyScalar(1 / Math.min(1, camera.aspect * 1.23));
  camera.position.y += y;
}
document
  .querySelectorAll("button[data-view]")
  .forEach((b) => (b.onclick = () => setView(b.dataset.view)));
document.querySelector("#room-return").onclick = leaveInterior;
document
  .querySelector("#sound-toggle")
  .addEventListener("click", () => viewport.focus({ preventScroll: true }));
document.querySelector("#room-exit").onclick = leaveInterior;
function resize() {
  pause();
  quality.resize();
  renderer.setSize(viewport.clientWidth, viewport.clientHeight);
  camera.aspect = viewport.clientWidth / viewport.clientHeight;
  camera.updateProjectionMatrix();
  if (study && view === "aerial") {
    fitStudy();
    orbit.update();
  }
}
addEventListener("resize", resize);
addEventListener("blur", pause);
document.addEventListener("visibilitychange", () => {
  if (document.hidden) pause();
});
resize();
addEventListener("keydown", (e) => {
  if (timePanel.open) return;
  if (e.ctrlKey || e.metaKey || e.altKey) return;
  if (
    ["INPUT", "TEXTAREA", "BUTTON", "SELECT"].includes(
      document.activeElement?.tagName,
    )
  )
    return;
  if (
    [
      "Space",
      "ArrowUp",
      "ArrowDown",
      "ArrowLeft",
      "ArrowRight",
      "KeyE",
    ].includes(e.code)
  )
    e.preventDefault();
  keys.add(e.code);
  if (!e.repeat) {
    if (e.code === "Space" && !inspection) startJump(vertical);
    if (e.code === "KeyE" && nearExit) leaveInterior();
    if (/^Digit[123]$/.test(e.code))
      setView(["third", "first", "aerial"][Number(e.code.slice(-1)) - 1]);
  }
});
addEventListener("keyup", (e) => keys.delete(e.code));
renderer.domElement.addEventListener("pointerdown", (e) => {
  viewport.focus();
  drag = { x: e.clientX, y: e.clientY, startX: e.clientX, startY: e.clientY };
  if (view !== "aerial") renderer.domElement.setPointerCapture(e.pointerId);
});
renderer.domElement.addEventListener("pointermove", (e) => {
  if (!drag || view === "aerial") return;
  yaw -= (e.clientX - drag.x) * 0.004;
  pitch = THREE.MathUtils.clamp(
    pitch + (e.clientY - drag.y) * 0.003,
    -0.7,
    0.9,
  );
  drag.x = e.clientX;
  drag.y = e.clientY;
});
renderer.domElement.addEventListener("pointerup", (e) => {
  if (drag && Math.hypot(e.clientX - drag.startX, e.clientY - drag.startY) < 5)
    pickExit(e);
  drag = null;
});
renderer.domElement.addEventListener("pointercancel", pause);
viewport.addEventListener(
  "wheel",
  (e) => {
    if (view === "third") {
      e.preventDefault();
      followDistance = THREE.MathUtils.clamp(
        followDistance * Math.exp(e.deltaY * 0.001),
        2.5,
        8,
      );
    }
  },
  { passive: false },
);
function pickExit(e) {
  const r = renderer.domElement.getBoundingClientRect(),
    ray = new THREE.Raycaster();
  ray.setFromCamera(
    new THREE.Vector2(
      ((e.clientX - r.left) / r.width) * 2 - 1,
      (-(e.clientY - r.top) / r.height) * 2 + 1,
    ),
    camera,
  );
  const hit = ray.intersectObject(room.root, true).find((hit) => {
    for (let o = hit.object; o; o = o.parent) if (!o.visible) return false;
    return true;
  });
  if (hit?.object === room.exit) leaveInterior();
}
try {
  const response = await fetch(
    import.meta.env.BASE_URL + "viewer-profile.json",
  );
  if (!response.ok) throw new Error("Profile unavailable");
  const profile = await response.json();
  if (!inspection && profile.character?.asset_url) {
    const factory = await loadStudentFactory(
      sceneAssetUrl(import.meta.env.BASE_URL, profile.character.asset_url),
      profile.character,
    );
    scene.remove(character.root);
    character = factory();
    scene.add(character.root);
  }
  sound = createSound(
    profile.audio,
    import.meta.env.BASE_URL,
    document.querySelector("#sound-toggle"),
  );
  if (snapshot?.soundEnabled === false && sound.state().enabled)
    document.querySelector("#sound-toggle").click();
} catch (error) {
  console.warn("Classroom uses the fallback character", error);
}
if (character) character.root.rotation.y = yaw + Math.PI;
document.querySelector("#room-loading").hidden = true;
setView(inspection ? "aerial" : snapshot?.view === "third" ? "third" : "first");
viewport.focus();
const roomLight = createLighting(scene, document.getElementById("app"), {
  indoor: true,
});
renderer.setAnimationLoop((now) => {
  roomLight(now, campusTime(), "none", reduced.matches);
  const dt = Math.min((now - last) / 1000 || 0, 0.08);
  last = now;
  time += dt;
  const before = player.clone();
  const input = movementInput(
    (keys.has("KeyW") || keys.has("ArrowUp") ? 1 : 0) -
      (keys.has("KeyS") || keys.has("ArrowDown") ? 1 : 0),
    (keys.has("KeyD") || keys.has("ArrowRight") ? 1 : 0) -
      (keys.has("KeyA") || keys.has("ArrowLeft") ? 1 : 0),
    keys.has("ShiftLeft") || keys.has("ShiftRight"),
    view !== "aerial" ? touch.axes : undefined,
  );
  if (view !== "aerial") {
    const dx =
        (-Math.sin(yaw) * input.forward + Math.cos(yaw) * input.right) * dt,
      dz = (-Math.cos(yaw) * input.forward - Math.sin(yaw) * input.right) * dt,
      steps = Math.max(1, Math.ceil(Math.hypot(dx, dz) / 0.15));
    for (let i = 0; i < steps; i++) {
      if (study) {
        const nextX = room.ground(player.x + dx / steps, player.z, footing);
        if (nextX !== null) {
          player.x += dx / steps;
          footing = nextX;
        }
        const nextZ = room.ground(player.x, player.z + dz / steps, footing);
        if (nextZ !== null) {
          player.z += dz / steps;
          footing = nextZ;
        }
        continue;
      }
      if (!room.blocked(player.x + dx / steps, player.z))
        player.x += dx / steps;
      if (!room.blocked(player.x, player.z + dz / steps))
        player.z += dz / steps;
    }
  }
  stepVertical(player, vertical, dt, footing);
  if (study) {
    const level =
      view === "aerial"
        ? cutFloor
        : footing === 0
          ? "1F"
          : footing === studyKit.basementY
            ? "B1"
            : "↕";
    if (floorPanel.dataset.current !== level) {
      floorPanel.dataset.current = level;
      floorPanel.querySelector("b").textContent = level;
      floorPanel.querySelector("span").textContent =
        level === "1F" ? "Lobby" : level === "B1" ? "Lower gallery" : "Stairs";
    }
    if (player.y > footing + 1.57) {
      player.y = footing + 1.57;
      vertical.velocity = Math.min(0, vertical.velocity);
    }
  }
  const travelled = Math.hypot(player.x - before.x, player.z - before.z),
    motion = walk.update(dt, travelled, {
      grounded: vertical.grounded,
      enabled: view !== "aerial",
      running: travelled / Math.max(dt, 0.001) > RUN_THRESHOLD,
      reducedMotion: reduced.matches,
      motionLevel: snapshot?.motionLevel ?? 1,
    });
  if (motion.step) sound.step();
  if (character) character.root.position.copy(player);
  if (character && travelled > 0.0001)
    character.root.rotation.y = Math.atan2(
      player.x - before.x,
      player.z - before.z,
    );
  character?.animate(time, travelled > 0.0001 && vertical.grounded, motion);
  const eye = player
    .clone()
    .add(
      new THREE.Vector3(
        view === "first" ? motion.bobX : 0,
        1.58 + (view === "first" ? motion.bobY : 0),
        0,
      ),
    );
  if (view === "aerial") orbit.update();
  else if (view === "first") {
    camera.position.copy(eye);
    camera.rotation.set(-pitch, yaw, 0, "YXZ");
  } else {
    const desired = eye
      .clone()
      .add(
        new THREE.Vector3(
          Math.sin(yaw) * followDistance,
          1 + pitch * 3,
          Math.cos(yaw) * followDistance,
        ),
      );
    if (study) {
      desired.y = THREE.MathUtils.clamp(
        desired.y,
        footing + 0.65,
        footing + 3.15,
      );
      room.clampCamera(eye, desired);
    } else {
      desired.x = THREE.MathUtils.clamp(desired.x, -11.7, 11.7);
      desired.z = THREE.MathUtils.clamp(desired.z, -8.7, 8.7);
      desired.y = THREE.MathUtils.clamp(desired.y, 0.6, 3.9);
    }
    camera.position.lerp(desired, 1 - Math.exp(-dt * 12));
    if (study) room.clampCamera(eye, camera.position);
    camera.lookAt(eye);
  }
  nearExit =
    !inspection &&
    (study
      ? view !== "aerial" && room.nearExit(player)
      : Math.hypot(player.x, player.z - 8.8) < 3 && player.y < 1);
  document.querySelector("#room-exit").hidden = !nearExit;
  quality.frame(
    now,
    timePanel.open || qualityHost.contains(document.activeElement),
  );
  renderer.render(scene, camera);
  if (!document.hidden)
    frameProfile?.frame(now, "interior", view, renderer.info, 0);
});
window.__interior = {
  getState: () => ({
    ready: true,
    campusTime: campusTime(),
    buildingId,
    template,
    ...(study && {
      studyFloor: floorPanel.dataset.current,
      footing,
      illustrative: true,
    }),
    view,
    player: inspection ? null : player.toArray(),
    inspectionMode: inspection,
    heroPresent: !!character,
    outsidePlayer: inspection ? snapshot?.player || null : null,
    nearExit,
    campusLoaded: false,
    finishKit: Boolean(finishKit(buildingId)),
    roomMeshes: room.root.children.length,
    drawCalls: renderer.info.render.calls,
    quality: quality.state(),
    triangles: renderer.info.render.triangles,
  }),
  setView,
};
