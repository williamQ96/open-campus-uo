// SPDX-License-Identifier: Apache-2.0
import { test, expect } from "@playwright/test";

const campus = (page) => page.evaluate(() => window.__campus.getState());
const interior = (page) => page.evaluate(() => window.__interior.getState());
const selector = (page) =>
  page.getByRole("combobox", { name: "Render quality" });
const ready = (page) =>
  page.waitForFunction(() => window.__campus?.getState().ready, null, {
    timeout: 120000,
  });
const canvas = (page) =>
  page
    .locator("#viewport canvas")
    .first()
    .evaluate((c) => [c.width, c.height, c.clientWidth, c.clientHeight]);

test("manual quality preserves a plotted route, camera, position, time mode and explicit display choices", async ({
  page,
}, testInfo) => {
  test.setTimeout(200000);
  await page.goto("/?perf=1", { waitUntil: "domcontentloaded" });
  await ready(page);
  await page.locator("#directions-open").click();
  for (const [end, name] of [
    ["A", "Johnson Hall"],
    ["B", "Knight Library"],
  ]) {
    await page
      .getByRole("button", { name: "Search " + end, exact: true })
      .click();
    const input = page.getByRole("combobox", { name: "Search buildings" });
    await input.fill(name);
    await input.press("ArrowDown");
    await input.press("Enter");
  }
  await page.locator("#route-start").click();
  await page.locator("#directions-close").click();
  await page.locator("#settings-open").click();
  await page.locator("#activity-density").fill("0");
  await page.locator("#shadows-setting").uncheck();
  await page.locator("#motion-setting").fill("0");
  await expect(selector(page)).toHaveValue("auto");
  const before = await campus(page);
  expect(before.navigation.points.length).toBeGreaterThan(3);
  for (const [mode, ratio] of [
    ["smooth", 0.72],
    ["balanced", 0.9],
    ["fine", 1],
    ["auto", 1],
    ["smooth", 0.72],
  ]) {
    await selector(page).selectOption(mode);
    const state = await campus(page);
    expect(state.quality).toMatchObject({ mode, pixelRatio: ratio });
    expect(state.navigation.points).toEqual(before.navigation.points);
    expect(state.camera).toEqual(before.camera);
    expect(state.player).toEqual(before.player);
    expect(state.life.colliders).toBe(0);
    expect(state.motionLevel).toBe(0);
    expect(state.campusTime.mode).toBe(before.campusTime.mode);
    await expect(page.locator("#shadows-setting")).not.toBeChecked();
    const [w, h, cw, ch] = await canvas(page);
    expect([w, h]).toEqual([Math.floor(cw * ratio), Math.floor(ch * ratio)]);
  }
  await selector(page).scrollIntoViewIfNeeded();
  await page.screenshot({
    path: testInfo.outputPath("settings.png"),
    scale: "css",
  });
  await page.locator("#settings-close").click();
  await page.waitForFunction(
    () => performance.getEntriesByName("campus:complete").length,
    null,
    { timeout: 90000 },
  );
  const after = await campus(page);
  expect(after.quality.level).toBe("smooth");
  expect(after.buildings).toBe(611);
  expect(after.fallbackBuildingIds).toEqual([]);
  expect(after.sceneryBlocks.failed).toEqual([]);
  expect(after.sceneryBlocks.shown).toBe(after.sceneryBlocks.total);
  expect(
    await page.evaluate(() =>
      __campusPerf
        .snapshot()
        .events.some(
          (e) => e.kind === "quality" && e.detail === "smooth:smooth:selection",
        ),
    ),
  ).toBeTruthy();
});

test("a mobile lock survives the campus, 1F and B1, resize and return", async ({
  browser,
}, info) => {
  test.setTimeout(200000);
  const page = await browser.newPage({
    hasTouch: true,
    isMobile: true,
    deviceScaleFactor: 3,
    viewport: { width: 390, height: 844 },
  });
  try {
    await page.goto("/?interior=roof-5ded2bf0&interior_mode=visit");
    await page.waitForFunction(() => window.__interior?.getState().ready);
    expect((await interior(page)).quality).toMatchObject({
      targetFps: 30,
      mode: "auto",
    });
    await selector(page).selectOption("smooth");
    expect((await interior(page)).quality.pixelRatio).toBe(1);
    await page.keyboard.down("Shift");
    await page.keyboard.down("w");
    await page.waitForFunction(
      () => __interior.getState().player[2] < -9,
      null,
      { timeout: 20000 },
    );
    await page.keyboard.up("w");
    await page.keyboard.up("Shift");
    const before = await interior(page);
    expect(before.studyFloor).toBe("B1");
    await selector(page).selectOption("fine");
    for (const [width, height] of [
      [844, 390],
      [320, 640],
      [390, 844],
    ]) {
      await page.setViewportSize({ width, height });
      const s = await interior(page);
      expect(s.quality).toMatchObject({
        level: "fine",
        mode: "fine",
        pixelRatio: 2,
      });
      expect(s.player).toEqual(before.player);
      expect(s.studyFloor).toBe("B1");
      await expect
        .poll(() => canvas(page))
        .toEqual([width * 2, height * 2, width, height]);
      const header = await page.locator(".interior-header").boundingBox();
      const floor = await page.locator(".study-levels").boundingBox();
      expect(header.y + header.height).toBeLessThanOrEqual(floor.y);
      await page.screenshot({
        path: info.outputPath("indoor-" + width + ".png"),
        scale: "css",
      });
    }
    await page.locator("#room-return").tap();
    await ready(page);
    expect((await campus(page)).quality).toMatchObject({
      mode: "fine",
      pixelRatio: 2,
    });
    await page.locator("#settings-open").tap();
    await selector(page).selectOption("balanced");
    await page.screenshot({
      path: info.outputPath("settings-mobile.png"),
      scale: "css",
    });
    await page.locator("#settings-close").tap();
    const search = page.getByRole("combobox", { name: "Search buildings" });
    await search.fill("Psychology");
    await search.press("Enter");
    await page.locator(".building-card-enter").tap();
    await page.waitForFunction(() => window.__interior?.getState().ready);
    expect((await interior(page)).quality).toMatchObject({
      mode: "balanced",
      pixelRatio: 1.5,
    });
  } finally {
    await page.close();
  }
});
test("storage denial leaves the current scene's quality selector usable", async ({
  page,
}) => {
  await page.addInitScript(() =>
    Object.defineProperty(window, "localStorage", {
      get() {
        throw new DOMException("Blocked", "SecurityError");
      },
    }),
  );
  await page.goto("/?interior=roof-5ded2bf0");
  await page.waitForFunction(() => window.__interior?.getState().ready);
  await selector(page).selectOption("smooth");
  expect((await interior(page)).quality.level).toBe("smooth");
});
