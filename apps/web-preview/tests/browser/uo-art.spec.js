// SPDX-License-Identifier: Apache-2.0
import { test, expect } from "@playwright/test";
test("Luna deep link keeps its base through a failed near mesh without blocking campus handoff", async ({
  page,
}) => {
  test.setTimeout(200000);
  await page.emulateMedia({ reducedMotion: "reduce" });
  let failed = 0;
  await page.route("**/sculptures/038-detail-*.glb", (route) => {
    failed++;
    return route.fulfill({ status: 503 });
  });
  await page.goto("/?art=038", { waitUntil: "commit" });
  await page.waitForFunction(
    () =>
      window.__campus?.getState().sculptures?.failed.length === 1 &&
      performance.getEntriesByName("campus:complete").length > 0,
    null,
    { timeout: 170000 },
  );
  const { sculptures, sceneryBlocks, orbitTarget } = await page.evaluate(() =>
    window.__campus.getState(),
  );
  expect(failed).toBe(2);
  expect(sceneryBlocks.failed).toEqual([]);
  expect(sceneryBlocks.shown).toBe(sceneryBlocks.total);
  expect(sculptures.sites.filter((site) => site.base)).toHaveLength(24);
  expect(sculptures.sites.find((site) => site.id === "038").visible).toBe(
    "base",
  );
  expect(orbitTarget[0]).toBeCloseTo(-226.65);
  expect(orbitTarget[2]).toBeCloseTo(186.84);
});
