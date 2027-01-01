// SPDX-License-Identifier: Apache-2.0
import { test, expect } from "@playwright/test";

const ready = async (p) =>
  p.waitForFunction(
    () =>
      window.__campus?.getState().environment?.fixtures > 0 &&
      __campus.getState().sceneryBlocks?.completed &&
      performance.getEntriesByName("campus:complete").length,
    null,
    { timeout: 145000 },
  );
const state = (p) => p.evaluate(() => window.__campus.getState());
test("a fresh overnight visit opens by day, then 23:36 lights the same campus", async ({
  page,
}) => {
  test.setTimeout(210000);
  const errors = [];
  page.on("pageerror", (e) => errors.push(e.message));
  page.on("console", (m) => {
    if (m.type() === "error" && m.text().includes("Shader"))
      errors.push(m.text());
  });
  await page.emulateMedia({ reducedMotion: "reduce" });
  // Fix calendar time only. The streaming and animation clocks and the
  // Performance timeline must keep running through the preview handoff.
  await page.addInitScript(() => {
    Date.now = () => Date.parse("2026-07-16T06:36:00Z");
  });
  await page.goto("/");
  await ready(page);
  const before = await state(page);
  expect(before.environment).toMatchObject({
    season: "none",
    night: 0,
    lit: 0,
  });
  expect(before.campusTime.minuteOfDay).toBe(720);
  await page.getByRole("button", { name: "Open campus clock" }).click();
  await page.getByLabel("Local time").fill("23:36");
  await page.locator(".time-panel button[type=submit]").click();
  await expect.poll(async () => (await state(page)).environment.night).toBe(1);
  await page.getByRole("button", { name: "Close campus time" }).click();
  const dark = await state(page);
  expect(dark.environment.lit).toBeGreaterThan(300);
  expect(dark.camera).toEqual(before.camera);
  expect(dark.player).toEqual(before.player);
  await page.locator('[data-season="winter"]').click();
  await expect
    .poll(async () => (await state(page)).environment.snow)
    .toBeGreaterThan(0);
  await page.locator('[data-light="day"]').click();
  await expect.poll(async () => (await state(page)).environment.lit).toBe(0);
  expect((await state(page)).environment.season).toBe("winter");
  for (const s of ["spring", "summer", "fall", "none"]) {
    await page.locator('[data-season="' + s + '"]').click();
    await expect
      .poll(async () => (await state(page)).environment.season)
      .toBe(s);
    const layer = (await state(page)).environment;
    expect(layer.snow).toBe(0);
    expect(layer.beams).toBe(s === "summer");
    expect(layer.flowers > 0).toBe(s === "spring");
  }
  expect((await state(page)).buildings).toBe(before.buildings);
  expect(errors).toEqual([]);
});

test("narrow touch controls clear the map and can turn lights and falling snow on independently", async ({
  browser,
}) => {
  test.setTimeout(205000);
  const page = await browser.newPage({
    viewport: { width: 375, height: 740 },
    hasTouch: true,
    isMobile: true,
    reducedMotion: "reduce",
  });
  try {
    await page.goto("/");
    await ready(page);
    const open = page.getByRole("button", { name: "Day, night and seasons" });
    const map = await page.locator(".map-panel").boundingBox(),
      b = await open.boundingBox();
    expect(b.y).toBeGreaterThanOrEqual(map.y + map.height);
    await open.tap();
    await page.locator('[data-light="night"]').tap();
    await page.locator('[data-season="winter"]').tap();
    await expect
      .poll(async () => (await state(page)).environment.snow)
      .toBeGreaterThan(0);
    expect((await state(page)).environment.lit).toBeGreaterThan(300);
    await page.getByRole("button", { name: "Collapse environment" }).tap();
    await expect(open).toBeVisible();
  } finally {
    await page.close();
  }
});
