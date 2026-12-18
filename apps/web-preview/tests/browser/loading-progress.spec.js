import { test, expect } from "@playwright/test";

test("the campus loading bar advances on a phone and clears after the scenery reveal", async ({
  page,
}) => {
  test.setTimeout(180000);
  await page.setViewportSize({ width: 390, height: 844 });
  let releaseManifest;
  const manifestReady = new Promise((resolve) => {
    releaseManifest = resolve;
  });
  const activityRequested = page.waitForRequest("**/scene/activity.json", {
    timeout: 90000,
  });
  let releaseActivity;
  const activityReady = new Promise((resolve) => {
    releaseActivity = resolve;
  });
  await page.route("**/scene/manifest.json", async (route) => {
    await manifestReady;
    await route.continue();
  });
  await page.route("**/scene/activity.json", async (route) => {
    await activityReady;
    await route.continue();
  });
  await page.goto("/", { waitUntil: "commit" });
  const progress = page.getByRole("progressbar", { name: /loading/i });
  try {
    await expect(progress).toBeVisible();
    await expect(progress).toHaveAttribute("value", "6");
    await expect(page.locator("#app")).toHaveAttribute(
      "data-stage",
      "overview",
    );
    const { loadingHaze, orbitTarget } = await page.evaluate(() =>
      window.__campusPreview.getState(),
    );
    expect(loadingHaze).toEqual({
      focus: [orbitTarget[0], orbitTarget[2]],
      radius: 110,
      progress: 0,
    });
    releaseManifest();
    await activityRequested;
    await expect
      .poll(() => progress.evaluate((node) => node.value), { timeout: 45000 })
      .toBeGreaterThan(6);
    expect(await progress.evaluate((node) => node.value)).toBeLessThan(100);
    await expect(page.locator("[data-view=first]")).toBeEnabled({
      timeout: 15000,
    });
    await expect(page.locator("#directions-open")).toBeHidden();
  } finally {
    releaseManifest();
    releaseActivity();
  }
  await expect(progress).toBeHidden({ timeout: 120000 });
  const final = await page.evaluate(() => window.__campus.getState());
  expect(final.sceneryBlocks.completed).toBe(true);
  expect(final.sceneryBlocks.shown).toBe(final.sceneryBlocks.total);
  expect(final.loadingHaze.progress).toBe(1);
  await expect(page.locator("#loading-progress")).toHaveAttribute(
    "value",
    "100",
  );
  await expect(page.locator("#viewport canvas")).toBeVisible();
});

test("a failed detail startup leaves the overview interactive with a retry panel", async ({
  page,
}) => {
  await page.route("**/scene/manifest.json", (route) =>
    route.fulfill({ status: 503 }),
  );
  await page.goto("/", { waitUntil: "commit" });
  await expect(page.getByRole("alert")).toBeVisible();
  await expect(page.getByRole("progressbar")).toBeHidden();
  await expect(page.getByRole("button", { name: "Try again" })).toBeVisible();
  await expect(page.locator("#app")).toHaveAttribute("data-stage", "overview");
  await expect(page.locator("[data-view=first]")).toBeDisabled();
  const target = await page.evaluate(
    () => window.__campusPreview.getState().orbitTarget,
  );
  await page.mouse.move(580, 450);
  await page.mouse.down({ button: "right" });
  await page.mouse.move(630, 480);
  await page.mouse.up({ button: "right" });
  await expect
    .poll(() =>
      page.evaluate(() => window.__campusPreview.getState().orbitTarget),
    )
    .not.toEqual(target);
});
