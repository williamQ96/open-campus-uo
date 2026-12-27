import { test, expect } from "@playwright/test";

test("opt-in diagnostics separate overview, installed scene, density and interior", async ({
  page,
}) => {
  test.setTimeout(180000);
  await page.goto("/?perf=1", { waitUntil: "domcontentloaded" });
  await page.waitForFunction(
    () =>
      window.__campusPerf?.snapshot().frames.some((x) => x.stage === "campus"),
    null,
    { timeout: 130000 },
  );
  const inspect = () => page.evaluate(() => window.__campusPerf.snapshot());
  const outdoor = await inspect();
  expect(outdoor.frames.some((f) => f.stage === "overview")).toBeTruthy();
  expect(outdoor.frames.at(-1).calls).toBeGreaterThan(0);
  expect(outdoor.frames.at(-1).triangles).toBeGreaterThan(0);
  expect(outdoor.frames.at(-1).activity).toBeGreaterThan(0);
  expect(outdoor.events.filter((e) => e.kind === "scenery")).toHaveLength(
    await page.evaluate(() => window.__campus.getState().sceneryBlocks.shown),
  );
  await page.locator("#settings-open").click();
  await page.locator("#activity-density").fill("0");
  await page.locator("#settings-close").click();
  await expect
    .poll(async () => (await inspect()).frames.at(-1).activity)
    .toBe(0);
  expect(
    (await inspect()).events.some((e) => e.detail === "density:0"),
  ).toBeTruthy();
  const input = page.getByRole("combobox");
  await input.fill("Psychology");
  await input.press("Enter");
  await page.locator(".building-card-enter").click();
  await page.waitForFunction(
    () =>
      window.__interior?.getState().ready &&
      window.__campusPerf?.snapshot().count > 2,
  );
  const inside = await inspect();
  expect(inside.frames.every((x) => x.stage === "interior")).toBe(true);
  expect(inside.events.some((x) => x.kind === "interior")).toBe(true);
  expect(inside.p95Ms).toBeGreaterThan(0);
});

test("normal visits do not retain profiling history", async ({ page }) => {
  await page.goto("/?interior=roof-5ded2bf0");
  await page.waitForFunction(() => window.__interior?.getState().ready);
  expect(await page.evaluate(() => "__campusPerf" in window)).toBe(false);
});
