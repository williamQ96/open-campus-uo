// SPDX-License-Identifier: Apache-2.0
import { test, expect } from "@playwright/test";
import { atNoon } from "./peak-activity.js";

const read = (page) => page.evaluate(() => __campus.getState().life);
const settled = (page) =>
  page.waitForFunction(
    () => {
      const s = window.__campus?.getState().life;
      return (
        s?.crowd?.enabled && !s.crowd.queued && s.people === s.crowd.target
      );
    },
    null,
    { timeout: 30000 },
  );

test("extra students start after scene completion, follow the clock and clear on Off", async ({
  page,
}) => {
  test.setTimeout(220000);
  await page.emulateMedia({ reducedMotion: "reduce" });
  await atNoon(page);
  const errors = [];
  page.on("pageerror", (e) => errors.push(e.message));
  page.on("console", (m) => {
    if (m.type() === "error" && m.text().includes("Shader"))
      errors.push(m.text());
  });
  await page.addInitScript(() => performance.setResourceTimingBufferSize(3000));
  await page.goto("/");
  await page.waitForFunction(
    () => performance.getEntriesByName("campus:complete").length,
    null,
    { timeout: 75000 },
  );
  await settled(page);
  const noon = await read(page);
  expect(noon.people).toBeGreaterThan(36);
  expect(noon.crowd.draws).toBe(1);
  expect(noon.crowd.nearby).toBe(0);
  expect(noon.students + noon.bikes + noon.scooters).toBe(noon.people);
  expect(
    noon.entities
      .filter((a) => a.template === "student")
      .every((a) => a.path.surface === "pedestrian"),
  ).toBe(true);
  const start = await page.evaluate(() => {
    const chunk = performance
      .getEntriesByType("resource")
      .find((r) => r.name.includes("instanced-students"));
    return (
      chunk.startTime -
      performance.getEntriesByName("campus:complete")[0].startTime
    );
  });
  expect(start).toBeGreaterThanOrEqual(0);
  await page.locator(".time-shortcut").click();
  const choose = async (t) => {
    await page.locator(".time-panel [type=time]").fill(t);
    await page.locator(".time-panel [type=submit]").click();
    await page.waitForFunction(
      (time) => __campus.getState().campusTime.time.startsWith(time),
      t,
      { timeout: 5000 },
    );
    await expect
      .poll(async () => (await read(page)).people)
      .toBeGreaterThanOrEqual(1);
  };
  await choose("00:00");
  await expect.poll(async () => (await read(page)).people).toBe(1);
  await expect.poll(async () => (await read(page)).crowd.draws).toBe(0);
  await expect(page.locator("#campus-population")).toContainText(
    "1 person on campus",
  );
  await choose("08:30");
  await expect.poll(async () => (await read(page)).people).toBeGreaterThan(12);
  await settled(page);
  const morning = await read(page);
  await choose("12:00");
  await expect
    .poll(async () => (await read(page)).people)
    .toBeGreaterThan(morning.people);
  await settled(page);
  const peak = await read(page);
  await choose("19:30");
  await expect
    .poll(async () => (await read(page)).people)
    .toBeLessThan(peak.people);
  await page.locator(".time-close").click();
  await page.locator("#settings-open").click();
  await page.locator("#activity-density").fill("0");
  await page.locator("#settings-close").click();
  await page.waitForTimeout(400);
  expect(await page.evaluate(() => __campus.lifeColliders())).toEqual([]);
  expect((await read(page)).people).toBe(0);
  expect(errors).toEqual([]);
});
