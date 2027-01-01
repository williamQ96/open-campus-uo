// SPDX-License-Identifier: Apache-2.0
import { campusTime, campusTimeline, previewRates } from "./campus-time.js";
import { daylight } from "./daylight.js";
import "./time-panel.css";

const key = "opencampus:timeline:v1";

export function installTimePanel(
  host,
  { indoor = false, onOpen, getPeople } = {},
) {
  const trigger = document.createElement("button");
  trigger.type = "button";
  trigger.className = indoor
    ? "time-trigger compact"
    : "time-trigger setting-row";
  trigger.setAttribute("aria-haspopup", "dialog");
  trigger.setAttribute("aria-label", "Eugene campus time");
  trigger.innerHTML = `<span class="time-title">Eugene time</span><span class="time-current"></span>`;
  host.append(trigger);
  let shortcut;
  if (!indoor) {
    shortcut = document.createElement("button");
    shortcut.type = "button";
    shortcut.className = "time-shortcut";
    shortcut.setAttribute("aria-haspopup", "dialog");
    shortcut.setAttribute("aria-label", "Open campus clock");
    document.querySelector(".header-actions").before(shortcut);
  }
  const panel = document.createElement("dialog");
  panel.className = "time-panel";
  panel.setAttribute("aria-labelledby", "time-heading");
  panel.innerHTML = `<form novalidate>
    <header><h2 id="time-heading">Campus time</h2><button type="button" class="time-close" aria-label="Close campus time">×</button></header>
    <div class="time-display">
      <div><span>Eugene, Oregon</span><b class="time-mode"></b></div>
      <time></time>
      <small></small>
    </div>
    <div class="time-inputs">
      <label>Date<input type="date" required min="1900-01-01" max="2099-12-31" /></label>
      <label>Local time<input type="time" required step="60" /></label>
    </div>
    <fieldset><legend>Preview speed</legend>${previewRates.map((rate) => `<label><input type="radio" name="rate" value="${rate}"/><span>${rate}×</span></label>`).join("")}</fieldset>
    ${indoor ? "" : '<p class="time-note" id="campus-population" hidden></p>'}
    <p class="time-note">Lighting follows Eugene time. Preview speed changes the clock, not how fast you walk.</p>
    <p role="status"></p>
    <div class="time-actions"><button type="button" class="time-live">Back to live</button><button type="submit">Start preview</button></div>
  </form>`;
  document.body.append(panel);
  const find = (q) => panel.querySelector(q);
  const form = find("form"),
    date = find('[type="date"]'),
    time = find('[type="time"]');
  const message = find('[role="status"]'),
    current = trigger.querySelector(".time-current");
  const returning = new URLSearchParams(location.search).get("return") === "1";
  // A fresh outdoor visit always opens in daylight. A trip through an
  // interior preserves a deliberately selected preview or live clock.
  if (indoor || returning) {
    try {
      campusTimeline.restore(JSON.parse(sessionStorage.getItem(key)));
    } catch {
      campusTimeline.live();
    }
  } else {
    campusTimeline.live();
    const now = campusTime();
    if (now.date && daylight(now).night > 0)
      campusTimeline.select(now.date, "12:00", 1);
    save();
  }
  function save() {
    const snapshot = campusTimeline.snapshot();
    try {
      if (snapshot) sessionStorage.setItem(key, JSON.stringify(snapshot));
      else sessionStorage.removeItem(key);
    } catch {
      /* The current page still supports preview without storage. */
    }
  }
  function render() {
    const c = campusTime();
    const preview = c.mode === "preview";
    const state = preview
      ? `Preview · ${c.rate}×`
      : c.date
        ? "Live"
        : "Unavailable";
    const label = c.date ? c.time.slice(0, 5) : "—";
    const text = indoor
      ? `${label} · ${preview ? c.rate + "×" : state}`
      : `${label} · ${state}`;
    if (current.textContent !== text) current.textContent = text;
    if (shortcut) {
      const compact = "Eugene · " + text;
      if (shortcut.textContent !== compact) shortcut.textContent = compact;
      shortcut.classList.toggle("is-preview", preview);
    }
    trigger.classList.toggle("is-preview", preview);
    trigger.title = "Eugene time · " + text;
    if (!panel.open) return;
    panel.classList.toggle("is-preview", preview);
    find(".time-mode").textContent = state;
    find("time").textContent = c.time ?? "—";
    find("small").textContent = c.date
      ? c.weekday + " · " + c.date + " · Pacific time"
      : "Eugene time zone unavailable";
    const people = getPeople?.();
    if (Number.isInteger(people)) {
      const row = find("#campus-population");
      row.hidden = false;
      row.textContent =
        people +
        (people === 1 ? " person" : " people") +
        " on campus · Busier from 8 am, quieter after 6 pm.";
    }
    find(".time-live").disabled = !preview;
    find('[type="submit"]').disabled = !c.date;
    find('[type="submit"]').textContent = preview
      ? "Update preview"
      : "Start preview";
  }
  function sync() {
    const clock = campusTime();
    date.value = clock.date ?? "";
    time.value = clock.time?.slice(0, 5) ?? "";
    form.elements.rate.value = String(clock.rate ?? 1);
    message.textContent = "";
    render();
  }
  function openClock() {
    onOpen?.();
    panel.showModal();
    sync();
  }
  panel.addEventListener("campus-preset", ({ detail }) => {
    if (!["12:00", "23:00"].includes(detail)) return;
    campusTimeline.select(campusTime().date, detail, 1);
    save();
    sync();
  });
  trigger.addEventListener("click", openClock);
  shortcut?.addEventListener("click", openClock);
  find(".time-close").onclick = () => {
    panel.close();
    // A native dialog returns focus to its button until the asynchronous
    // close event. Route the very next movement key to the room instead.
    if (indoor)
      document.getElementById("viewport")?.focus({ preventScroll: true });
  };
  form.onsubmit = (event) => {
    event.preventDefault();
    if (
      !date.validity.valid ||
      !time.validity.valid ||
      !campusTimeline.select(
        date.value,
        time.value,
        Number(form.elements.rate.value),
      )
    ) {
      campusTimeline.live();
      message.textContent =
        "This time is unavailable in Eugene. The clock is live.";
    } else {
      message.textContent = "";
    }
    save();
    render();
  };
  find(".time-live").onclick = () => {
    campusTimeline.live();
    save();
    sync();
  };
  function suspend() {
    campusTimeline.pause();
    save();
  }
  document.addEventListener("visibilitychange", () => {
    if (document.hidden) suspend();
    else {
      campusTimeline.resume();
      render();
    }
  });
  window.addEventListener("pagehide", suspend);
  if (document.hidden) campusTimeline.pause();
  render();
  const timer = setInterval(() => {
    if (!document.hidden) render();
  }, 500);
  window.addEventListener("pagehide", () => clearInterval(timer), {
    once: true,
  });
  return panel;
}
