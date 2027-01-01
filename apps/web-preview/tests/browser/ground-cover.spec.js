// SPDX-License-Identifier: Apache-2.0
import { test, expect } from "@playwright/test";
import { atNoon } from "./peak-activity.js";

const get = (p) => p.evaluate(() => __campus.getState().groundCover);
test("the ground atlas is optional, parking follows the completed map and activity toggle", async ({
  page,
}) => {
  test.setTimeout(160000);
  const errors = [];
  page.on("pageerror", (e) => errors.push(e.message));
  page.on("console", (m) => {
    if (m.type() === "error" && m.text().includes("Shader"))
      errors.push(m.text());
  });
  await atNoon(page);
  await page.addInitScript(() => performance.setResourceTimingBufferSize(4000));
  await page.goto("/");
  await page.waitForFunction(
    () => window.__campus?.getState().groundCover?.cars > 0,
  );
  await expect(page.locator(".ground-source")).toBeVisible();
  const first = await get(page);
  expect(first.painted).toBeGreaterThan(2400);
  expect(first.reused).toBeGreaterThan(100);
  expect(first.draws).toBeLessThanOrEqual(6);
  const result = await page.evaluate(() => {
    const timing = performance
      .getEntriesByType("resource")
      .filter((r) => r.name.includes("/scene/grounds/"));
    return {
      files: timing.map((r) => r.name.split("/").pop()).sort(),
      first: performance.getEntriesByName("campus:first-overview")[0].startTime,
      atlas: timing.find((r) => r.name.endsWith(".webp")).startTime,
      complete: performance.getEntriesByName("campus:complete")[0].startTime,
      bays: timing.find((r) => r.name.endsWith("/bays.json")).startTime,
    };
  });
  expect(result.files).toEqual([
    "bays.json",
    "site-bays.json",
    "surfaces.webp",
  ]);
  expect(result.atlas).toBeGreaterThanOrEqual(result.first);
  expect(result.bays).toBeGreaterThanOrEqual(result.complete);
  await page.locator("#settings-open").click();
  await page.locator("#activity-density").fill("0");
  await expect.poll(async () => (await get(page)).cars).toBe(0);
  expect((await get(page)).draws).toBe(1);
  await page.locator("#activity-density").fill("2");
  await expect.poll(async () => (await get(page)).cars).toBe(first.cars);
  await page.locator("#settings-close").click();
  expect(errors).toEqual([]);
});
test("a corrupt campus ground atlas leaves the original map and no parked-car collisions", async ({
  page,
}) => {
  const requests = [];
  page.on("request", (r) => {
    if (r.url().includes("/grounds/")) requests.push(r.url());
  });
  await page.route("**/grounds/*.webp", (r) =>
    r.fulfill({ status: 200, body: "invalid ground atlas" }),
  );
  await page.goto("/");
  await page.waitForFunction(
    () =>
      window.__campus?.getState().ready &&
      performance.getEntriesByName("campus:complete").length > 0,
  );
  expect(await get(page)).toBeNull();
  expect(requests).toHaveLength(1);
  expect(await page.evaluate(() => __campus.getState().buildings)).toBe(611);
});
