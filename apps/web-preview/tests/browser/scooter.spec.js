// SPDX-License-Identifier: Apache-2.0
import { test, expect } from "@playwright/test";
test.use({ hasTouch: true });
test("scooter follows the hero across camera and load transitions", async ({
  page,
}, info) => {
  test.setTimeout(150000);
  const errors = [];
  page.on("pageerror", (e) => errors.push(e.message));
  await page.route(
    (url) => !["127.0.0.1", "localhost"].includes(url.hostname),
    (r) => r.abort(),
  );
  await page.goto("/");
  const btn = page.locator("#scooter-toggle");
  const state = () =>
    page.evaluate(() => {
      const s = window.__campus.getState();
      return {
        view: s.view,
        finishes: s.appliedFinishes,
        ride: s.riding,
        pose: s.scooter,
        steps: s.walkMotion.steps,
        walking: s.walkMotion.walking,
        pos: s.player,
        rig: s.riggedHero,
        blocked: s.blocked,
      };
    });
  const shot = (name) =>
    page.screenshot({ path: info.outputPath(name + ".png") });
  await page.waitForFunction(
    () =>
      window.__campusPreview?.getState().walkReady ||
      window.__campus?.getState().ready,
    null,
    { timeout: 90000 },
  );
  await expect(btn).toBeHidden();
  await page.keyboard.press("g");
  await page.locator('button[data-view="third"]').click({ timeout: 90000 });
  await expect(btn).toBeVisible();
  await expect(btn).toHaveAttribute("aria-pressed", "false");
  await page.keyboard.down("g");
  await page.keyboard.down("g");
  await page.keyboard.up("g");
  await expect(btn).toHaveAttribute("aria-pressed", "true");
  await page.waitForFunction(() => window.__campus?.getState().ready, null, {
    timeout: 110000,
  });
  const start = await state();
  expect(start.finishes).toMatchObject({
    applied: 78,
    failed: [],
    missing: [],
  });
  expect(start.ride).toBeTruthy();
  expect(start.rig).toBeTruthy();
  expect(start.pose.rigError).toBeLessThan(0.002);
  await page.mouse.move(520, 380);
  await page.mouse.wheel(0, -360);
  await page.mouse.down();
  await page.mouse.move(950, 380, { steps: 6 });
  await page.mouse.up();
  await page.waitForTimeout(600);
  await shot("profile");
  await btn.click();
  await expect(btn).toHaveAttribute("aria-pressed", "false");
  await page.locator("#building-search-input").focus();
  await page.keyboard.press("g");
  expect((await state()).ride).toBeFalsy();
  await page.keyboard.press("Escape");
  await page.locator("#reset").click();
  await btn.click();
  await page.keyboard.down("w");
  try {
    await expect
      .poll(async () => (await state()).pose.speed, {
        timeout: 5000,
        intervals: [60, 80, 100],
      })
      .toBeGreaterThan(12);
    const active = await state();
    expect(active.steps).toBe(start.steps);
    expect(active.walking).toBeFalsy();
    expect(active.pose.wheelAngle).not.toBe(0);
    expect(active.blocked).toBeFalsy();
  } finally {
    await page.keyboard.up("w");
  }
  await page.keyboard.press("2");
  await expect(btn).toHaveAttribute("aria-pressed", "true");
  await page.mouse.move(550, 260);
  await page.mouse.down();
  await page.mouse.move(550, 505, { steps: 5 });
  await page.mouse.up();
  await page.waitForTimeout(250);
  await shot("first");
  await page.setViewportSize({ width: 390, height: 844 });
  await btn.tap();
  expect((await state()).ride).toBeFalsy();
  await btn.tap();
  expect((await state()).ride).toBeTruthy();
  await shot("mobile");
  await page.locator('button[data-view="third"]').tap();
  await expect(btn).toHaveAttribute("aria-pressed", "true");
  const before = await state();
  const cdp = await page.context().newCDPSession(page);
  const touch = (type, y) =>
    cdp.send("Input.dispatchTouchEvent", {
      type,
      touchPoints: y ? [{ x: 115, y }] : [],
    });
  await touch("touchStart", 625);
  await touch("touchMove", 551);
  try {
    await expect
      .poll(async () => (await state()).pose.speed, {
        timeout: 4000,
        intervals: [60, 80],
      })
      .toBeGreaterThan(10);
  } finally {
    await touch("touchEnd");
  }
  expect((await state()).pos).not.toEqual(before.pos);
  await page.keyboard.press("3");
  await expect(btn).toBeHidden();
  expect((await state()).ride).toBeFalsy();
  await page.keyboard.press("1");
  await page.keyboard.press("g");
  await page.locator("#reset").tap();
  expect((await state()).ride).toBeFalsy();
  await page.keyboard.down("w");
  try {
    await expect.poll(async () => (await state()).walking).toBeTruthy();
  } finally {
    await page.keyboard.up("w");
  }
  expect(errors).toEqual([]);
});
