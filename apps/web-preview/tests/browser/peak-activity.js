// SPDX-License-Identifier: Apache-2.0
// The existing rig, vehicle and wildlife counts describe midday in Eugene.
// Keep native performance marks, resource timing and animation time intact.
export function atNoon(page) {
  return page.addInitScript(() => {
    Date.now = () => Date.parse("2026-07-16T19:00:00Z");
  });
}
