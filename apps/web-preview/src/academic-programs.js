// SPDX-License-Identifier: Apache-2.0
import directory from "../data/academic-programs.json" with { type: "json" };

// UO lists academic contacts and facilities. An association does not imply
// every course meets here. Search starts with the viewer's selectable IDs.
export function programsFor(id) {
  return Object.hasOwn(directory.buildings, id) ? directory.buildings[id] : [];
}
