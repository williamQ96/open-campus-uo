import { test, expect } from "@playwright/test";
import { readFileSync } from "node:fs";
const directory = JSON.parse(
  readFileSync(new URL("../../data/academic-programs.json", import.meta.url)),
);

const state = (page) => page.evaluate(() => window.__campus.getState());
const search = (page) =>
  page.getByRole("combobox", { name: "Search buildings" });
async function awaitTour(page, mode) {
  await expect
    .poll(async () => (await state(page)).tour, { timeout: 90000 })
    .toBe(mode);
}
async function checkOrbit(page) {
  const first = await state(page);
  await expect
    .poll(async () => {
      const next = await state(page);
      return Math.hypot(...next.camera.map((a, i) => a - first.camera[i]));
    })
    .toBeGreaterThan(0.1);
  const last = await state(page);
  expect(last.orbitTarget).toEqual(first.orbitTarget);
  expect(last.camera[1]).toBeCloseTo(first.camera[1], 5);
  const range = (s) =>
    Math.hypot(...s.camera.map((a, i) => a - s.orbitTarget[i]));
  expect(range(last)).toBeCloseTo(range(first), 5);
}
test.beforeEach(async ({ page }) => {
  test.setTimeout(180000);
  await page.route(
    (url) => !["localhost", "127.0.0.1"].includes(url.hostname),
    (route) => route.abort(),
  );
  await page.goto("/", { waitUntil: "domcontentloaded" });
  await page.waitForFunction(() => window.__campus?.getState().ready);
});
test("campus and program tours ignore hover and stop on deliberate input", async ({
  page,
}, testInfo) => {
  await awaitTour(page, "campus");
  await checkOrbit(page);
  await page.mouse.move(300, 240);
  expect((await state(page)).tour).toBe("campus");
  await page.mouse.down({ button: "right" });
  await page.mouse.up({ button: "right" });
  await awaitTour(page, null);
  const stopped = await state(page);
  await page.evaluate(
    () =>
      new Promise((resolve) =>
        requestAnimationFrame(() => requestAnimationFrame(() => resolve())),
      ),
  );
  expect((await state(page)).camera).toEqual(stopped.camera);
  const input = search(page);
  await input.fill("psychology");
  const options = page.getByRole("option");
  await expect(options.first()).toContainText("Straub Hall");
  await expect(options.first()).toContainText("Psychology");
  await expect(options.nth(1)).toContainText("HEDCO");
  await page.screenshot({ path: testInfo.outputPath("psychology.png") });
  await input.press("Enter");
  await awaitTour(page, "building");
  const focused = await state(page);
  expect(focused.selectedBuilding).toBe("roof-5ded2bf0");
  const [x, y, z] = focused.camera.map((a, i) => a - focused.orbitTarget[i]);
  expect(Math.atan2(y, Math.hypot(x, z))).toBeCloseTo(Math.PI / 4, 4);
  await checkOrbit(page);
  await page.mouse.move(490, 310);
  expect((await state(page)).tour).toBe("building");
  const links = page.locator(".building-card-programs a");
  await expect(links).toHaveText(["Psychology", "Linguistics", "Neuroscience"]);
  await expect(links.first()).toHaveAttribute(
    "href",
    /catalog\.uoregon\.edu\/.*psychology\/$/,
  );
  await page.screenshot({ path: testInfo.outputPath("straub.png") });
  await page.keyboard.press("Shift");
  await awaitTour(page, null);
  await input.fill("math");
  await expect(options.filter({ hasText: "Mathematics" })).toHaveCount(4);
  await expect(options.filter({ hasText: "Klamath Hall" })).toHaveCount(1);
  await input.fill("computer science");
  await input.press("Enter");
  await page.mouse.wheel(0, -90);
  await awaitTour(page, null);
  expect((await state(page)).cameraTransition).toBe(false);
  await page.getByRole("button", { name: "Return to start" }).click();
  const label = page.locator(".building-label:visible").first();
  await expect(label).toBeVisible();
  const id = await label.getAttribute("data-building-id");
  await label.click();
  await awaitTour(page, "building");
  expect((await state(page)).selectedBuilding).toBe(id);
  await page.mouse.wheel(0, 110);
  await awaitTour(page, null);
});
test("a drag pauses rotation until 15 seconds after release, without resetting the pan", async ({
  page,
}) => {
  await awaitTour(page, "campus");
  await page.mouse.move(840, 430);
  await page.mouse.down({ button: "right" });
  await page.mouse.move(935, 495, { steps: 6 });
  await page.mouse.up({ button: "right" });
  const released = await page.evaluate(() => performance.now());
  await awaitTour(page, null);
  await page.waitForTimeout(12500);
  const paused = await state(page);
  expect(paused.tour).toBeNull();
  await page.mouse.move(400, 350);
  await expect
    .poll(async () => (await state(page)).tour, { timeout: 5500 })
    .toBe("campus");
  expect(
    (await page.evaluate(() => performance.now())) - released,
  ).toBeGreaterThanOrEqual(14900);
  expect((await state(page)).orbitTarget).toEqual(paused.orbitTarget);
  await checkOrbit(page);
});
test.describe("touch", () => {
  test.use({ hasTouch: true, viewport: { width: 390, height: 844 } });
  test("touch selection and reduced motion", async ({ page }, testInfo) => {
    await search(page).fill("ling");
    await page.getByRole("option", { name: /Straub Hall/ }).tap();
    await awaitTour(page, "building");
    await page.touchscreen.tap(40, 240);
    await awaitTour(page, null);
    await page.emulateMedia({ reducedMotion: "reduce" });
    await search(page).fill("architecture");
    await search(page).press("Enter");
    const s = await state(page);
    expect(s.tour).toBeNull();
    expect(s.cameraTransition).toBe(false);
    expect(s.selectedBuilding).toBe("roof-57a37f8e");
    await expect(page.locator(".building-card-programs a")).toHaveCount(6);
    const card = await page.locator(".building-card").boundingBox();
    expect(card.y).toBeGreaterThan(844 / 2);
    await page.screenshot({ path: testInfo.outputPath("lawrence.png") });
  });
});

test("every academic listing resolves to a tracked building and a UO source", async ({
  page,
}) => {
  const missing = await page.evaluate((entries) => {
    const eligible = new Set(window.__campus.selectableBuildingIds());
    const names = new Map(
      window.__campus.namedBuildings().map((b) => [b.id, b.name]),
    );
    const input = document.querySelector("#building-search-input");
    const errors = [];
    for (const [id, programs] of Object.entries(entries)) {
      if (!eligible.has(id) || !names.get(id)) errors.push(id);
      for (const program of programs) {
        if (!/^https:\/\/([a-z0-9-]+\.)*uoregon\.edu\//.test(program.url))
          errors.push(program.url);
        input.value = program.name;
        input.dispatchEvent(new Event("input", { bubbles: true }));
        const options = [...document.querySelectorAll(".search-option")];
        if (
          !options.some(
            (row) =>
              row.querySelector("span")?.firstChild.textContent ===
              names.get(id),
          )
        )
          errors.push([id, program.name]);
      }
    }
    return errors;
  }, directory.buildings);
  expect(missing).toEqual([]);
});
