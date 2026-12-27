// SPDX-License-Identifier: Apache-2.0
// Opt-in, bounded telemetry for local performance checks. All times are in
// the document's performance time domain, never the simulation's capped dt.
function ring(capacity) {
  const items = new Array(capacity);
  let next = 0,
    length = 0;
  return {
    push(value) {
      items[next] = value;
      next = (next + 1) % capacity;
      length = Math.min(capacity, length + 1);
    },
    copy() {
      return Array.from({ length }, (_, i) => ({
        ...items[(next - length + i + capacity) % capacity],
      }));
    },
  };
}

export function createFrameProfile(capacity = 7200) {
  const frames = ring(capacity),
    events = ring(512);
  let previous;
  return {
    interrupt() {
      previous = undefined;
    },
    frame(now, stage, view, info, activity) {
      const elapsed = now - previous;
      previous = now;
      if (!(elapsed > 0 && Number.isFinite(elapsed))) return;
      frames.push({
        at: now,
        stage,
        view,
        ms: elapsed,
        activity,
        calls: info.render.calls,
        triangles: info.render.triangles,
        geometries: info.memory.geometries,
        textures: info.memory.textures,
      });
    },
    event(kind, start, end, detail) {
      events.push({ kind, at: start, ms: end - start, detail });
    },
    snapshot() {
      const samples = frames.copy();
      const sorted = samples.map((row) => row.ms).sort((a, b) => a - b);
      const count = sorted.length;
      return {
        count,
        fps: count
          ? (count * 1000) / sorted.reduce((sum, v) => sum + v, 0)
          : null,
        p95Ms: sorted[Math.ceil(count * 0.95) - 1] ?? null,
        longestMs: sorted.at(-1) ?? null,
        over100Ms: sorted.filter((v) => v > 100).length,
        frames: samples,
        events: events.copy(),
      };
    },
  };
}

export function installFrameProfile() {
  if (new URLSearchParams(location.search).get("perf") !== "1") return null;
  const profile = createFrameProfile();
  document.addEventListener("visibilitychange", profile.interrupt);
  window.__campusPerf = { snapshot: profile.snapshot };
  return profile;
}
