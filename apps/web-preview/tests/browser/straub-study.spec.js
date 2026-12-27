import { test, expect } from "@playwright/test";
const info = (p) => p.evaluate(() => window.__interior.getState());
async function enter(page, mode) {
  await page.goto("/?interior=roof-5ded2bf0&interior_mode=" + mode, {
    waitUntil: "domcontentloaded",
  });
  await page.waitForFunction(() => window.__interior?.getState().ready, null, {
    timeout: 12000,
  });
  await expect(page.locator(".interior-header small")).toContainText(
    "Not for navigation",
  );
}
test("Straub model supports a continuous, reversible walk between two floors", async ({
  page,
}, testInfo) => {
  test.setTimeout(95000);
  const errors = [];
  page.on("pageerror", (e) => errors.push(e.message));
  page.on("console", (message) => {
    if (message.type() === "error") errors.push(message.text());
  });
  await enter(page, "visit");
  const snap = (name) =>
    page.screenshot({ path: testInfo.outputPath(name + ".png") });
  await page.waitForFunction(() => window.__interior.getState().drawCalls > 0);
  expect((await info(page)).template).toBe("straub-study-v1");
  await snap("lobby");
  await page.keyboard.down("Shift");
  await page.keyboard.down("w");
  await page.waitForFunction(
    () => window.__interior.getState().footing < -1.4,
    null,
    { timeout: 14000 },
  );
  await page.keyboard.up("w");
  await page.keyboard.up("Shift");
  let middle = await info(page);
  expect(middle.footing).toBeGreaterThan(-3.8);
  await snap("stairs");
  await page.keyboard.down("s");
  await page.waitForFunction(
    (y) => __interior.getState().footing > y + 0.45,
    middle.footing,
    { timeout: 6000 },
  );
  await page.keyboard.up("s");
  await page.keyboard.press("Digit1");
  await page.keyboard.down("Shift");
  await page.keyboard.down("w");
  await page.waitForFunction(() => __interior.getState().player[2] < -9, null, {
    timeout: 14000,
  });
  await page.keyboard.up("w");
  await page.keyboard.up("Shift");
  expect((await info(page)).studyFloor).toBe("B1");
  expect((await info(page)).player[1]).toBeCloseTo(-3.84);
  await snap("gallery");
  await page.keyboard.press("Digit2");
  await page.keyboard.down("Shift");
  await page.keyboard.down("s");
  await page.waitForFunction(() => __interior.getState().nearExit, null, {
    timeout: 16000,
  });
  await page.keyboard.up("s");
  await page.keyboard.up("Shift");
  expect((await info(page)).footing).toBe(0);
  await expect(page.locator("#room-exit")).toBeVisible();
  expect(errors).toEqual([]);
});
test("mobile Straub cutaway switches layers and can start a walk", async ({
  browser,
}, testInfo) => {
  const p = await browser.newPage({
    viewport: { width: 390, height: 844 },
    hasTouch: true,
    isMobile: true,
  });
  try {
    await enter(p, "overview");
    expect((await info(p)).player).toBeNull();
    await p.getByRole("button", { name: "B1", exact: true }).tap();
    await expect.poll(async () => (await info(p)).studyFloor).toBe("B1");
    await p.screenshot({ path: testInfo.outputPath("cutaway-mobile.png") });
    await p.getByRole("button", { name: "Walk through" }).tap();
    await p.waitForFunction(
      () => window.__interior?.getState().view === "first",
    );
    await p.screenshot({ path: testInfo.outputPath("lobby-mobile.png") });
    expect((await info(p)).heroPresent).toBe(true);
  } finally {
    await p.close();
  }
});
test("unrelated buildings retain the shared classroom", async ({ page }) => {
  await page.goto("/?interior=roof-6684e091");
  await page.waitForFunction(() => window.__interior?.getState().ready);
  expect((await info(page)).template).toBe("classroom-v1");
  await expect(page.locator(".study-levels")).toHaveCount(0);
});
