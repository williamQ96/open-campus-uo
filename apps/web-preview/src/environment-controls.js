// SPDX-License-Identifier: Apache-2.0
import { initialSeason, seasons } from "./daylight.js";
import "./environment.css";

const rays =
  '<path d="M12 2v2m0 16v2M2 12h2m16 0h2M5 5l1.5 1.5m11 11L19 19M5 19l1.5-1.5m11-11L19 5"/>';
const icons = {
  day: '<circle cx="12" cy="12" r="4.6"/>' + rays,
  night:
    '<path d="M19.9 14.9A8.65 8.65 0 0 1 9.2 4 8.72 8.72 0 1 0 19.9 14.9Z"/><path d="M17 3v6m-3-3h6"/>',
  none: '<circle cx="12" cy="12" r="8.5"/><path d="m6 18 12-12"/>',
  spring:
    '<path d="M9.3 7a3.1 3.1 0 1 1 5.4 0 3 3 0 1 1 1.8 5.2 3 3 0 1 1-4.5 3 3 3 0 1 1-4.5-3 3 3 0 1 1 1.8-5.2Z"/><circle cx="12" cy="10.5" r="1.8"/><path d="M12 15v7l4-2"/>',
  summer:
    '<path d="M2 17h20M5 21h14M6 14a6 6 0 0 1 12 0M12 2v3M4 6l2 2M1 12h2M20 6l-2 2m3 4h2"/>',
  fall: '<path d="M20 3C16 6 5 3 4 14a6 6 0 0 0 7 6C22 18 19 9 20 3ZM3 22 15 10m-6 6v-5m2 3h4"/>',
  winter:
    '<path d="M12 2v20M3.3 7l17.4 10M3.3 17 20.7 7M9 4l3 3 3-3M9 20l3-3 3 3M4 11l4-1-1-4m10 12-1-4 4-1M4 13l4 1-1 4m10-12-1 4 4 1"/>',
  open: '<path d="M2 17h20M5 20h14M6 14a6 6 0 0 1 12 0M12 2v3M4 6l2 2M1 12h2M20 6l-2 2m3 4h2"/>',
  close: '<path d="M5 12h14"/>',
};
const glyph = (k) =>
  '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-linecap="round" stroke-linejoin="round" stroke-width="1.7" aria-hidden="true">' +
  icons[k] +
  "</svg>";
function choice(id, label, group) {
  return (
    '<button type="button" data-' +
    group +
    '="' +
    id +
    '" title="' +
    label +
    '" aria-pressed="false">' +
    glyph(id) +
    "<span>" +
    label +
    "</span></button>"
  );
}
export function installEnvironmentControls(app, panel) {
  const host = document.createElement("section");
  host.className = "environment";
  host.setAttribute("aria-label", "Environment");
  const small = matchMedia(
    "(max-width: 1000px), (max-height: 665px), (pointer: coarse)",
  );
  host.innerHTML = `<button class="env-open" type="button" aria-label="Day, night and seasons" aria-controls="environment-options">${glyph("open")}</button>
 <div id="environment-options">
 <div class="env-head"><strong>Environment</strong><button type="button" aria-label="Collapse environment">${glyph("close")}</button></div>
 <div role="group" aria-label="Light" class="env-light">${choice("day", "Day", "light")}${choice("night", "Night", "light")}</div>
 <div role="group" aria-label="Season" class="env-season">${seasons.map((id, i) => choice(id, ["None", "Spring", "Summer", "Fall", "Winter"][i], "season")).join("")}</div></div>`;
  app.append(host);
  const opener = host.querySelector(".env-open"),
    settings = host.querySelector("#environment-options");
  let selected = initialSeason(
    new URLSearchParams(location.search).get("return") === "1",
  );
  let night;
  function expand(open) {
    opener.hidden = open;
    opener.setAttribute("aria-expanded", String(open));
    settings.hidden = !open;
  }
  expand(!small.matches);
  small.addEventListener("change", () => expand(!small.matches));
  opener.onclick = () => {
    expand(true);
    host
      .querySelector("[data-light][aria-pressed=true]")
      ?.focus({ preventScroll: true });
  };
  host.querySelector(".env-head button").onclick = () => {
    expand(false);
    opener.focus({ preventScroll: true });
  };
  function season(value) {
    selected = value;
    for (const b of host.querySelectorAll("[data-season]"))
      b.setAttribute("aria-pressed", String(b.dataset.season === value));
    try {
      sessionStorage.setItem("opencampus:season", value);
    } catch {
      /* storage is optional */
    }
  }
  season(selected);
  host.addEventListener("click", (e) => {
    const b = e.target.closest("button");
    if (!b) return;
    if (b.dataset.light)
      panel.dispatchEvent(
        new CustomEvent("campus-preset", {
          detail: b.dataset.light === "day" ? "12:00" : "23:00",
        }),
      );
    if (b.dataset.season) season(b.dataset.season);
  });
  host.addEventListener("keydown", (e) => {
    if (e.key === "Escape" && !settings.hidden) {
      e.stopPropagation();
      expand(false);
      opener.focus({ preventScroll: true });
    }
  });
  document.addEventListener(
    "pointerdown",
    (e) => {
      if (small.matches && !host.contains(e.target)) expand(false);
    },
    true,
  );
  return {
    get season() {
      return selected;
    },
    update(isNight) {
      if (night === isNight) return;
      night = isNight;
      for (const b of host.querySelectorAll("[data-light]"))
        b.setAttribute(
          "aria-pressed",
          String(b.dataset.light === (night ? "night" : "day")),
        );
      opener.innerHTML = glyph(night ? "night" : "open");
    },
  };
}
