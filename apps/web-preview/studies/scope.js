// Keep the original downloads intact when a building leaves the directory.
import scope from "../data/building-scope.json" with { type: "json" };

export function visibleStudies(entries) {
  return entries.filter(
    ({ buildingId }) =>
      buildingId == null || !Object.hasOwn(scope.backgroundOnly, buildingId),
  );
}
