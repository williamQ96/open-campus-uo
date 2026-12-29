// SPDX-License-Identifier: Apache-2.0
import { test, expect } from "@playwright/test";
const campus = (p) => p.evaluate(() => window.__campus.getState());
const interior = (p) => p.evaluate(() => window.__interior.getState());
const open = (p) =>
  p.getByRole("button", { name: "Eugene campus time" }).click();
const panel = (p) => p.locator(".time-panel");
const close = (p) =>
  p.getByRole("button", { name: "Close campus time" }).click();
const select = async (p, date, time, rate) => {
  await panel(p).getByLabel("Date").fill(date);
  await panel(p).getByLabel("Local time").fill(time);
  await panel(p)
    .getByRole("radio", { name: rate + "×", exact: true })
    .check();
  await panel(p).locator("button[type=submit]").click();
};
test("Eugene preview persists across Straub, floor and view changes, then restores the actual time", async ({
  page,
}, info) => {
  test.setTimeout(200000);
  await page.goto("/");
  await page.waitForFunction(() => window.__campus?.getState().ready);
  await page.locator("#settings-open").click();
  await page.locator("#activity-density").fill("0");
  const before = await campus(page);
  await open(page);
  await select(page, "2026-07-15", "12:15", 5);
  await expect(panel(page).locator(".time-mode")).toContainText("Preview");
  await page.screenshot({
    path: info.outputPath("campus-clock.png"),
    scale: "css",
  });
  const preview = await campus(page);
  expect(preview.campusTime).toMatchObject({
    date: "2026-07-15",
    mode: "preview",
    minuteOfDay: 735,
    rate: 5,
  });
  expect(preview.player).toEqual(before.player);
  expect(preview.camera).toEqual(before.camera);
  await close(page);
  await page.locator("#settings-close").click();
  const quick = page.getByRole("button", { name: "Open campus clock" });
  await expect(quick).toContainText("Preview · 5×");
  await quick.click();
  await expect(panel(page)).toBeVisible();
  await close(page);
  const search = page.getByRole("combobox", { name: "Search buildings" });
  await search.fill("Psychology");
  await search.press("Enter");
  await page.locator(".building-card-enter").click();
  await page.waitForFunction(() => window.__interior?.getState().ready);
  const room = await interior(page);
  expect(room.campusTime).toMatchObject({ mode: "preview", rate: 5 });
  expect(room.campusTime.epochSecond).toBeGreaterThanOrEqual(
    preview.campusTime.epochSecond,
  );
  await page.getByRole("button", { name: "B1", exact: true }).click();
  await page.getByRole("button", { name: "Walk through" }).click();
  await page.waitForFunction(
    () => window.__interior?.getState().view === "first",
  );
  await open(page);
  await select(page, "2026-07-16", "11:50", 15);
  await close(page);
  await page.keyboard.down("Shift");
  await page.keyboard.down("w");
  await page.waitForFunction(() => __interior.getState().player[2] < -8);
  await page.keyboard.up("w");
  await page.keyboard.up("Shift");
  const lower = await interior(page);
  expect(lower.studyFloor).toBe("B1");
  expect(lower.campusTime.rate).toBe(15);
  await page.locator("#room-return").click();
  await page.waitForFunction(() => window.__campus?.getState().ready);
  const back = await campus(page);
  expect(back.campusTime).toMatchObject({
    mode: "preview",
    rate: 15,
    date: "2026-07-16",
  });
  expect(back.life.densityLevel).toBe(0);
  await page.locator("#settings-open").click();
  await open(page);
  await page.getByRole("button", { name: "Back to live" }).click();
  const current = await campus(page);
  expect(current.campusTime.mode).toBe("realtime");
  expect(
    Math.abs(current.campusTime.epochSecond - Date.now() / 1000),
  ).toBeLessThan(3);
});
test("mobile clock fits a narrow screen and handles the missing spring hour", async ({
  browser,
}, info) => {
  const p = await browser.newPage({
    viewport: { width: 320, height: 640 },
    hasTouch: true,
    isMobile: true,
    timezoneId: "Asia/Tokyo",
  });
  try {
    await p.goto("/?interior=roof-5ded2bf0");
    await p.waitForFunction(() => window.__interior?.getState().ready);
    await open(p);
    await select(p, "2026-03-08", "02:30", 5);
    await expect(panel(p).getByRole("status")).toContainText("unavailable");
    expect((await interior(p)).campusTime.mode).toBe("realtime");
    await select(p, "2026-12-28", "09:15", 60);
    await expect(panel(p).locator(".time-mode")).toHaveText("Preview · 60×");
    const box = await panel(p).boundingBox();
    expect(box.x).toBeGreaterThanOrEqual(0);
    expect(box.x + box.width).toBeLessThanOrEqual(320);
    expect(
      await panel(p).evaluate((el) => el.scrollWidth <= el.clientWidth),
    ).toBe(true);
    await p.screenshot({
      path: info.outputPath("clock-mobile.png"),
      scale: "css",
    });
    await close(p);
    await p.screenshot({
      path: info.outputPath("indoor-mobile.png"),
      scale: "css",
    });
    const pos = (await interior(p)).player;
    await p.waitForTimeout(1150);
    const later = await interior(p);
    expect(later.campusTime.minuteOfDay).toBeGreaterThan(555);
    expect(later.player).toEqual(pos);
  } finally {
    await p.close();
  }
});
