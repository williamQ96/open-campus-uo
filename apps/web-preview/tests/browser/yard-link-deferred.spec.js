// SPDX-License-Identifier: Apache-2.0
import { expect, test } from "@playwright/test";
import scope from "../../data/building-scope.json" with { type: "json" };

for (const device of ["desktop", "phone"]) {
  test(`deferred north yard link stays out of the default ${device} scene`, async ({
    page,
  }) => {
    const requests = [];
    const warnings = [];
    page.on("request", (request) => {
      if (request.url().includes("/knight-law-north-yard-link-review/"))
        requests.push(request.url());
    });
    page.on("console", (message) => {
      if (
        /Independent exterior review path touches an existing node/i.test(
          message.text(),
        )
      )
        warnings.push(message.text());
    });
    if (device === "phone")
      await page.setViewportSize({ width: 390, height: 844 });
    await page.goto("/", { waitUntil: "commit" });
    await page.waitForFunction(() => window.__campus?.getState().ready);
    const snapshot = await page.evaluate(() => {
      const app = window.__campus;
      const state = app.getState();
      return {
        count: state.buildings,
        background: state.backgroundBuildings,
        surfaces: [
          [242.37, -422.65],
          [268, -420.5],
          [287.229, -419.398],
        ].map(([east, north]) => {
          const sample = app.terrainCheck(east, -north);
          return [
            Number.isFinite(sample.standing),
            Object.hasOwn(sample, "knight-law-north-yard-link-paving"),
            app.collisionCheck(east, -north),
          ];
        }),
      };
    });
    expect(requests).toEqual([]);
    expect(warnings).toEqual([]);
    expect(snapshot).toEqual({
      count: 611,
      background: Object.keys(scope.backgroundOnly).length,
      surfaces: Array(3).fill([true, false, false]),
    });
  });
}
