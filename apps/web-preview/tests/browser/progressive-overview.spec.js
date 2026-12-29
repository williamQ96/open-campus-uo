// SPDX-License-Identifier: Apache-2.0
import { expect, test } from "@playwright/test";
import buildingScope from "../../data/building-scope.json" with { type: "json" };

const measure = (a, b) => Math.hypot(...a.map((value, i) => value - b[i]));
const state = (page) =>
  page.evaluate(
    () => window.__campus?.getState() ?? window.__campusPreview?.getState(),
  );

async function expectCameraReadout(page) {
  await expect(async () => {
    await checkCameraReadout(page);
  }).toPass({ timeout: 8000 });
}

async function checkCameraReadout(page) {
  const result = await page.evaluate(() => {
    const { camera, cameraDirection, orbitTarget, view } = (
      window.__campus ?? window.__campusPreview
    ).getState();
    const coordinates = ([e, h, south]) =>
      `E ${e.toFixed(1)} N ${(-south).toFixed(1)} H ${h.toFixed(1)} m`;
    const [east, up, south] = cameraDirection;
    return {
      pose: document.querySelector("#camera-pose").textContent,
      position: coordinates(camera),
      heading: (Math.atan2(east, -south) * 180) / Math.PI,
      pitch: (Math.atan2(up, Math.hypot(east, south)) * 180) / Math.PI,
      orbit: document.querySelector("#camera-orbit").textContent,
      target: coordinates(orbitTarget),
      view,
      range: Math.hypot(...camera.map((value, i) => value - orbitTarget[i])),
    };
  });
  expect(result.pose).toContain(`CAM ${result.position}`);
  const heading = Number(result.pose.match(/HDG ([\d.]+)°/)[1]);
  expect(Math.abs(((heading - result.heading + 540) % 360) - 180)).toBeLessThan(
    0.051,
  );
  const pitch = Number(result.pose.match(/PITCH (-?[\d.]+)°/)[1]);
  expect(Math.abs(pitch - result.pitch)).toBeLessThan(0.051);
  if (result.view === "aerial") {
    expect(result.orbit).toBe(
      `TARGET ${result.target} · RANGE ${result.range.toFixed(1)} m`,
    );
  } else {
    expect(result.orbit).toBe("");
  }
}

async function drag(page, x, y, dx, dy, button = "right") {
  await page.mouse.move(x, y);
  await page.mouse.down({ button });
  await page.mouse.move(x + dx, y + dy, { steps: 5 });
  await page.mouse.up({ button });
}

test("the first map accepts gestures and the detail queue completes away from its starting view", async ({
  page,
}) => {
  test.setTimeout(120_000);
  const requests = [];
  page.on("request", (req) => {
    if (req.url().endsWith("/site.json")) requests.push(req.url());
  });
  let unblock;
  const pending = new Promise((resolve) => (unblock = resolve));
  // Delay only the first detailed requests and retain the original browser origin.
  await page.route("**/scene/*/site.json", async (route) => {
    await pending;
    await route.continue();
  });
  // This scenery-only package can fail without removing a registered building.
  await page.route("**/old-campus-quad-landscape-review/site.glb", (route) =>
    route.fulfill({ status: 404 }),
  );
  // This building has no mesh in the original full-scene model.
  await page.route("**/education-annex-review/site.glb", (route) =>
    route.fulfill({ status: 404 }),
  );
  await page.goto("/", { waitUntil: "commit" });
  await expect(page.locator("#app")).toHaveAttribute("data-stage", "overview");
  await expect(page.locator("#camera-readout")).toBeVisible();
  await expectCameraReadout(page);
  await expect(page.locator("[data-view=first]")).toBeEnabled({
    timeout: 15000,
  });
  await expect(page.locator("#directions-open")).toBeHidden();
  await expect.poll(() => requests.length).toBeGreaterThan(0);
  const initial = await state(page);
  expect(initial.detailQueue.total).toBeGreaterThan(100);
  expect(initial.overviewBuildings).toBe(611);
  expect(initial.surfaceMap).toBe(true);
  expect(initial.crowns).toBeGreaterThan(1000);
  expect(initial.walkReady).toBe(true);
  await drag(page, 550, 450, 230, 150);
  await expect
    .poll(async () =>
      measure(initial.orbitTarget, (await state(page)).orbitTarget),
    )
    .toBeGreaterThan(10);
  // Move again after the queue has started, leaving its original area.
  await drag(page, 550, 450, -240, 75, "left");
  await expect
    .poll(async () =>
      measure(initial.cameraDirection, (await state(page)).cameraDirection),
    )
    .toBeGreaterThan(0.25);
  await page.waitForFunction(
    () => {
      const { camera, orbitTarget } = window.__campusPreview.getState();
      const position = [...camera, ...orbitTarget];
      const previous = window.__previousOverviewPose;
      window.__previousOverviewPose = position;
      return (
        previous &&
        Math.hypot(...position.map((value, i) => value - previous[i])) < 0.03
      );
    },
    null,
    { timeout: 20000 },
  );
  const moved = await state(page);
  await expectCameraReadout(page);
  unblock();
  await expect(page.locator("#app")).toHaveAttribute("data-stage", "detail", {
    timeout: 85_000,
  });
  const complete = await state(page);
  expect(requests.length).toBeGreaterThan(100);
  expect(complete.detailQueue).toEqual({
    total: initial.detailQueue.total,
    settled: initial.detailQueue.total,
  });
  expect(complete.buildings + complete.fallbackBuildingIds.length).toBe(611);
  expect(complete.fallbackBuildingIds).toEqual(["uo-education-annex"]);
  expect(
    await page.evaluate(() => __campus.collisionCheck(-601.7, 414.9)),
  ).toBe(true);
  expect(measure(moved.orbitTarget, complete.orbitTarget)).toBeLessThan(3);
  expect(measure(moved.camera, complete.camera)).toBeLessThan(4);
  await expectCameraReadout(page);
  await expect(page.locator("[data-view=first]")).toBeEnabled();
  await expect(page.locator("#directions-open")).toBeVisible();
  await page.setViewportSize({ width: 390, height: 844 });
  await expect(page.locator("#camera-readout")).toBeInViewport();
  for (const view of ["first", "third"]) {
    await page.locator(`button[data-view=${view}]`).click();
    await expect(page.locator("#camera-orbit")).toBeEmpty();
    await expectCameraReadout(page);
  }
});

test("repeated vertical pans keep the Overview zoom pivot at its original height", async ({
  page,
}) => {
  await page.route("**/scene/manifest.json", () => {});
  await page.goto("/", { waitUntil: "commit" });
  await expect(page.locator("#app")).toHaveAttribute("data-stage", "overview");

  const start = await state(page);
  const range = measure(start.camera, start.orbitTarget);
  for (let i = 0; i < 3; i++) await drag(page, 680, 625, 0, -155);
  const panned = await state(page);
  expect(measure(panned.orbitTarget, start.orbitTarget)).toBeGreaterThan(100);
  expect(panned.orbitTarget[1]).toBeCloseTo(start.orbitTarget[1], 5);
  expect(measure(panned.cameraDirection, start.cameraDirection)).toBeLessThan(
    0.001,
  );

  await page.mouse.wheel(0, -1800);
  await expect
    .poll(async () => {
      const zoomed = await state(page);
      return measure(zoomed.camera, zoomed.orbitTarget);
    })
    .toBeLessThan(range * 0.5);
  const zoomed = await state(page);
  expect(zoomed.camera[1]).toBeGreaterThan(100);

  await drag(page, 680, 625, 90, -90);
  await expect
    .poll(async () =>
      measure(zoomed.orbitTarget, (await state(page)).orbitTarget),
    )
    .toBeGreaterThan(10);
  expect((await state(page)).orbitTarget[1]).toBeCloseTo(
    start.orbitTarget[1],
    5,
  );
  await expectCameraReadout(page);
});

test("buildings and ground upgrade while another review is still downloading", async ({
  page,
}) => {
  test.setTimeout(150_000);
  let release;
  const hold = new Promise((resolve) => (release = resolve));
  await page.route(
    "**/old-campus-quad-landscape-review/site.glb",
    async (route) => {
      await hold;
      await route.continue();
    },
  );
  const detailRequested = page.waitForRequest(
    "**/scene/johnson-rear-detail.json",
    {
      timeout: 65_000,
    },
  );
  const shaderErrors = [];
  page.on("console", (event) => {
    if (event.type() === "error" && event.text().includes("THREE.WebGLProgram"))
      shaderErrors.push(event.text());
  });
  try {
    await page.goto("/", { waitUntil: "commit" });
    await expect(page.locator("#app")).toHaveAttribute(
      "data-stage",
      "overview",
    );
    await expect
      .poll(
        async () => (await state(page)).progressiveBuildings?.visibleUpgrades,
        {
          timeout: 35_000,
        },
      )
      .toBeGreaterThan(0);
    await expect
      .poll(async () => (await state(page)).progressiveTerrain?.firstTileMs, {
        timeout: 35_000,
      })
      .toBeGreaterThan(0);
    const streaming = await state(page);
    expect(streaming.loadingHaze.progress).toBeGreaterThan(0);
    expect(streaming.loadingHaze.progress).toBeLessThan(1);
    expect(streaming.progressiveTerrain.total).toBe(100);
    expect(streaming.progressiveTerrain.added).toBeGreaterThan(0);
    expect(streaming.progressiveBuildings.firstDetailId).toBeTruthy();
    expect(streaming.detailQueue.settled).toBeLessThan(
      streaming.detailQueue.total,
    );
    await expect(page.locator("[data-view=first]")).toBeEnabled({
      timeout: 15000,
    });
    await drag(page, 550, 450, -210, 65, "left");
    await expect
      .poll(async () =>
        measure(streaming.cameraDirection, (await state(page)).cameraDirection),
      )
      .toBeGreaterThan(0.15);
    // Independent facade bytes should arrive before the held site.
    await detailRequested;
  } finally {
    release();
  }
  await expect(page.locator("#app")).toHaveAttribute("data-stage", "detail", {
    timeout: 85_000,
  });
  await expect
    .poll(async () => (await state(page)).progressiveBuildings.active)
    .toBe(0);
  await expect
    .poll(
      async () => {
        const scenery = (await state(page)).progressiveScenery;
        return scenery.ground === 100 && scenery.shown === scenery.total;
      },
      { timeout: 90_000 },
    )
    .toBe(true);
  expect(shaderErrors).toEqual([]);
});

test("scenery requests finish after a camera move and an isolated tile failure", async ({
  page,
}) => {
  test.setTimeout(210_000);
  const requests = [];
  let release;
  const hold = new Promise((resolve) => (release = resolve));
  let resumeGroup;
  const holdGroup = new Promise((resolve) => (resumeGroup = resolve));
  let bad;
  let hazeAtSceneryStart;
  await page.route("**/scenery-blocks/*.glb", async (route) => {
    const url = route.request().url();
    requests.push(url);
    if (requests.length === 1) await hold;
    if (requests.length === 2) bad = url;
    if (requests.length >= 2 && requests.length <= 4) await holdGroup;
    if (url === bad) return route.fulfill({ status: 404 });
    return route.continue();
  });
  try {
    await page.goto("/", { waitUntil: "commit" });
    await expect.poll(() => requests.length, { timeout: 90_000 }).toBe(1);
    const start = await state(page);
    hazeAtSceneryStart = start.loadingHaze;
    expect(hazeAtSceneryStart.progress).toBeLessThan(1);
    await expect(page.locator("[data-view=first]")).toBeEnabled();
    expect(start.sceneryBlocks.shown).toBe(0);
    expect(start.sceneryBlocks.active).toBeTruthy();
    await page.locator("#settings-open").click();
    await page.locator("#render-quality").selectOption("smooth");
    await page.locator("#settings-close").click();
    expect((await state(page)).quality.level).toBe("smooth");
    // Labels move as the scene settles. Start the rotation on bare canvas,
    // not on a label button that would deliberately open the building card.
    const point = await page
      .locator("#viewport canvas")
      .first()
      .evaluate((canvas) => {
        for (let y = 300; y < 520; y += 25) {
          for (let x = 480; x < 860; x += 30) {
            if (document.elementFromPoint(x, y) === canvas) return { x, y };
          }
        }
      });
    expect(point).toBeTruthy();
    await drag(page, point.x, point.y, -290, 85, "left");
    await expect
      .poll(async () =>
        measure(start.cameraDirection, (await state(page)).cameraDirection),
      )
      .toBeGreaterThan(0.15);
    expect(requests).toHaveLength(1);
    expect((await state(page)).loadingHaze.focus).toEqual(
      hazeAtSceneryStart.focus,
    );
  } finally {
    release();
  }
  try {
    await expect.poll(() => requests.length, { timeout: 30_000 }).toBe(4);
    await page.locator("#settings-open").click();
    await page.locator("#render-quality").selectOption("balanced");
    await page.locator("#settings-close").click();
    const blocks = (await state(page)).sceneryBlocks;
    expect(blocks.inFlight).toBe(3);
    expect(blocks.buffered).toBe(0);
  } finally {
    resumeGroup();
  }
  await expect
    .poll(async () => (await state(page)).sceneryBlocks.completed, {
      timeout: 150_000,
    })
    .toBe(true);
  await expect
    .poll(async () => (await state(page)).loadingHaze.progress)
    .toBe(1);
  const { sceneryBlocks, fallbackBuildingIds, buildings, loadingHaze } =
    await state(page);
  expect(loadingHaze.focus).toEqual(hazeAtSceneryStart.focus);
  expect(loadingHaze.radius).toBeGreaterThan(hazeAtSceneryStart.radius);
  expect(buildings).toBe(611);
  expect(fallbackBuildingIds).toEqual([]);
  expect(sceneryBlocks.failed).toEqual([
    new URL(bad).pathname.replace(/^.*?(?=scenery-blocks)/, ""),
  ]);
  expect(sceneryBlocks.shown).toBe(sceneryBlocks.total - 1);
  expect((await state(page)).quality.mode).toBe("balanced");
  expect(new Set(requests).size).toBe(sceneryBlocks.total);
  expect(requests.filter((url) => url === bad)).toHaveLength(2);
});

test("an excluded building keeps its physical model while the directory is filtered", async ({
  page,
}) => {
  await page.goto("/?interior=roof-72c79877&interior_mode=overview", {
    waitUntil: "commit",
  });
  await expect(page).not.toHaveURL(/interior=/);
  await expect(page.locator("[data-space=interior]")).toHaveCount(0);
  await expect(page.locator("#app")).toHaveAttribute("data-stage", "detail", {
    timeout: 85_000,
  });
  const ids = Object.keys(buildingScope.backgroundOnly);
  expect((await state(page)).buildings).toBe(611);
  expect((await state(page)).backgroundBuildings).toBe(ids.length);
  const names = await page.evaluate(() =>
    window.__campus.selectableBuildingIds(),
  );
  const excluded = new Set(ids);
  expect(names.filter((id) => excluded.has(id))).toEqual([]);
  const labels = await page
    .locator(".building-label")
    .evaluateAll((nodes) => nodes.map((node) => node.dataset.buildingId));
  expect(labels.filter((id) => excluded.has(id))).toEqual([]);
  expect(await page.evaluate(() => __campus.collisionCheck(-890, -454))).toBe(
    true,
  );
  expect(names).toEqual(
    expect.arrayContaining([
      "context-oc-hayward",
      "roof-5ded2bf0",
      "roof-4cf339e8",
      "roof-a997a75f",
      "roof-b36ba733",
    ]),
  );
  expect(names).toHaveLength((await state(page)).buildings - ids.length);
  const retiredIds = [
    "alder-gopuran",
    "roof-2cbfcd06",
    "roof-5f1a5ce2",
    "roof-e3c224a3",
    "garden-detached-170532",
    "roof-f0cd697a",
    "roof-8826f960",
  ];
  const exteriors = new Map(
    await page.evaluate(() =>
      __campus.namedBuildings().map(({ id, name }) => [id, name]),
    ),
  );
  for (const id of retiredIds) {
    expect(buildingScope.backgroundOnly[id]).toBeTruthy();
    expect(exteriors.get(id)).toBe(buildingScope.backgroundOnly[id]);
  }
  expect(
    await page.evaluate(() =>
      __campus.entranceInfo().some(({ id }) => id === "roof-5c1f7c13"),
    ),
  ).toBe(false);
  for (const name of [
    ...retiredIds.map((id) => buildingScope.backgroundOnly[id]),
    "The Maverick Hotel",
    "Rainier Building",
    "The Rive Eugene",
    "Alderwood Manor",
    "Moss Street Children's Center",
  ]) {
    const search = page.locator("#building-search-input");
    await search.fill(name);
    await expect(page.getByRole("option", { name, exact: true })).toHaveCount(
      0,
    );
    await search.press("Enter");
    expect((await state(page)).selectedBuilding).toBeNull();
  }
});

test("Overview pans across labels and keeps wheel zoom and left rotation responsive", async ({
  page,
}) => {
  test.setTimeout(120_000);
  await page.goto("/", { waitUntil: "commit" });
  await expect(page.locator("#app")).toHaveAttribute("data-stage", "detail", {
    timeout: 85_000,
  });
  for (let step = 0; step < 3; step++) {
    const initial = await state(page);
    await drag(page, 604, 704 - step * 35, -60, 15);
    await expect
      .poll(async () =>
        measure(initial.orbitTarget, (await state(page)).orbitTarget),
      )
      .toBeGreaterThan(4);
    const label = await page.evaluate(() => {
      for (const item of document.querySelectorAll(
        ".building-label:not([hidden])",
      )) {
        const r = item.getBoundingClientRect();
        const x = r.x + r.width / 2,
          y = r.y + r.height / 2;
        if (
          x > 360 &&
          x < 1110 &&
          y > 210 &&
          y < 690 &&
          document.elementFromPoint(x, y) === item
        )
          return [x, y];
      }
      return null;
    });
    expect(label).toBeTruthy();
    const beforeZoom = await state(page);
    const radius = measure(beforeZoom.orbitTarget, beforeZoom.camera);
    await page.mouse.move(...label);
    await page.mouse.wheel(0, -360);
    await expect
      .poll(async () => {
        const zoom = await state(page);
        return measure(zoom.orbitTarget, zoom.camera) / radius;
      })
      .toBeLessThan(0.9);
    const zoom = await state(page);
    const panOverLabel = await page.evaluate(() => {
      const element = [
        ...document.querySelectorAll(".building-label:not([hidden])"),
      ]
        .map((item) => {
          const r = item.getBoundingClientRect();
          return [item, r.x + r.width / 2, r.y + r.height / 2];
        })
        .find(
          ([item, x, y]) =>
            x > 360 &&
            x < 1110 &&
            y > 210 &&
            y < 690 &&
            document.elementFromPoint(x, y) === item,
        );
      return element?.slice(1) ?? null;
    });
    expect(panOverLabel).toBeTruthy();
    await drag(page, ...panOverLabel, 65, -32);
    await expect
      .poll(async () =>
        measure(zoom.orbitTarget, (await state(page)).orbitTarget),
      )
      .toBeGreaterThan(4);
    const panned = await state(page);
    expect(panned.selectedBuilding).toBeNull();
    await drag(page, 650, 738, 45, -14, "left");
    await expect
      .poll(async () =>
        measure(panned.cameraDirection, (await state(page)).cameraDirection),
      )
      .toBeGreaterThan(0.04);
    await expectCameraReadout(page);
  }
});

test("a walk on the collision snapshot survives the detail handoff", async ({
  page,
}) => {
  test.setTimeout(120000);
  let release;
  const held = new Promise((resolve) => (release = resolve));
  let attempts = 0;
  await page.route("**/scene/*/site.glb", async (route) => {
    await held;
    if (
      route.request().url().endsWith("/zirc-exterior-review/site.glb") &&
      ++attempts === 1
    )
      return route.fulfill({ status: 503 });
    await route.continue();
  });
  let walked;
  try {
    await page.goto("/", { waitUntil: "commit" });
    await page.locator("[data-view=first]").click();
    await expect(page.locator("#directions-open")).toBeHidden();
    const start = await state(page);
    expect(start.walkReady).toBe(true);
    expect(start.view).toBe("first");
    await page.locator("#viewport").focus();
    await page.keyboard.down("w");
    await expect
      .poll(async () => measure(start.player, (await state(page)).player))
      .toBeGreaterThan(0.1);
    await page.keyboard.up("w");
    walked = await state(page);
  } finally {
    release();
  }
  await page.waitForFunction(() => !!window.__campus, null, { timeout: 90000 });
  const after = await state(page);
  expect(after.view).toBe("first");
  expect(attempts).toBe(2);
  expect(after.sceneryBlocks.total).toBe(110);
  for (const i of [0, 2])
    expect(after.player[i]).toBeCloseTo(walked.player[i], 2);
  await expect(page.locator("#directions-open")).toBeVisible();
});
test("a corrupt overview packet falls back to the independent footprint map", async ({
  page,
}) => {
  await page.route("**/scene/campus-fast.bin", (route) =>
    route.fulfill({ body: "truncated" }),
  );
  await page.route("**/scene/manifest.json", (route) =>
    route.fulfill({ status: 503 }),
  );
  await page.goto("/");
  await expect(page.locator("#app")).toHaveAttribute("data-stage", "overview");
  const preview = await state(page);
  expect(preview.overviewBuildings).toBe(611);
  expect(preview.crowns).toBe(0);
  await expect(page.locator("[data-view=first]")).toBeDisabled();
});

test("a stalled ground image and invalid collision packet leave orbit controls usable", async ({
  page,
}) => {
  await page.route("**/scene/campus-ground.webp", () => {});
  await page.route("**/scene/campus-walk.bin", (route) =>
    route.fulfill({ body: "invalid" }),
  );
  await page.route("**/scene/*/site.glb", () => {});
  await page.goto("/", { waitUntil: "commit" });
  await expect(page.locator("#app")).toHaveAttribute("data-stage", "overview");
  await expect
    .poll(async () => (await state(page)).detailQueue.total)
    .toBeGreaterThan(100);
  const before = await state(page);
  expect(before.surfaceMap).toBe(false);
  expect(before.crowns).toBeGreaterThan(1000);
  await drag(page, 550, 450, 180, 110);
  await expect
    .poll(async () => measure(before.camera, (await state(page)).camera))
    .toBeGreaterThan(1);
  await expect(page.locator("[data-view=first]")).toBeDisabled();
});
