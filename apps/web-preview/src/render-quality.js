// SPDX-License-Identifier: Apache-2.0
// The control changes only the WebGL drawing buffer. World state, HUD and
// explicit shadow, activity and motion settings have independent lifetimes.
const levels = ["smooth", "balanced", "fine"];
const modes = ["auto", ...levels];
const storageKey = "opencampus:render-quality:v1";
const windowMs = 1500;
const cooldownMs = 6000;

export function renderRatio(level, dpr) {
  const native = Number.isFinite(dpr) && dpr > 0 ? dpr : 1;
  if (level === "smooth") return Math.min(native * 0.72, 1);
  if (level === "balanced") return Math.min(native * 0.9, 1.5);
  return Math.min(native, 2);
}

export function createQualityController(initial, coarse) {
  let mode = modes.includes(initial) ? initial : "auto";
  const targetFps = coarse ? 30 : 60;
  const budget = 1000 / targetFps;
  let index = mode === "auto" ? (coarse ? 1 : 2) : levels.indexOf(mode);
  let previous,
    elapsed = 0,
    count = 0,
    late = 0,
    streak = 0,
    resume = 0;
  function interrupt() {
    previous = undefined;
    elapsed = count = late = streak = 0;
  }
  return {
    get mode() {
      return mode;
    },
    get level() {
      return levels[index];
    },
    targetFps,
    interrupt,
    select(next) {
      if (!modes.includes(next) || next === mode) return false;
      mode = next;
      // Returning to Auto keeps the current scale until samples warrant a change.
      if (next !== "auto") index = levels.indexOf(next);
      interrupt();
      resume = 0;
      return true;
    },
    sample(now) {
      if (mode !== "auto" || now < resume) return;
      const dt = now - previous;
      previous = now;
      if (!Number.isFinite(dt)) return;
      if (dt <= 0 || dt > 1000) {
        interrupt();
        return;
      }
      elapsed += dt;
      count++;
      if (dt > 1.25 * budget) late++;
      if (elapsed < windowMs) return;

      // A single expensive installation must not drive a scale change. At
      // VSync, healthy frames can sit exactly on the target budget.
      const pressure = late >= 2 && late / count >= 0.25;
      const healthy = late / count < 0.05 && elapsed / count <= budget * 1.08;
      if (pressure && index > 0) streak = Math.min(0, streak) - 1;
      else if (healthy && index < levels.length - 1)
        streak = Math.max(0, streak) + 1;
      else streak = 0;
      elapsed = count = late = 0;
      if (streak > -2 && streak < 4) return;
      const down = streak < 0;
      index += down ? -1 : 1;
      interrupt();
      resume = now + cooldownMs;
      return down ? "pressure" : "recovery";
    },
  };
}

function readMode() {
  try {
    return localStorage.getItem(storageKey);
  } catch {
    return null;
  }
}

export function installRenderQuality(renderer, host, profile) {
  const control = createQualityController(
    readMode(),
    matchMedia("(pointer: coarse)").matches,
  );
  const select = document.createElement("select");
  select.id = "render-quality";
  select.setAttribute("aria-label", "Render quality");
  const label = (value) => value[0].toUpperCase() + value.slice(1);
  for (const mode of modes) select.add(new Option(label(mode), mode));
  select.value = control.mode;
  host.append(select);
  const status = document.querySelector("#quality-status");
  let reason = "initial";
  function apply(why) {
    const scale = renderRatio(control.level, devicePixelRatio);
    const changed = renderer.getPixelRatio() !== scale;
    if (changed) renderer.setPixelRatio(scale);
    const description =
      control.mode === "auto"
        ? `${label(control.level)} · ${control.targetFps} FPS target`
        : `Locked · ${Math.round((scale / devicePixelRatio) * 100)}% render scale`;
    if (status) status.textContent = description;
    select.title = `Render quality · ${label(control.mode)} · ${description}`;
    if (!changed && why === "viewport") return;
    reason = why;
    if (profile) {
      const at = performance.now();
      profile.event(
        "quality",
        at,
        at,
        `${control.mode}:${control.level}:${why}`,
      );
    }
  }
  select.addEventListener("change", () => {
    if (!control.select(select.value)) return;
    try {
      localStorage.setItem(storageKey, control.mode);
    } catch {
      // Storage can be denied in embedded/private browsers. Keep this page usable.
    }
    apply("selection");
  });
  document.addEventListener("visibilitychange", control.interrupt);
  renderer.domElement.addEventListener("webglcontextlost", control.interrupt);
  renderer.domElement.addEventListener(
    "webglcontextrestored",
    control.interrupt,
  );
  apply("initial");
  return {
    resize() {
      control.interrupt();
      apply("viewport");
    },
    frame(now, suspended) {
      if (suspended || document.hidden) {
        control.interrupt();
        return;
      }
      const why = control.sample(now);
      if (why) apply(why);
    },
    state: () => ({
      mode: control.mode,
      level: control.level,
      targetFps: control.targetFps,
      pixelRatio: renderer.getPixelRatio(),
      reason,
    }),
  };
}
