import { expect, test } from "@playwright/test";

const buildingId = "roof-5ded2bf0";
const ready = (page) =>
  page.waitForFunction(() => window.__campus?.getState().ready);
const state = (page) => page.evaluate(() => window.__campus.getState());

test("walk from the outdoor path to the modeled Straub west approach", async ({
  page,
}) => {
  // Start on a modeled path node, away from the door. No movement
  // hooks or coordinate writes during the walk.
  await page.addInitScript((id) => {
    const x = -213.5,
      z = 180.1;
    sessionStorage.setItem(
      "explorer:outdoor-return:v1",
      JSON.stringify({
        version: 1,
        buildingId: id,
        player: [x, 4.388, z],
        view: "first",
        yaw: Math.atan2(x + 195.892, z - 183.581),
        pitch: 0,
        followDistance: 7.5,
        density: 0,
      }),
    );
  }, buildingId);
  await page.goto("/?return=1");
  await ready(page);
  const west = await page.evaluate(() =>
    window.__campus.entranceInfo().find((e) => e.gate === "straub-west"),
  );
  expect(west).toMatchObject({
    id: buildingId,
    estimated: true,
    walkable: true,
  });
  expect((await state(page)).nearbyEntrance).toBeNull();
  await page.locator("#directions-open").click();
  await page.getByRole("button", { name: "Search B", exact: true }).click();
  const search = page.getByRole("combobox");
  await search.fill("Psychology");
  await search.press("Enter");
  await page.locator("#route-start").click();
  const { navigation, view } = await state(page);
  expect(view).toBe("first");
  expect(navigation.b.hasApproach).toBe(true);
  expect(navigation.distance).toBeGreaterThan(17);
  expect(navigation.points.at(-1)).toEqual([
    west.approach[0],
    -west.approach[1],
  ]);
  await page.keyboard.down("w");
  try {
    await page.waitForFunction(
      ([x, z]) => {
        const { player } = window.__campus.getState();
        return Math.hypot(player[0] - x, player[2] - z) < 0.35;
      },
      west.approach,
      { timeout: 45000 },
    );
  } finally {
    await page.keyboard.up("w");
  }
  expect((await state(page)).nearbyEntrance).toBe(buildingId);
  await expect(page.locator("#route-status")).toContainText(/approximate/i);
});

test("Escape in endpoint search releases Directions before a normal search", async ({
  page,
}) => {
  await page.goto("/");
  await ready(page);
  await page.locator("#directions-open").click();
  await page.getByRole("button", { name: "Search B", exact: true }).click();
  const input = page.getByRole("combobox");
  await input.fill("Psych");
  await input.press("Escape");
  await input.fill("Psychology");
  await input.press("Enter");
  const result = await state(page);
  expect(result.selectedBuilding).toBe(buildingId);
  expect(result.navigation.b).toBeNull();
  expect(result.navigation.picking).toBeNull();
});
