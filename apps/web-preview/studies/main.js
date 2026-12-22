import "@fontsource-variable/dm-sans";
import "@fontsource/ibm-plex-mono/latin-400.css";
import "./style.css";
import { visibleStudies } from "./scope.js";
import * as THREE from "three";
import { OrbitControls } from "three/addons/controls/OrbitControls.js";
import { GLTFLoader } from "three/addons/loaders/GLTFLoader.js";

const el = (id) => document.getElementById(id);
const canvas = document.querySelector("canvas");
const list = el("list"),
  search = el("search"),
  filter = el("filter"),
  notice = el("notice");
const views = [...document.querySelectorAll("[data-view]")];
let catalog = [],
  visible = [],
  selected,
  root,
  seq = 0,
  renderer,
  camera,
  controls,
  center,
  box,
  scene;
const loader = new GLTFLoader();
function message(text = "") {
  notice.textContent = text;
  notice.hidden = !text;
}
function draw() {
  renderer.render(scene, camera);
}
function setup() {
  renderer = new THREE.WebGLRenderer({ canvas, antialias: true, alpha: true });
  renderer.setPixelRatio(Math.min(2, window.devicePixelRatio || 1));
  scene = new THREE.Scene();
  scene.add(new THREE.HemisphereLight(0xfffdf7, 0xcfd9db, 1.85));
  for (const [position, color, intensity] of [
    [[4, 7, 5], 0xfff7e9, 2.15],
    [[-4, 3, -6], 0xe6f2ff, 1.15],
  ]) {
    const light = new THREE.DirectionalLight(color, intensity);
    light.position.set(...position);
    scene.add(light);
  }
  camera = new THREE.OrthographicCamera(-1, 1, 1, -1, 0.001, 500);
  controls = new OrbitControls(camera, canvas);
  controls.enablePan = false;
  controls.minZoom = 0.4;
  controls.maxZoom = 12;
  controls.addEventListener("change", draw);
  controls.addEventListener("start", () =>
    views.forEach((b) => b.setAttribute("aria-pressed", "false")),
  );
  new ResizeObserver(() => frame()).observe(canvas);
}
function frame() {
  const w = canvas.clientWidth,
    h = canvas.clientHeight;
  if (!w || !h || !renderer) return;
  renderer.setSize(w, h, false);
  if (!root) return;
  camera.updateMatrixWorld();
  let x = 0,
    y = 0;
  for (const a of [box.min.x, box.max.x])
    for (const b of [box.min.y, box.max.y])
      for (const c of [box.min.z, box.max.z]) {
        const pt = new THREE.Vector3(a, b, c).applyMatrix4(
          camera.matrixWorldInverse,
        );
        x = Math.max(x, Math.abs(pt.x));
        y = Math.max(y, Math.abs(pt.y));
      }
  const padY = Math.max(
    el("building").offsetHeight + 72,
    Math.min(h * 0.23, 112),
  );
  const half = Math.max(
    (y * h) / Math.max(70, h - 2 * padY),
    (x * h) / (w * 0.84),
    0.02,
  );
  camera.top = half;
  camera.bottom = -half;
  camera.right = (half * w) / h;
  camera.left = -camera.right;
  camera.updateProjectionMatrix();
  draw();
}
function view(name) {
  if (!root) return;
  const vector = {
    home: [0.83, 0.42, 1.65],
    front: [0, 0, 1],
    back: [0, 0, -1],
    side: [1, 0, 0],
  }[name];
  camera.position
    .copy(center)
    .addScaledVector(
      new THREE.Vector3(...vector).normalize(),
      Math.max(5, box.getSize(new THREE.Vector3()).length() * 3),
    );
  controls.target.copy(center);
  camera.zoom = 1;
  controls.update();
  frame();
  views.forEach((b) =>
    b.setAttribute("aria-pressed", String(name === b.dataset.view)),
  );
}
function dispose(model) {
  model?.traverse((o) => {
    if (o.isMesh) {
      o.geometry.dispose();
      for (const m of [].concat(o.material)) {
        for (const tex of Object.values(m))
          if (tex?.isTexture) {
            tex.dispose();
            tex.image?.close?.();
          }
        m.dispose();
      }
    }
  });
}
function highlight(scroll) {
  for (const b of list.querySelectorAll("button")) {
    const active = b.value === selected?.id;
    b.setAttribute("aria-current", String(active));
    if (active && scroll) b.scrollIntoView({ block: "nearest" });
  }
}
async function select(row, scroll = false) {
  if (!row) return;
  const current = ++seq;
  selected = row;
  highlight(scroll);
  history.replaceState(null, "", "#" + row.id);
  el("building").textContent = row.building;
  el("label").textContent = row.title + " / " + row.id;
  el("dimensions").textContent = "";
  const url =
    "../studies/models/" + row.id + ".glb?v=" + row.sha256.slice(0, 12);
  el("download").href = url;
  el("download").download = row.id + ".glb";
  el("download").hidden = false;
  const low = el("distance-download");
  low.hidden = !row.distance;
  if (row.distance) {
    low.href =
      "../studies/distance/" +
      row.id +
      ".glb?v=" +
      row.distance.sha256.slice(0, 12);
    low.download = row.id + "-distance.glb";
  } else low.removeAttribute("href");
  message("Loading model…");
  canvas.style.visibility = "hidden";
  try {
    if (!renderer) setup();
    const { scene: model } = await loader.loadAsync(url);
    if (current !== seq) {
      dispose(model);
      return;
    }
    if (root) {
      scene.remove(root);
      dispose(root);
    }
    root = model;
    scene.add(root);
    box = new THREE.Box3().setFromObject(root);
    center = box.getCenter(new THREE.Vector3());
    const [x, y, z] = box
      .getSize(new THREE.Vector3())
      .toArray()
      .map((v) => v.toFixed(2));
    el("dimensions").textContent = x + " × " + y + " × " + z + " m · W × H × D";
    view("home");
    canvas.style.visibility = "visible";
    message();
  } catch (error) {
    if (current === seq)
      message("Preview unavailable. Download the GLB or select another model.");
    console.error(error);
  }
}
function refresh() {
  const q = search.value.trim().toLowerCase();
  visible = catalog.filter(
    (r) =>
      (!filter.value || r.type === filter.value) &&
      [r.building, r.buildingId, r.title, r.id]
        .join(" ")
        .toLowerCase()
        .includes(q),
  );
  list.replaceChildren();
  for (const row of visible) {
    const b = document.createElement("button"),
      sub = document.createElement("small");
    b.className = "row";
    b.value = row.id;
    b.textContent = row.building;
    sub.textContent = row.title + " · " + row.id;
    b.append(sub);
    list.append(b);
  }
  el("count").textContent = visible.length + " / " + catalog.length;
  el("prev").disabled = el("next").disabled = visible.length < 2;
  if (!visible.length) {
    const p = document.createElement("p");
    p.textContent = "No matches. Try another building or model type.";
    list.append(p);
  } else if (!visible.includes(selected)) select(visible[0]);
  highlight(true);
}
function step(delta) {
  select(
    visible[
      (visible.indexOf(selected) + delta + visible.length) % visible.length
    ],
    true,
  );
}
async function start() {
  const response = await fetch("../studies/catalog.json");
  if (!response.ok) throw new Error("Catalog unavailable");
  catalog = visibleStudies(await response.json());
  for (const type of new Set(catalog.map((r) => r.type)))
    filter.add(new Option(type, type));
  list.onclick = (event) => {
    const button = event.target.closest("button");
    if (button) select(visible.find((r) => r.id === button.value));
  };
  el("prev").onclick = () => step(-1);
  el("next").onclick = () => step(1);
  for (const b of views) b.onclick = () => view(b.dataset.view);
  search.oninput = filter.onchange = refresh;
  const building = new URLSearchParams(location.search).get("building");
  if (building && catalog.some((row) => row.buildingId === building))
    search.value = building;
  const preferred =
    catalog.find(
      (r) =>
        r.id === location.hash.slice(1) &&
        (!search.value || r.buildingId === search.value),
    ) ||
    catalog.find((r) => r.buildingId === search.value) ||
    catalog.find((r) => r.id === "backtrim-087") ||
    catalog[0];
  selected = preferred;
  refresh();
  await select(preferred, true);
}
start().catch(() =>
  message("Could not load the model catalog. Reload to try again."),
);
