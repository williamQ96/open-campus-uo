// SPDX-License-Identifier: Apache-2.0
import { sceneAssetUrl } from "./presentation.js";

export function createSound(config, base, button) {
  if (!config?.music_url)
    return { step() {}, state: () => ({ enabled: false, configured: false }) };
  const AudioContext = window.AudioContext || window.webkitAudioContext;
  const url = sceneAssetUrl(base, config.music_url);
  let enabled = true,
    unavailable = false,
    context,
    music,
    buffer,
    steps = 0;
  const audible = () => enabled && !document.hidden;
  const playing = () => audible() && !!music && context?.state === "running";

  function paint() {
    button.hidden = false;
    button.setAttribute("aria-pressed", String(enabled));
    button.setAttribute("aria-label", enabled ? "Mute sound" : "Enable sound");
    button.dataset.muted = String(!enabled);
    button.title = !enabled
      ? "Sound off"
      : unavailable
        ? "Sound unavailable"
        : context?.state !== "running"
          ? "Sound on · starts after interaction"
          : music
            ? "Sound on"
            : "Loading music…";
  }

  async function decode(path) {
    const response = await fetch(path, { priority: "low" });
    if (!response.ok) throw new Error("Audio unavailable");
    return context.decodeAudioData(await response.arrayBuffer());
  }

  async function prepare() {
    if (config.footstep_url)
      decode(sceneAssetUrl(base, config.footstep_url))
        .then((sample) => {
          buffer = sample;
        })
        .catch(() => {});
    try {
      // One decoded cycle, including the wrapped room tail. Loop on the
      // audio clock so a busy render frame cannot delay the downbeat.
      const track = await decode(url);
      const gain = context.createGain();
      gain.gain.value = 0.15;
      gain.connect(context.destination);
      music = context.createBufferSource();
      music.buffer = track;
      music.loop = true;
      music.connect(gain);
      music.start();
    } catch {
      music = null;
      unavailable = true;
    }
    paint();
  }

  function sync() {
    if (!audible()) {
      context?.suspend().catch(() => {});
    } else {
      try {
        if (!context) {
          context = new AudioContext();
          context.onstatechange = paint;
          void prepare();
        }
        context.resume().catch(paint);
      } catch {
        unavailable = true;
      }
    }
    paint();
  }
  function gesture(event) {
    if (
      event.target.closest?.("#sound-toggle") ||
      !audible() ||
      context?.state === "running"
    )
      return;
    sync();
  }
  document.addEventListener("pointerdown", gesture, { capture: true });
  document.addEventListener("keydown", gesture, { capture: true });
  document.addEventListener("visibilitychange", sync);
  button.addEventListener("click", () => {
    enabled = !enabled;
    sync();
  });
  sync();
  return {
    step() {
      if (!audible() || context?.state !== "running" || !buffer) return;
      const source = context.createBufferSource(),
        gain = context.createGain();
      source.buffer = buffer;
      source.playbackRate.value = 0.94 + (steps % 3) * 0.055;
      gain.gain.value = 0.24;
      source.connect(gain);
      gain.connect(context.destination);
      source.onended = () => {
        source.disconnect();
        gain.disconnect();
      };
      source.start();
      steps++;
    },
    state: () => ({
      configured: true,
      enabled,
      waiting: enabled && !unavailable && context?.state !== "running",
      unavailable,
      musicPlaying: playing(),
      loopSeconds: music?.buffer.duration ?? 0,
      stepsPlayed: steps,
      context: context?.state || "locked",
    }),
  };
}
