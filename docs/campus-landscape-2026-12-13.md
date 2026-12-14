# Campus landscape update and frontage screen · 2026-12-13

## What is in the viewer

- Pioneer Cemetery now includes Memorial Square, updated markers and planting, the GAR plot, Kelley Drive and the north section of Risdon Lane. The landscape has separate render and walking surfaces. The viewer checks that the replacement lawn matches the original mesh before cutting it. Rankin frontage and the inner grid depend on the new landscape descriptor.
- Science Walk connects the sundial area and Agate Green. The glazed Deschutes Bridge crosses above the walk. Its editable source depends on both Science Walk and the existing northeast science building group.
- Central campus greens, five campus tree plaques and their memorial planting are registered independently of the cemetery. The prior vegetation is retained when a required package cannot load.

The source specifications live in [data/metadata](../data/metadata/). The corresponding builders in [scripts](../scripts/) write to a staging directory. For the two plaque and memorial planting builders supply `--stage`. The Science Walk, Deschutes, central greens and two cemetery builders also require `--audit`. Use Shapely 2.1 or later for constrained triangulation. The seven model exports and descriptors were compared byte for byte with their installed copies. [Archive checksums](../data/asset-sources/manifest.json) and [viewer overrides](../apps/web-preview/viewer-overrides.json) identify this downstream configuration.

## Interpreting the [495-segment CSV](road-frontage-screen-2026-12-13.csv)

This is a research snapshot. It has no effect on search, labels, interiors, walkability, or which packages are installed. Each key combines the source feature ID and the beginning and end distances in metres. The two ID columns contain space-separated sets, with an empty cell for an empty set.

For each segment, count each building footprint at most once within 25 metres of its polyline in local east/north coordinates. The [building scope](../apps/web-preview/data/building-scope.json) splits the 611 identities into 91 tracked and 520 background buildings. A segment with at least three background buildings and more background than tracked buildings is a candidate to stop further work. The screen classifies a segment with only tracked neighbors and one nearer than 10 metres as a keep candidate. Of the remaining segments, those with fewer than three neighbors require additional evidence. The rest are keep candidates.

| Screen | Stop candidates | Keep candidates | Insufficient data |
| --- | ---: | ---: | ---: |
| Original comparison | 180 | 49 | 266 |
| All 611 buildings, straight chords | 215 | 45 | 235 |
| All 611 buildings, original polylines | 216 | 44 | 235 |

The final column records the screen before exceptions. A nearby building or navigation buffer does not prove a physical connection. Station platforms, perimeter paths, entrances and mixed-use asset packages require separate review. This release does not deploy candidate removals, the Knight Law north yard shortcut, the East 17th infill, the Glenwood extension or the proposed Millrace west extension.

Research input fingerprints (SHA-256)

- Reconstructed building footprint snapshot `d2a65b1b9ce3f47827d6c22c06af07ca67aea2a65ac2ecbc2fff8b333aee054d`
- Original-polyline screen `0a69a6337f317e7866ca6bd0104911ae3f4b3ee4c4e9406c1250f4cee0de8bba`
- Building scope `d47d3d422610d556e3c7e5e959fd3fb3a7e1eb3435df448be00197181b5e3d38`
