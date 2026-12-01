export const DEFAULT_BATCHED_BUILDINGS = 2;
import { expect } from "@playwright/test";
import scope from "../../data/building-scope.json" with { type: "json" };

export const isBackgroundBuilding = (id) =>
  Object.hasOwn(scope.backgroundOnly, id);

export async function expectDirectorySelection(page, input, id, query) {
  await input.fill(query);
  const match = page
    .getByRole("option")
    .filter({ hasText: scope.backgroundOnly[id] || query });
  if (isBackgroundBuilding(id)) {
    await expect(match).toHaveCount(0);
  } else {
    await match.first().click();
    await expect
      .poll(() => page.evaluate(() => __campus.getState().selectedBuilding))
      .toBe(id);
  }
}
export const DEFAULT_SELECTABLE_BUILDINGS = 611;
export const DEFAULT_ENTRANCES = 458;
export const HAYWARD_PRACTICE_CONTEXT_TREE_REMOVALS = 9;
export const HAYWARD_SQUARE_CONTEXT_TREE_REMOVALS = 8;
export const HAYWARD_MIDBLOCK_CONTEXT_TREE_REMOVALS = 10;
export const SOUTHWEST_CONTEXT_TREE_REMOVALS = 3;
export const KINCAID_CONTEXT_TREE_REMOVALS = 1;
export const KENDALL_CONTEXT_TREE_REMOVALS = 2;
export const SCIENCE_GREEN_CONTEXT_TREE_REMOVALS = 1;
export const SCIENCE_GREEN_WEST_CONTEXT_TREE_REMOVALS = 1;
export const OLD_CAMPUS_QUAD_CONTEXT_TREE_REMOVALS = 2;
const UNIVERSITY_HALL_WALK_CONTEXT_TREE_REMOVALS = 2;
export const DEFAULT_BACKGROUND_TREES =
  248 -
  HAYWARD_PRACTICE_CONTEXT_TREE_REMOVALS -
  HAYWARD_SQUARE_CONTEXT_TREE_REMOVALS -
  HAYWARD_MIDBLOCK_CONTEXT_TREE_REMOVALS -
  SOUTHWEST_CONTEXT_TREE_REMOVALS -
  KINCAID_CONTEXT_TREE_REMOVALS -
  KENDALL_CONTEXT_TREE_REMOVALS -
  SCIENCE_GREEN_CONTEXT_TREE_REMOVALS -
  SCIENCE_GREEN_WEST_CONTEXT_TREE_REMOVALS -
  OLD_CAMPUS_QUAD_CONTEXT_TREE_REMOVALS -
  UNIVERSITY_HALL_WALK_CONTEXT_TREE_REMOVALS;
export const CENTRAL_CAMPUS_PILOT_TREE_REMOVALS = 54;
export const EAST_THIRTEENTH_PILOT_TREE_REMOVALS = 1;
export const SOUTHWEST_PILOT_TREE_REMOVALS = 3;
export const KINCAID_PILOT_TREE_REMOVALS = 10;
export const KNIGHT_PLAZA_PILOT_TREE_REMOVALS = 1;
export const MUSEUM_STAIR_PILOT_TREE_REMOVALS = 1;
export const BAILEY_PILOT_TREE_REMOVALS = 5;
export const DEFAULT_PILOT_TREES =
  231 -
  CENTRAL_CAMPUS_PILOT_TREE_REMOVALS -
  EAST_THIRTEENTH_PILOT_TREE_REMOVALS -
  SOUTHWEST_PILOT_TREE_REMOVALS -
  KINCAID_PILOT_TREE_REMOVALS -
  KNIGHT_PLAZA_PILOT_TREE_REMOVALS -
  MUSEUM_STAIR_PILOT_TREE_REMOVALS -
  BAILEY_PILOT_TREE_REMOVALS;
export const DEFAULT_VISIBLE_SOURCE_TREES =
  DEFAULT_PILOT_TREES + DEFAULT_BACKGROUND_TREES;
const DEFAULT_CONTEXT_ROOF_TREATMENTS = 2;

// Earlier review baselines restore only their own source buildings and roof treatments.
export function exteriorCounts({ buildings = 0, batched = 0, roofs = 0 } = {}) {
  return [
    DEFAULT_SELECTABLE_BUILDINGS + buildings,
    DEFAULT_BATCHED_BUILDINGS + batched,
    DEFAULT_CONTEXT_ROOF_TREATMENTS + roofs,
  ];
}
