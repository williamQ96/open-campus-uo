# Project development log

**English** | [简体中文](DEVELOPMENT_LOG.zh-CN.md)

This log belongs only to **Open Campus: UO**. Update it alongside each project change with the intent, resulting behavior, verification and publication status. Keep entries newest first; append corrections instead of rewriting past results. Link existing evidence rather than reconstructing an unverified history. English is the default; keep the Chinese companion consistent.

Reusable methods, algorithms, contracts and validation practices belong in the upstream [methodology log](https://github.com/williamQ96/open-geospatial-to-3d-reconstruction-pipeline/blob/main/METHODOLOGY_LOG.md). Do not copy this campus development log or campus-specific release notes into upstream. The methodology log is maintained in the separate upstream repository.

## 2026-12-31 - Published the campus environment and verified parking on Pages

[Pages run 53073195796](https://github.com/williamQ96/open-campus-uo/actions/runs/53073195796) deployed [b140f16](https://github.com/williamQ96/open-campus-uo/commit/b140f1654e2cd3f35730ac0d2c5c3562a6ffb33a) to the [public map](https://williamq96.github.io/open-campus-uo/). This release includes the eight exterior refinements, Old Campus and Carson landscapes, daylight and seasons, time-based foot traffic and the campus ground and parking layers documented below.

Fresh Chrome desktop and phone-emulated sessions each matched all 611 building IDs (84 tracked, 527 background), with no fallback. Both completed 170 detail tasks, 110 scenery blocks, 24 planting blocks, the 78 previous finishes and all eight new exteriors. Each verified 39 deployed files against local production SHA-256 digests. The larger campus GLB was fetched separately for hashing after DevTools evicted the response. Neither run reported a site request failure or page error.

The map displayed 2,691 inferred bays and reused 157 marked positions. Parked vehicle collision counts followed activity on / off / restored at 446 / 0 / 446 on desktop and 223 / 0 / 223 in phone emulation. The noon preview reached 120 and 60 people respectively. Desktop also checked HEDCO, 445 active lights at night, all four seasons and the neutral setting. Evidence is stored locally in `opencampus-hourly/release-b140f16/live-verified.json` and matching screenshots. These observations cover the deployed viewer, not physical parking capacity or a physical phone test.

## 2026-12-31 - Ground cover, lane paint and parking across the complete scene (local)

Replaced the uniform green fallback across the 2 × 2 km Eugene map, including surrounding streets, with locally generated terrain masks. The [ground sources and rebuild notes](docs/ground-cover.md) distinguish mapped features from estimates. The OpenStreetMap extract identifies 150 surface parking areas, 719 street and service ways, 1,032 walking and cycling features and 473 green or recreation parcels. The map credits OpenStreetMap contributors and offers the adapted ODbL data in About. Existing plaza, court, garden, water and site materials remain in place.

Fitted 2,691 estimated bays in 97 areas and reused 157 marked positions in five existing site layers without drawing over their stripes. Other parking areas can retain paving without extra rows. A deterministic sample parks 446 vehicles on desktop and 223 on the phone profile. This is not surveyed capacity or live occupancy. Close views use the project car, SUV and van. Distant vehicles share one simplified batch. Activity Off also clears their collision. Day and night, wireframe-independent collision, building tracking and the existing route graph remain separate.

An initial real-time overlay on the fast preview slowed startup in testing. Re-baked the overview with the ground included, deferred the detailed mask and installed paint and parking in slices after the usual completion mark. The first ground image grew from 187,760 to 308,444 bytes. Three cold local Chrome runs per version and viewport gave median colored overview / walk readiness of 617 / 657 → 595 / 640 ms on desktop and 680 / 725 → 577 / 616 ms in phone emulation. The settled overview used 221 → 224 and 109 → 112 draws respectively. All 12 runs loaded 611 buildings and 110 original scenery blocks. These samples do not establish public network or physical phone performance.

Format, build, 274 unit tests, 7 Chrome regressions and 13 same-camera comparisons passed. Checked corrupt-mask fallback, car collision and removal, and no intersecting parked vehicle footprints against the other vehicles, installed building outlines, fixture boxes, tree records, aisle and walk centerlines and original navigation edges. Local evidence is in `opencampus-hourly/grounds-0101/compare.html` and `verification.json`. Uncommitted, not pushed or deployed.

## 2026-12-31 - Campus foot traffic follows the Eugene clock (local)

Live time and time previews now set the number of walkers and riders shown in the outdoor clock panel. Traffic rises most quickly from 08:00 to 09:00, tapers after 18:00 and falls to one walker at midnight. Off clears all activity. At noon, Low, Mid and High target 32, 120 and 200 people on desktop and 16, 60 and 96 on mobile. The previous default was 12. These are simulated numbers. Fixed characters, cars, parked props and wildlife are excluded from the people count.

The additional crowd module loads after scene completion. Route checks and spawning run in small batches across frames. The current scene supplies 82 walking routes including the two landscaped courts. Visible extra walkers share a single instanced draw in Overview, with at most two extra full rigs near the player on desktop and one on mobile. Local collision queries use a spatial grid. Sustained frame pressure reduces the extra population, then restores it gradually without changing the selected density.

Formatting, production build, 270 unit tests and 10 Chrome regressions passed. Fixed-count tests now use Eugene noon and the scooter export check uses the existing 5,244 vertices with exact position parity. At Mid the desktop sweep recorded 14, 74, 120, 58 and 1 people at 08:00, 08:30, noon, 19:30 and midnight. Three local cold starts per version and viewport loaded all 611 buildings in each run. Median colored overview / walking readiness went from 568 / 605 to 566 / 607 ms on desktop and 545 / 584 to 544 / 585 ms in Chrome phone emulation. Settled overview draw calls increased from 220 to 221 and 108 to 109 respectively. Local evidence is in `opencampus-hourly/crowd-1231/compare.html` and `bench-results.json`. No physical phone or hosted speed claim. Local only, no push or deployment.

## 2026-12-31 - Eugene daylight, seasons and campus lighting (local)

Reproduced the unchanged daytime render at 23:36. Preview and live time now drive sky, haze, scene lighting, a translucent night veil and warm window emission. A fresh outdoor visit starts without a season and uses the live clock in daylight or a noon preview outside daylight. Day and Night select noon and 23:00. Twilight uses illustrative 05:30–07:30 and 18:00–20:00 intervals. The side controls select wildflowers, sunbeams, red foliage, light snow or no season independently. The indoor trip preserves the session, and closing the clock immediately restores walking input.

The [site generator](scripts/build-environment-sites.py) reuses 77 lamp positions in the current scene and infers road and path verges. Live clearance checks admitted 368 new posts. Globes, halos and draped light pools share batches. Glazing and canopy colours use material heuristics. Lamp locations and illumination are estimates, not a campus lighting survey.

Local verification passed formatting, 266 unit tests and five Chrome browser tests. Matched 23:36 views, snow motion, fresh visits, the Straub basement round trip, touch input and first-person, follow and overview modes were checked. Production desktop and mobile emulation each loaded 611 buildings, 110 original scenery blocks, 24 grove blocks and the eight preceding exterior updates. See local `opencampus-hourly/seasons-1231/compare.html` and `verified.json`. No push or deployment.

## 2026-12-31 - Old Campus Quadrangle and Carson grounds (local)

Added the Allen and Friendly approaches, a planted walk junction, the Carson and Health Services connections, two cycle shelters and a sand court. The [landscape inputs](data/metadata/quad-carson-grounds.json) record the 2021 and 2025 Lane County image requests, UO tree inventory and inferred geometry. No aerial pixels are bundled. Canopy sizes are restrained for visibility. Obscured alignments, benches, lights and beds are estimated. The sand court is offset west to avoid an existing tree. This is an illustrative route network.

The [generator](scripts/build-campus-groves.py) fits both grounds to the L2 terrain. The verified sites contribute 283 walk segments, about 1.29 km. The scenery queue streams 86 trees and understory in 24 blocks. Tree collisions arrive with each successful block. Furniture and walks depend on their corresponding surface. An invalid Old Campus package retained the prior lawn. A lost Carson tile left no invisible trunks. The unrelated sites, prior finishes and original 110 scenery blocks remain in place.

Formatting, 262 unit tests, eight Chrome regressions, the production build and a repeat asset hash comparison passed. Desktop Chrome and mobile emulation loaded 611 buildings and all 134 scenery and planting blocks. Each checked 2,570 path samples without a collision or missing surface. Each of the eight fixed views added one draw call. Local evidence is in `opencampus-hourly/courts-1231/verified.json` and `compare.html`. No push or deployment.

## 2026-12-31 - Eight exterior studies with missing side walls and roof detail (local)

Refined Knight Library, Gerlinger Annex, Jordan Schnitzer Museum of Art, Frohnmayer Music Building, Student Recreation Center, Esslinger Hall, Student Tennis Center and Erb Memorial Union. The [rebuild script](scripts/build-uo-envelopes.py) uses the seven registered site meshes, terrain and tracked IDs. It fits 200 wall sections and 93 roof fields, with separate treatments for the library pavilion, blind museum bays, music wing, sports halls and union. The additions are inferred. The existing site geometry, entrances, collisions and navigation inputs remain unchanged. No model grade was raised.

The optional 453,489-byte layer adds 67,882 triangles to the existing indexed building meshes. The same desktop overview went from 212 to 214 draws. A corrupt layer left all 78 previous finishes available. Production builds in Chrome on desktop and mobile emulation loaded all 611 buildings, 110 scenery blocks and eight additions. Formatting, 260 unit tests and seven targeted browser tests passed. Local evidence is in `opencampus-hourly/envelopes-1231`, including 15 matching camera pairs and a 14-view comparison page. No push or deployment.

## 2026-12-31 - Verified paving, interiors and public art on Pages

[Pages deployment](https://github.com/williamQ96/open-campus-uo/actions/runs/52988133381) published [966fda7](https://github.com/williamQ96/open-campus-uo/commit/966fda773413220802fd57d034e0f6400155c79e). Desktop Chrome and mobile emulation each loaded 611 buildings without fallback, 110 scenery blocks and the 836-joint layer without site errors. Their first coloured overviews appeared at 1.12 s and 0.75 s in these single runs. Desktop checks verified all 48 sculpture tiles and eight new art downloads, and traversed [Straub](https://williamq96.github.io/open-campus-uo/?interior=roof-5ded2bf0&interior_mode=visit) from 1F to B1 and back. Mobile also opened both interior templates.

Three of the four local SwiftShader timeouts passed at 120 s. The remaining classroom round trip took about 150 s in a separate run with the same assertions. The trace spent 63 s waiting for outdoor streaming to finish before entry. No repository timeout changed. Reference media passed. The separate full browser job was still running. This follow-up only records results.

## 2026-12-31 - Paving, interior finishes and eight public art models

Rechecked 11,500 accepted details. The local assemblies contain 196 interior floor models and 95 walkway blocks. The public viewer uses only the most frequent cap and skirting profiles per building across 51 tracked buildings. Floor geometry and room records stay in the local study. The illustrative Straub model now has turned stair posts, panelled walls and profiles that stop at the door casings. This model is unsuitable for wayfinding.

The optional close-range layer follows 836 scored joints across verified paving, including 37 moved along their original segments. We held 138 without full support, 16 over discontinuities and 10 on roads. One draw at most covers the 15 / 24 / 36 m quality ranges. The [model library](https://williamq96.github.io/open-campus-uo/studies/#art-007) adds public art studies 007, 008, 048, 050, 065, 073, 078 and 079. Their mounting positions still need field calibration. No new placements or source photographs are included.

Before publication, formatting, 257 unit tests and the production build passed. Chrome loaded 611 buildings and 110 scenery blocks at desktop and mobile sizes, checked eight art file digests on desktop and completed the two-way stair walk. Hardware Chrome passed all eight interior cases. Four software-rendered entrance tests exceeded the initial local 60 s limit. Pages verification is pending.

## 2026-12-29 - Verified all 24 sculpture records on Pages

[Pages deployed](https://github.com/williamQ96/open-campus-uo/actions/runs/52656893133) [9d607cc](https://github.com/williamQ96/open-campus-uo/commit/9d607cc8ece022b6f1c0d1b522edd4cd243037cd) from main. Desktop Chrome opened [Thinker Duck](https://williamq96.github.io/open-campus-uo/?art=069) on Auto/Fine. Mobile emulation opened [Yell-O](https://williamq96.github.io/open-campus-uo/?art=066) on Auto/Balanced. Each session fetched 24 base tiles plus the target's detail and loaded 611 buildings without fallback and 110 scenery blocks. The desktop quality round trip reused the cached mesh. Page and site response error counts were zero. Separate checks matched all 48 tile hashes (4,524,144 bytes), the entry page and the campus script. Reference-media CI passed. The separate full browser suite was still running at verification. No assets changed in this follow-up.

## 2026-12-29 - Museum and courtyard sculpture groups and two Duck studies

Added [eight outdoor records](docs/uo-art.md#third-installation-and-duck-sculptures), bringing the viewer to 24. Music, mammoth and LLC groups use individual contacts and obstacles with shared base/detail downloads. Either LLC disc can trigger the detail upgrade. A verified replacement retires the old McKenzie standing stone. Its identity as Keeper is inferred. Lillis retains one existing drum and its plaques. Ford uses a single low disk with pavement fitted to the corrected grade. The Duck meshes are derived from user-supplied photos, with no image files or working projects published.

The earlier 16 pairs are unchanged. Eight new bases total 273,940 bytes, with 1,426,532 bytes of optional detail. Verified the eight site views plus the second LLC disc, existing collision behavior and a two-failure Keeper fallback. Desktop and touch-emulated production Chrome loaded 611 buildings, 110 scenery blocks, all 24 bases and one targeted detail each. The local suite passed 255 unit and six browser checks, formatting and build. Release pending at entry time. Updated the local viewer override hash only.

## 2026-12-29 - Verified the second sculpture rollout

[Pages deployed](https://github.com/williamQ96/open-campus-uo/actions/runs/52647749912) [25312f3](https://github.com/williamQ96/open-campus-uo/commit/25312f371887ab0bfaca563cdde6ba477f22ead0) from main. Desktop Chrome opened [Pegasus](https://williamq96.github.io/open-campus-uo/?art=045), and the touch viewport opened [Life Dugout](https://williamq96.github.io/open-campus-uo/?art=037). Both fetched all 16 bases, the respective close-up, 611 buildings without fallback and 110 scenery blocks. Neither session reported page or site response errors. Switching quality reused the desktop detail. Separate verification matched all 32 deployed tile hashes (2,823,672 bytes) plus the entry page and campus script. Reference-media CI passed. The full browser suite was still running at this check. This entry changes only the release records.

## 2026-12-29 - Second outdoor sculpture set

Placed [eight more art studies](docs/uo-art.md#second-installation) with stable location links and 16 pinned base and close-up tiles. The original eight pairs are byte-identical. The new base tier totals 260,344 bytes. The existing view-prioritized scenery queue and quality controller manage all 16 works. Pegasus uses its shaft as the mounting pivot on the library roof, with no new barrier at street level. Life Dugout shows one vessel and column. Deadfall shows the upright piece. The placement table identifies estimates.

Local checks passed for all eight viewpoints, all 252 unit tests, three targeted browser cases, formatting and the production build. Desktop and touch-emulated Chrome loaded 611 buildings, 110 landscape blocks and 16 base studies. Changing quality reused the downloaded detail. Pending Pages rollout at entry time. No viewer or pipeline pin change.

## 2026-12-29 - Verified the first sculpture release on Pages

Remote main advanced to [a91c171](https://github.com/williamQ96/open-campus-uo/commit/a91c1718c71550a64fd050413169525a3fb3d9b2). [Deployment succeeded](https://github.com/williamQ96/open-campus-uo/actions/runs/52588002568). Desktop Chrome opened [Luna](https://williamq96.github.io/open-campus-uo/?art=038) at Auto/Fine. Touch emulation opened [Akbar’s Garden](https://williamq96.github.io/open-campus-uo/?art=005) at Auto/Balanced. Both loaded 611 buildings without fallback, 110 scenery blocks and all eight base pieces. The live page and script matched the production build. All 16 tile hashes matched in separate asset checks (1,279,092 bytes). No page or site response errors occurred. The desktop quality round trip reused the cached near mesh. The separate full browser CI job was still running at verification. This entry changes documentation only.

## 2026-12-29 - Eight outdoor sculpture placements and adaptive detail

Added [eight campus studies](docs/uo-art.md), their provenance, player and routing footprints and direct location links. Existing pads, the Knight Library garden, the PLC plinth and Kendall gravel determine contact elevations. Surveyed dimensions are not available for every axis. The location ledger records estimates and the distinction between an artwork and its mount.

The 263,860 bytes of base geometry share the scenery queue and its bounded upload budget. Near models use the current quality level with hysteresis. Failure or camera motion leaves the base available. A local production test loaded 611 buildings and 110 scenery blocks in desktop and mobile Chrome. All eight sites passed individual inspection and collision checks. Switching quality reused the cached detail. All 251 unit tests, six targeted browser checks, formatting and build passed. Pending publication at the time of this entry. No upstream pin change.

## 2026-12-29 - Verified Eugene clock and NPC circulation on Pages

Fast-forwarded remote main to [ef8abe0](https://github.com/williamQ96/open-campus-uo/commit/ef8abe0b719441e8c04aecf6c6bd050b575693ed). The [Pages build and deployment](https://github.com/williamQ96/open-campus-uo/actions/runs/52515852394) succeeded. An isolated Chrome session matched the HTML, campus script, map and two indoor scripts to the production build. All 611 buildings and 110 scenery blocks loaded without fallback. High density yielded 74 active objects and 36 generated routes. All ten riders used loops. Activity off cleared all ordinary bodies, and restoring high density restored the sampled trip. The clean overview used 148 draws at the sampled position.

A 5× Eugene preview persisted into Straub. The tester walked 1F → B1 → 1F, returned to live time in the building and confirmed live mode back outside. The browser reported no page or site-response errors. This follow-up updates release records only.

## 2026-12-29 - Outdoor NPC circulation

Generated additional footpath runs from installed site paving, spread seeded pedestrian and rider spawns across them and retained dormant trips when density is reduced. Added right-hand cycling loops, approach braking, bounded retries and walking turnbacks at blocked pinch points. Used lazy surface sampling to keep precise ground queries off the initial route scan. Fixed-seed two-minute Quad simulations reduced the longest high-density stop from 117.5 to 2.25 seconds. The full campus trial included 74 activity objects and no sampled overlaps. Verified 248 unit tests, viewer hashes, formatting, production build and targeted browser checks.

Combined the clock and outdoor activity for release. See the [sixth execution record](docs/zh-CN/l5-execution-06.md). Online verification follows deployment.

## 2026-12-28 - Local Eugene calendar preview and fifth modeling batch

Added a campus time dialog for local dates, preview speed and returning to the current Eugene time. Paused the preview while hidden and retained it across indoor visits when session storage is available. Walking, daylight and NPC schedules are unchanged. Verified 244 unit tests, formatting, viewer hashes, production build and Chrome checks for the Straub return, daylight saving transitions and a simulated narrow display.

Rechecked 876 accepted studies and inspected 97 completed outputs in an open batch. Prepared 11,500 distinct modeling tasks with independent geometry checks. The two indoor queues started, and free path details are staged after the previous queue. See the [fifth execution record](docs/zh-CN/l5-execution-05.md). Local work on 1fa1265, uncommitted and unpublished.

## 2026-12-28 - Verified adaptive quality on Pages

Fast-forwarded the remote main branch to [444a785](https://github.com/williamQ96/open-campus-uo/commit/444a785984f05d036573bdc68a812d285c57496e). The [Pages workflow](https://github.com/williamQ96/open-campus-uo/actions/runs/52474783208) succeeded. On the public site an isolated Chrome session matched five file hashes, loaded all 611 buildings and 110 scenery blocks, and measured 149 draws with activity off. The default was Auto. Manual Smooth persisted into Straub, and Balanced persisted back to campus after the 1F/B1 walk. No page errors or failed site responses were observed.

## 2026-12-28 - Shared rendering quality for campus and interiors

Added Auto, Smooth, Balanced and Fine to Display and indoor views. Auto changes the WebGL buffer scale after sustained pressure or recovery. A manual choice persists across room changes where storage is available. Activity, shadows, routes and movement remain independent. Rechecked 1,270 research candidates and started three bounded modeling queues with 1,196 new tasks and 140 continuations. Research data stays local.

Passed 240 unit tests, formatting, viewer hashes and production build. Chrome checks covered a plotted route, a Straub round trip, narrow layouts, blocked storage, timed render pressure and an isolated failed scenery tile while changing quality. The largest legal scenery tile also passed a queue test. Mobile coverage used emulation. See the [fourth execution record](docs/zh-CN/l5-execution-04.md). Local changes on 76cc291, uncommitted and unpublished.

## 2026-12-27 - Verified the combined release on GitHub Pages

Fast-forwarded main to [7a12ebc](https://github.com/williamQ96/open-campus-uo/commit/7a12ebcb88afc134e4491a0fa9138939528b2758). [Pages build and deployment](https://github.com/williamQ96/open-campus-uo/actions/runs/52102753510) succeeded. The [live site](https://williamq96.github.io/open-campus-uo/) returned matching SHA-256 hashes for the HTML, overview ground image, campus bundle and both interior scripts. A fresh Chrome session loaded 611 buildings without fallback, 110 scenery blocks and all 170 site tasks. With ordinary activity off, the settled overview took 149 draws. Hover kept the camera moving, and the tour resumed 15.002 seconds after releasing a right-button pan without moving the settled target.

The live Psychology result opened Straub Hall. Verified the B1 cutaway and walked 1F → B1 → 1F to the exit. The study uses an illustrative layout pending field verification. No page errors or failed site responses were observed. Full downstream browser CI is separate from this deployment smoke test. This follow-up records publication only.

## 2026-12-27 - Combined campus viewer release candidate

Combined the ground palette and overview map, static draw batching with optional local frame diagnostics, the 15-second idle tour and the illustrative Straub 1F/B1 study. Rechecked the scene inventory, ground audit, viewer hashes, formatting, 235 unit tests and production build against b6aff7b. The package excludes research floor plans, queue outputs and local-only viewers. Pages verification follows the push to main.

## 2026-12-27 - Continuous ground color through the campus haze

The underlying grid mixed aerial brightness, vegetation estimates and a reduced green weight around buildings. It showed through between authored surfaces as blurred gray and green patches, including under the haze. The main and fallback grids now use the adjacent lawn palette with restrained world-space variation. Unclassified exposed land is illustrative. Water colors and heights are preserved, the verified University District lot has a uniform paved tone, and authored roads and live shadows remain separate. Rebuilt only the overview ground map, from 320,094 to 187,760 bytes. The bake restores original draw sources before filtering layers.

Verified all 160,801 vertices on each grid, including 12,419 main and 12,453 fallback water vertices. Local Chrome comparisons at the quadrangle, south sports fields, power station riverbank and eastern blocks retained the same draw and triangle counts per view. The production preview served the rebuilt map and loaded 611 buildings. All 235 unit tests, seven targeted browser tests, formatting, override checks and production build passed. Local only, uncommitted and unpublished.

## 2026-12-27 - Static drawing, idle tours and the Straub walking study

Grouped compatible static draws over several frames on devices with WebGL multi-draw support. The settled overview dropped from 928–929 calls to 149, and the close view from 132 to 49, with equal triangle counts in each comparison. The unchanged budget of fewer than 180 calls passed. Three 60-second production pan runs had a median of 114.59 FPS against 80.56 FPS in the earlier local baseline.

Hover leaves tours running. Deliberate input pauses rotation until 15 seconds of inactivity. Added a separate Straub Hall walk from the 1F lobby to B1 and back, with a two-floor cutaway. The stairs, dimensions and doors are illustrative. No research plans or verified room routes are included. Rechecked 10,240 previous candidates and accepted 796 additional path studies locally. Staged successors for two running queues and isolated failed attempts before a free ScaleDown-only continuation.

Verified scope, override hashes, formatting, 233 unit tests, the production build and browser checks covering selection, idle rotation, activity, navigation, profiling, entry, return and floor changes. Fixed the old entrance test to use a tracked building and separate in-flight outdoor requests from indoor traffic. See the [third execution record](docs/zh-CN/l5-execution-03.md). Local changes on top of b6aff7b, uncommitted and unpublished.

## 2026-12-27 - Local follow-up after Pages verification

Rechecked 10,240 accepted research candidates and assembled an offline, local-only floor viewer for 51 buildings and 196 floors. Verified each building offline, including the Straub 1F/B1 views. Kept the research files outside the website. Started 144 new junction and 384 new boundary studies. OpenRouter resumed from the 200 unsubmitted tasks and entered endpoint backoff. See the [second execution record](docs/zh-CN/l5-execution-02.md).

Added opt-in indoor and outdoor frame profiling with bounded history and visibility handling. Formatting, override checks, 228 unit cases, six targeted Chrome cases and a production build passed. The older clean-map draw budget is still unresolved. These follow-up changes are local and unpublished.

## 2026-12-27 - First L5 batch on Pages

[Pages deployed ccc4cf7](https://github.com/williamQ96/open-campus-uo/actions/runs/52079226880). The public HTML and campus script matched the local build by SHA-256. Chrome confirmed 611 buildings without fallback, 170 settled site reviews, 110 scenery blocks and 10,370 edits across 78 facade targets. One session reached the colored overview at 903 ms and finished loading at 20.985 s.

Verified the automatic orbit, Psychology ranking Straub Hall first, 45° framing, touch interruption, cancellation of pending endpoint selection, the modeled west approach and Eugene clock diagnostics. No page errors or failed site requests were observed. The separate downstream browser suite was still running at verification time. The existing draw-call budget issue remains open.

## 2026-12-27 - Prepare the first approved L5 changes for Pages

The release includes the outdoor Straub west approach, cancellation of pending endpoint selection, Eugene time diagnostics, the corrected ledger and 3,347 additional exterior edits. It retains the 7,023 earlier edits. Private interior sources, 97 isolated candidates and two superseded cuts stay out. The room template and asset grades are unchanged.

The scope and override audits, formatting, 226 unit tests and production build passed again. Both the earlier release and this candidate made 929 draws in the clean-map check. The existing budget failure remains open. Pages confirmation follows deployment.

## 2026-12-26 - Start the approved L5 plan

- [First execution record](docs/zh-CN/l5-execution-01.md) and [84-building scope](docs/zh-CN/l5-scope-01.csv). Checked 611 runtime IDs against 84 selectable buildings and 527 retained backgrounds. Corrected the shared classroom count and added an ungraded Education Annex interior plan. Kept all grades unchanged.
- Reconciled five Straub floors locally. Public circulation, vertical connections and reuse rights still need evidence. The local viewer now routes to the estimated west approach and cancels a pending navigation selection on Escape. A continuous outdoor walking test covered the 17.95 m approach. Shared classrooms remain in place. Added an independent Eugene calendar and daylight-saving tests for the outdoor and indoor diagnostics.
- The local [exterior review](apps/web-preview/data/exterior-review-1226.json) retains the 7,023 prior edits and adds 3,347 across 67 buildings. Two superseded Johnson cuts were excluded and 97 candidates without complete batch acceptance remain isolated. Started 96 anonymous junction studies and gated 144 boundary studies on the preceding Go review. Neither queue authorizes navigation changes.
- The override check, formatting, 226 unit tests and build passed. Five cold runs of the local build loaded 611 buildings, 78 finish targets and 110 scenery blocks without fallback. The targeted browser suite passed 13 of 14 cases. The existing clean-map draw budget failed at 929 calls against a limit below 180, also reproduced on the previous release. Five final search, tour and route checks passed. Real-device measurements remain open. Local only, not committed, pushed or deployed.

## 2026-12-26 - L5 master plan and task cards for review

Opened a [planning brief in Chinese](docs/zh-CN/l5-master-plan.md) for building, interior, landscape, outdoor and NPC task cards. The chosen approach pairs a Straub Hall pilot with campus-wide refinement. The first milestone covers all verified public circulation on the ground floor and basement, including the walls, doors and room numbers facing those spaces. The plan separates the round trip from branch-by-branch coverage checks.

The first version allows a short transition at the exterior door and continuous walking between floors. Later stages target seamless entry and exit. Checked tracked IDs, floor counts, modeled entrances, scene transitions and resource disposal. This local draft has no runtime, dispatch, grading or publication changes.

The agreed long-term goal is a simulated campus day for fictional students. The [campus life cards](docs/zh-CN/l5-campus-life.md) cover persistent identities, schedules, travel, activities, social encounters and crowd tests. The clock follows Eugene local time by default and supports manual time selection and accelerated previews in the plan. Reviewed how current IDs, clocks, sky animation and density changes work. The brief also proposes separate reviews for evidence coverage, publication rights and access.

The [asset cards](docs/zh-CN/l5-assets.md) document how to record plausible inferences, replace them with new evidence and retest affected areas. Checked the asset categories, photo sample coverage and outdoor arrival rule. The draft keeps navigation and asset grades separate.

Room-level directions now target the public side of a verified door in the plan. Reviewed the building-only search callback, outdoor distance check and scene transition. The proposed tests distinguish correct arrival from a nearby wall, a different floor or a partial route. No navigation code or room data has been published.

The [performance plan](docs/zh-CN/l5-performance.md) targets 60 FPS on desktop and 30 FPS on phones with automatic quality selection and manual overrides. The [CSV index](docs/zh-CN/l5-cards.csv) contains 80 reusable cards across the plan and three supporting documents. Checked that each card appears once, delivery and acceptance text matches, all 77 local links resolve, and the named card dependencies contain no cycles. These are document checks. Device measurements and implementation remain future work. The plan is local and uncommitted.

## 2026-12-26 - Pages verification of campus tours and academic search

- [Pages deployed a0faeb5](https://github.com/williamQ96/open-campus-uo/actions/runs/51937081369) from main. The live HTML and campus JavaScript matched the local production build byte for byte. The separate downstream checks were still running at verification time.
- In a fresh Chrome session the colored overview appeared at 882 ms and loading completed at 21.68 s. The viewer reported 611 buildings, 170 settled site reviews, 110 scenery blocks, 78 finish targets and no building fallbacks or page errors.
- Verified automatic rotation, label selection, Psychology ranking Straub Hall first, 45° framing, the three Straub program links and input interruption by mouse, keyboard, wheel and touch. The mobile search for Linguistics also located Straub Hall.

## 2026-12-26 - Overview tours and UO program search

- After the campus finishes loading, an untouched Overview eases into a 1.6°/s orbit. Label and search selections frame the building at 45° and orbit at 4°/s. Pointer motion, touch, wheel, keyboard and other input interrupt the transition or orbit. Directions retains control of endpoint selection. Returning from an interior preserves the entry camera. Reduced motion skips both animation and automatic rotation.
- [Academic directory](apps/web-preview/data/academic-programs.json) connects 64 academic entries to 32 tracked buildings through 70 links. Each listing links to UO evidence, including the [Psychology listing](https://catalog.uoregon.edu/arts-sciences/natural-sciences/psychology/) and [Neuroscience contacts](https://naturalsciences.uoregon.edu/neuroscience/contact-us). Associations cover program contacts, facilities and studios. They do not establish a class schedule. Search and cards share the same IDs, with labels for matched programs. Framed cards sit at the side on desktop and below the subject on phones.
- Verified locally with 222 Node tests, formatting, production build and downstream override hashes. Across targeted headless Chrome runs, 19 distinct Playwright cases passed, including all directory associations, Enter with a stationary cursor, tour interruption, keyboard focus, mobile scrolling, pan/zoom and interior return. Updated the walking search regression to check the new Overview transition and label restoration on switching back, then reran it successfully.
- Previous path batches passed local review (1,000 midspans and 1,000 junctions). A further 1,000 distinct studies per lane passed offline preflight and began processing. Indoor work continued at two concurrent requests. Studies stay outside the public scene. Viewer changes are local on codex/scooter, uncommitted and unpublished. The upstream baseline is unchanged.

## 2026-12-24 - Pages verification of the combined exterior layer

- [Pages deployed 1e13406](https://github.com/williamQ96/open-campus-uo/actions/runs/51674596595). Two live Chrome sessions confirmed 611 buildings, all 78 finish targets and 7,023 active edits, 170 site reviews and 110 scenery blocks. The finish payload matched the release digest. No building fallback or page errors occurred. Colored overview appeared at 945 ms and 798 ms in these runs.
- Verified scooter riding, camera switching, touch toggling, gallery access and all 633 main and distance files by byte count and SHA-256. The separate downstream browser workflow was still running at verification time.

## 2026-12-24 - Integrate checked exterior geometry

- Rechecked the frozen set of 3,440 completed geometry cards against their input triangles and exported GLBs. The 72 local study assemblies cover 11,156 panels. The production layer adds 2,837 DeepSeek, 393 OpenRouter and 193 Gemini contributions to the 3,600 existing studies. Seventeen other cards targeted Johnson Hall faces already removed by the reviewed hardscape cuts. Their hashes are recorded but the deleted geometry stays out of the scene.
- The [release receipt](apps/web-preview/data/exterior-release-1224.json) identifies the previous layer, current layer and superseded work. The [face audit](apps/web-preview/data/finish-audit.csv) covers 7,023 active edits. The old payload remains available for cached clients. No new survey claims, interiors, background-only buildings or in-flight jobs were added.
- Formatting, 222 unit tests and a production build passed. Local Chrome loaded 611 buildings without fallback, 78 finish targets, 170 site reviews and 110 scenery blocks. The scooter hotkey, motion, view switching and touch controls passed. Local verification complete. Pages verification pending at this commit.

## 2026-12-23 - Live scooter and exterior verification

- [Pages deployed 2eab171](https://github.com/williamQ96/open-campus-uo/actions/runs/51310210399). Chrome verified mounting with G, moving above 10 m/s, changing camera, touchscreen toggling and returning to Overview. The live scene loaded all 611 buildings, 78 finish layers, 170 site reviews and 110 scenery blocks with no fallback. A second run checked the Gerlinger gallery and all 333 main and 300 distance files by size and SHA-256.
- The local developer-mode scooter test passed. Two older checks failed on both 2eab171 and its unmodified parent d2cc67d. The old library stair test uses a strict inequality at the collision boundary and the visual pilot test expects superseded batching and tree counts. Full downstream browser CI was still in progress at verification time.

## 2026-12-23 - Scooter and outdoor finish release

- Prepared the rideable scooter below for main. Applied 3,600 individually rechecked exterior studies across 78 tracked buildings, including 2,000 opaque relief groups, 771 glazing groups and 829 surface finishes. The optional compressed layer is pinned to the source GLBs. It runs after the Johnson Hall hardscape cuts and includes Cascade Hall's separate loader. Missing or mismatched inputs retain the original model.
- Integrated the remaining 144 verified edge studies into 83 existing near models. Preserved the December 21 receipts and all distance assets. See [release chain](apps/web-preview/data/exterior-release-1223.json) and [surface audit](apps/web-preview/data/finish-audit.csv). These are inferred details. Five photo studies, unconfirmed output, interior plans and new work in progress are excluded.
- Local release checks passed 221 unit tests, formatting, viewer hashes and the production build. Chrome loaded 611 buildings without fallback, 78/78 finish layers, 170/170 reviews and 110/110 scenery blocks. The G shortcut, riding, camera change and touch dismount passed. Pages publication and live checks pending at this commit.

## 2026-12-22 - Ride a scooter in the outdoor campus

- Added a round scooter control for Follow and First person. Click, tap or press G to mount or dismount. Keyboard and analog drag accelerate to a maximum of 16 m/s with the existing movement collision checks. Overview, reset, entry and death end the ride. Jump, running and footfalls are disabled during a ride.
- Adapted the original campus prop for the student. The hero uses a reversible two-link pose at each arm and leg. The first-person camera retains hands and bars. The early placeholder hands off to the rigged student. Each tire samples local ground and raised road markings for visual alignment.
- Passed 220 unit tests, seven Chrome browser tests including emulated mobile input, formatting checks for the changed viewer files, downstream hash checks and the production build. A separate local production preview verified mounting, first-person hands and touch dismount after full load with no page or HTTP errors. No physical phone was used.
- Local only in codex/scooter from d2cc67d. No commit, push or deployment. The shared viewer lock is unchanged.

## 2026-12-21 - Verify the published distance and facade layers

- [Pages published b693170](https://github.com/williamQ96/open-campus-uo/actions/runs/50954223245). Live Chrome verified all 333 main GLBs and 300 distance GLBs against the release catalog by byte length and SHA-256. The Gerlinger Hall card, building-specific gallery, both downloads and 390 px layout passed. The map registered 254 nearby placements, including 249 with distance assets.
- The live visit loaded 611 buildings without fallback, 170/170 site reviews and 110/110 scenery blocks without an error. Colored overview appeared at 771 ms, walking at 1.166 s and completion at 16.233 s in this single network run. Local checks passed 217 unit tests, 23 targeted browser tests, formatting, production build and downstream hashes. The 18:15:24 PST cutoff remains fixed. Subsequent candidate files are outside this release.

## 2026-12-21 - Integrate the facade completion snapshot

- At 18:15:24 PST, 4,600 completed deliveries were available across the current edge, surface, distance and earlier unmerged assembly batches. Independently verified 4,594, including an immutable snapshot of 655 completed ScaleDown cards. The original queue continues on its original inputs. Six assembly variants with intersecting solids remain excluded. Only individual validated candidate artifacts are included, without treating open or paused queues as finished.
- Updated 305 components on 72 tracked buildings. Replaced 7,984 measured rectangular members in place, retained glass geometry and fitted 227 stone or metal material layers. Combined 300 cutouts and 300 contact shadows into 300 downloadable distance models. [Release inputs and digests](apps/web-preview/data/facade-release-1221.json) identify individual contributions.
- The map now has 254 representative placements on 66 buildings, including 249 distance variants. The remaining components are accessible through the gallery. Mounts are inferred, remain outside collision and routing, and do not promote whole buildings to a higher verification level. Added file and embedded texture checks. Local Chrome verified 633 GLB hashes, 18 near, transition and distant views across six locations, both download modes and a phone layout. Publication is recorded separately.

## 2026-12-19 - Verify the published facade integration

- [Pages deployed ce6c766](https://github.com/williamQ96/open-campus-uo/actions/runs/50475346416). Chrome checked the deployed catalog and every one of the 333 GLB lengths and SHA-256 hashes. All 184 updated components are available through building-specific links. The on-map layer registered 173 placements. The Gerlinger Hall card, its filtered gallery, narrow layout and file download were checked.
- The live visit loaded all 611 buildings without fallback, completed 170 review jobs and 110 scenery blocks with no failed block or page error. The colored overview appeared at 651 ms and walking became available at 897 ms on this run. No inference of surveyed openings or changes to the navigation graph.

## 2026-12-19 - Integrate 200 accepted facade updates

- Published asset preparation covers 157 frame assemblies and 43 handle installations on 60 tracked buildings. Sixteen shared components combine both edits by subtracting only the old handle triangles, preserving frame materials and adding the approved handle zones. The 184 resulting GLBs retain catalog IDs. The five quarantined frame edits remain excluded, including on two entries that received only approved handles. [Provenance and site anchors](apps/web-preview/data/approved-facades.json) record the prior and accepted digests.
- After loading, the outdoor viewer streams nearby components for 173 inferred placements on matching site revisions. Entry gates use existing threshold data. Windows use representative facade panes and spacing. Eight entrance conflicts, two incomplete face pairs and one open gate remain catalog-only. Building cards link to the filtered models. The new layer does not change routes, collision, picking or the tracking list.
- Local verification passed 216 unit tests, 23 targeted Chrome tests, formatting, production build and all 333 catalog checksums. The campus retained 611 buildings, 170 review jobs and 110 scenery blocks. Browser comparisons sampled doors, windows and paired bays. Deployment verification follows separately.

## 2026-12-18 - Verify the fast overview on GitHub Pages

- [Pages published d6fba77](https://github.com/williamQ96/open-campus-uo/actions/runs/50287962267). The new bundle was verified in three independent cold Chrome runs at 1920 × 990 on an RTX 5090 with the cache disabled. The complete colored proxy map appeared at 662, 691 and 704 ms. Walking enabled at 1,246, 647 and 658 ms. An independent gesture run confirmed camera rotation by 635 ms and movement by 911 ms.
- Compared with three bdeab92 runs, median first overview changed from 515 to 595 ms and first detailed building from 711 to 816 ms. Median handoff fell from 9.670 to 7.206 s and full completion from 13.121 to 8.741 s. Completion ranged from 8.459 to 15.018 s on the new release. Transfer rose from 108.01 to 108.94 MB. These network samples are specific to this setup.
- All three runs loaded 611 buildings without fallback, settled 170/170 reviews, displayed 110/110 scenery blocks and enabled navigation without page errors. The largest frame interval after second three was 58.1 ms. Local checks passed for formatting, build, recorded hashes, 215 unit tests and 14 focused browser regressions including simulated HTTP 503 recovery. No high-detail GLB or modeling queue changed.

## 2026-12-18 - Protect scenery streaming against a temporary site failure

- [Pages deployed ddb0a63](https://github.com/williamQ96/open-campus-uo/actions/runs/50287383353). Three cold runs reached the colored overview at 786, 678 and 718 ms. The first received HTTP 503 for the ZIRC review and used the older scenery path. The next two completed all 110 streamed blocks. Fourteen focused local browser tests passed.
- Retry a site GLB or descriptor once on HTTP 502, 503 or 504 within its original worker. Respect Retry-After up to three seconds and skip the retry for a longer delay. Keep integrity checks and normal fallback on permanent loss. Added a browser regression injecting the observed ZIRC 503 during early walking. Live results for this change are recorded separately.

## 2026-12-18 - Keep rig shader compilation out of the first map

- [Pages deployed 57e2ffe](https://github.com/williamQ96/open-campus-uo/actions/runs/50286537321). Three cold runs showed the colored map at 699, 707 and 712 ms, but also a 142–158 ms frame during assembly. The full-load median was 18.47 s. All 611 buildings and 110 scenery blocks loaded each time. Fourteen targeted local browser tests passed on this build.
- A CPU trace showed first-use rendering after loading the detailed avatar. Keep the simple avatar active, prepare the rig in the final scene and carry the pose across at handoff. Overlap up to eight site requests when the manifest time to first byte exceeds 45 ms, retaining four on fast links. Two local Overview runs no longer had a frame over 70 ms after second three. A first-person run still had one 125 ms interval during scenery streaming. This correction awaits its own Pages verification.

## 2026-12-18 - Colored campus on the first interactive map

- The outdoor page preloads 234,130 bytes of packed geometry, facade tiles and foliage plus a 320,094-byte orthographic ground image. It draws all 611 buildings with area-weighted colors, shared KTX2 RGBA8 window and normal tiles, Meshopt-compressed geometry and 5,987 instanced crown sections. Counts refer to foliage shells, which may share a tree. The loading haze is lighter. Each streaming block retires only its own proxy foliage. Existing high-detail assets, queue order rules and the modeling queues remain intact.
- An independently pinned 436,174-byte collision snapshot enables walking before detail assembly. Routes still wait for the live graph. A stale or damaged packet keeps the existing fallback path. Progress follows available work without the ten-second floor. Rebuild with `node scripts/bake-fast-campus.mjs http://127.0.0.1:5173/` in `apps/web-preview` against its local Vite dev server. Review the generated data and refresh downstream hashes before release.
- Before release, three cold Pages runs had median footprint overview 515 ms, detail handoff 9.67 s and complete 13.12 s. Local production Chrome showed color and trees in under one second and finished 170 jobs and 110 blocks with all buildings retained. Formatting, production build, downstream checksums and 215 Node tests passed. Publication and live measurements are recorded separately.

## 2026-12-16 - Verify the score and paced reveal on Pages

- [Pages deployed 389c9a1](https://github.com/williamQ96/open-campus-uo/actions/runs/49867954377). Cold-cache desktop Chrome on the same RTX 5090 reached overview at 565 ms, first detail at 1.17 s and full reveal at 20.30 s. The longest unchanged intermediate progress reading fell from 6.74 s to 433 ms. After second three, the longest frame interval was 39.4 ms and none exceeded 100 ms. These are observed network runs, not a fixed duration.
- The live viewer loaded all 611 buildings without fallback, settled 170/170 jobs and displayed 110/110 blocks. One FLAC request, a 96-second stereo loop, mute and resume passed. Re-rendering the score reproduced the published SHA-256. The independent full browser suite was still running at verification.

## 2026-12-16 - Overlap facade and scenery downloads on Pages

- [Pages deployed 8d7a4a0](https://github.com/williamQ96/open-campus-uo/actions/runs/49866263776). Live Chrome confirmed the 96-second loop, one music request, mute and resume, the expected FLAC checksum, 611 buildings, 170 detail jobs and 110 blocks. Two cold starts took 33.95 and 33.97 seconds. Frames remained responsive, but the second trace held 47.8% for 6.74 seconds during serial facade downloads.
- Fetch up to four small facade layers alongside site work, then apply their original bytes in order with frame yields. Give the first scenery block exclusive priority and overlap the rest within the existing three-slot buffer. Keep the per-frame upload limit, retry and hash checks.
- Local cold Chrome finished in 10.60 seconds, or 17.93 seconds with 85 ms added to each fetch. With that delay the longest intermediate progress hold was 465 ms. Build, format, 213 unit tests, override hashes and 11 targeted Chrome scenarios passed, including held files, camera movement and one failed block. Pending Pages verification.

## 2026-12-16 - A Walk Down 13th and paced map startup

- Replace the default Overworld music with [an original 40-bar score](scripts/generate-campus-score.py). Bells, reeds and a small brass section trade the theme over a light marching rhythm. The 96-second 16-bit stereo FLAC includes the tail from the preceding cycle. Web Audio loops the decoded track on its own clock. A low-priority download does not block the scene. Muting and leaving the tab suspend both music and footsteps.
- Included the startup work recorded below. With the final score, a cold local production run on desktop Chrome (RTX 5090, 1920 × 990) reached overview at 397 ms, first detail at 572 ms and full reveal at 10.63 s. The longest frame interval after 3 s was 48.4 ms. All 611 buildings, 170 detail jobs and 110 scenery blocks completed with no model fallback.
- Build, formatting, 213 unit tests, 686 asset checksums, viewer hashes and five targeted Chrome scenarios passed. Rechecked mute during a delayed audio response and walking after resume. Listened across the loop boundary. Local release candidate for Pages. The prior draw-call test limitation below remains.

## 2026-12-16 - Pace campus startup and scene handoff (local)

- Profiled the stalls after the third second of the supplied recording. Reduced repeated graph and terrain index copies, split terrain grading, routing, activity setup and entrance raycasts across frames, and warmed shader variants and vertex buffers while the overview remains interactive. A short handoff fade clears immediately on input or camera motion.
- The loader and haze advance together against completed work, targeting about ten seconds under normal conditions. Slow frames and reduced motion have separate handling. No scene assets, camera or navigation scope changes. Upstream pins remain unchanged.
- Production build, desktop Chrome on an RTX 5090 at 1920 × 990, cache disabled, three runs per version. From second three to scenery and haze completion, the median of each run's longest animation-frame interval fell from 955 ms to 36 ms. Intervals over 100 ms fell from 14 combined to zero. Median first overview was 395 → 401 ms and full load was 8.42 → 10.63 seconds. All 611 buildings, 170 detail jobs and 110 scenery blocks loaded. The 390 × 800 viewport passed. Forced software rendering remained slow at about 37.5 seconds.
- Build, formatting and 213 unit tests passed. Eleven of twelve browser scenarios passed. The activity-off draw-call check measured 863 on both the prior and modified builds against an unchanged limit of less than 180. Local only, no commit, push or deployment.

## 2026-12-16 - Verify the seven background-only buildings on Pages

- [Pages deployed c13fcbc](https://github.com/williamQ96/open-campus-uo/actions/runs/49756208615). Live Chrome matched all 611 exterior IDs and names against the previous release. The 84 labels matched the selectable set exactly, with 527 background buildings. All 170 detail tasks and 110 scenery blocks completed without model fallback.
- Searching each of the seven names and pressing Enter opened no building card. Straub Hall remained selectable. A sampled interior URL returned to campus, and an old study fragment requested no excluded GLB. The studies page showed 314 entries. Public asset files were unchanged.

## 2026-12-16 - Retain seven exteriors as background only

- Add the seven IDs below to the [scope registry](apps/web-preview/data/building-scope.json). Keep their geometry and collision while excluding them from refinement, interiors, labels, search, selection and cards. The campus retains 611 buildings, with 84 selectable and 527 in the background.
- The model studies page uses the same registry for browsing, search and fragment selection. All 333 GLBs are preserved. Hiding 19 matching entries leaves 314 visible.
- Prepublication verification covered formatting, 208 unit tests, a production build and Chrome. All exterior IDs and names matched the previous release. The directory and labels lost exactly seven IDs. Enter selected none of the seven searches. Separate hit tests covered individual and batched geometry using the recorded directory. Straub Hall remained selectable.

| Building ID | Name |
| --- | --- |
| `alder-gopuran` | Gopuran Building · Webfoot Bar & Grill |
| `roof-2cbfcd06` | Pi Kappa Alpha House |
| `roof-5f1a5ce2` | The Lewis |
| `roof-e3c224a3` | Millrace Gardens North Building |
| `garden-detached-170532` | Unnumbered building west of 1805 Garden |
| `roof-f0cd697a` | Zebrafish International Resource Center |
| `roof-8826f960` | Millrace 3 |

## 2026-12-15 - Verify the model studies release

- [Pages deployed bff17e0](https://github.com/williamQ96/open-campus-uo/actions/runs/49747896385). Live Chrome verified the [study catalog](https://williamq96.github.io/open-campus-uo/studies/) hash and all 333 GLB byte lengths and SHA-256 digests. Desktop and 390 px phone layouts, filtering, view controls and download passed.
- The campus About tab links to the gallery. The campus requested no study GLBs. All 611 buildings loaded (91 tracked and 520 background), all 170 detail tasks settled and all 110 scenery blocks appeared. No fallback buildings, failed blocks or page errors were observed.

## 2026-12-15 - Add the UO model studies gallery

- Open the [model studies](https://williamq96.github.io/open-campus-uo/studies/) from Settings / About → About. Search by building or type, orbit the models, switch views and download individual GLBs. The campus route loads no gallery models.
- The catalog covers 76 tracked buildings and site furnishings. Its 333 entries comprise 95 entrance assemblies, 75 paired windows, 103 single windows, 32 details and furnishings, and 28 standalone door inserts and frames. Reviewed assemblies take precedence over their individual parts. Unresolved assemblies, unfinished batches and rejected output are excluded.
- These AI-assisted geometry studies passed local geometry checks and visual review. Dimensions, profiles and finishes include inference. Site placement remains unverified. The campus scene, collision, navigation and building scope are unchanged. Record the downstream build entry and profile overrides against the existing upstream baseline.
- Prepublication checks passed for formatting, 208 unit tests, production build, desktop and phone layouts, filtering, download and the byte lengths and SHA-256 hashes of all 333 GLBs. Live verification will be recorded separately.

## 2026-12-14 - Verify the pedestrian coverage release

- [Pages deployed 8ef33b2](https://github.com/williamQ96/open-campus-uo/actions/runs/49359489101). All 11 sampled files, including the active campus JavaScript bundle, matched the local production build by SHA-256.
- Live Chrome loaded 611 buildings (91 tracked and 520 background), settled all 170 detail tasks and displayed all 110 scenery blocks. No fallback buildings, failed requests or page errors. Local desktop and phone checks also confirmed that the deferred north yard link stayed out of the scene.
- The release preserves the existing 38-package coverage scope. The 107-package research table and local dispatch tools are outside the public build.

## 2026-12-14 - Repair rounded pedestrian coverage

- Correct invalid rings in Friendly–Collier–McKenzie and Bean–Moss, including strict attachment on Bean–Moss. Preserve all 38 release rows and their order. Reject coverage that cannot be represented safely after rounding.
- Before and after browser builds loaded 611 models. All 20 route results and 196 directed attachment checks matched. The [north yard connection remains deferred](docs/yard-link-decision-2026-12-14.md). The 216 frontage candidates await review.
- Local verification before publication. Viewer and pipeline revisions unchanged.

## 2026-12-13 - Verify the landscape release on GitHub Pages

- [Pages deployed c67bf7c](https://github.com/williamQ96/open-campus-uo/actions/runs/49237432832). The public index, presentation, overview, scenery catalog and nine site descriptors matched the local production build by SHA-256. The 22 distinct targeted browser cases passed after updating the mesh probes and checking the eight protected Knight beds and five open Johnson beds before and after shrub replacement.
- A fresh Chrome context loaded 611 exteriors (91 tracked and 520 background), settled all 170 detail jobs and displayed all 110 scenery blocks with no failed requests, page errors or fallback models. At Dorris and Kelley, the visible gravel and the walking support agreed within 1 mm. The Science Walk paving probe also matched the standing height. These checks concern this release only. The separate repository-wide browser workflow was still in progress at verification time.

## 2026-12-13 - Register Memorial Square, Science Walk and the campus tree memorials

- Refit Pioneer Cemetery's Memorial Square, GAR plot, markers, Kelley Drive and Risdon Lane. Cut only the matching expansion lawn faces and keep the visible paving and hidden walking support separate. Update the inner grid and Rankin predecessor pins. Add Science Walk at Agate Green, Deschutes Bridge, five tree plaques and the memorial planting. Preserve the progressive loading and startup haze in the Pages checkout.
- [Release notes and frontage screen](docs/campus-landscape-2026-12-13.md) cover the 495-segment research snapshot. Its 611 identities and every 25 m neighbor set were cross-checked. No change to the 91 tracked and 520 background buildings. Defer the unverified yard link, East 17th infill, Glenwood extension and proposed Millrace work. No research candidate list controls the live routes.
- Rebuilt seven models and descriptors byte for byte. The 38 coverage records matched the independent rebuild, and all 110 scenery block files were unchanged. Verified 685 archived assets, viewer pins, campus scope, semantic activity and land cover. The viewer passed formatting, 207 unit tests and a production build. Browser checks cover scene loading, movement during upgrades, isolated asset failures, and the visible and supported paths. The previous shrub expectation was two too high for the archived scenery. Dorris now checks the new visible mesh and its independent support at the original location.
- Prepared locally for Pages from the downstream release checkout. The upstream template pin stays unchanged. Deployment and public verification are recorded separately.

## 2026-12-03 - Release the startup fog reveal

- Start the Overview with a clear 110 m radius around its initial target. Expand the clear area as building detail, ground and scenery arrive, then settle into the geographic haze. The focus stays in campus coordinates through camera movement and the scene handoff.
- The Pages release checkout passed 207 unit tests, four focused Playwright tests, formatting, viewer override hashes, all 677 archive checks and the production build. The browser regressions covered the phone first frame, building and ground streaming, rotation during scenery streaming, a scenery block failure and the startup retry panel. Pushing the viewer changes to main triggers the Pages deployment. [Matched desktop frames](D:/github/opencampus-interior-research-20261116/exterior-l2/startup-fog-20261201/tuned/desktop-loading-haze.jpg).
- GitHub Pages deployed `b8d6529` successfully. The public overview data and viewer bundle match the release build by SHA-256. A cold-cache desktop Chrome session captured the clear radius growing from 110 m to about 364 m during building upgrades and 734 m before scenery, then reaching the final geographic haze. All 611 exterior models, 166 detail jobs and 110 scenery blocks loaded. The camera and focus held through the scene handoff, the final fog toggle worked, and the run reported zero failed HTTP responses or browser errors. [Pages workflow](https://github.com/williamQ96/open-campus-uo/actions/runs/47063211567) · [Public browser receipt](D:/github/opencampus-interior-research-20261116/exterior-l2/startup-fog-20261201/pages-b8d6529/desktop.json).

## 2026-12-01 - Reveal the campus outward through the loading haze

- Apply the existing campus haze colors to the first overview. Open a clear area around the initial Overview target and smoothly expand it as building detail, ground tiles, and scenery blocks finish. The fog focus stays fixed in campus coordinates. The detailed scene shares the same reveal and returns to the original geographic haze field. Reduced motion starts with the final haze.

- Verified with cold desktop and phone-width Chrome. The clear radius advanced from 110 m through the initial detail and scenery phases. The camera and focus held across the swap, and both profiles finished with 611 exterior models, 166 detail jobs and 110 scenery blocks. Verified the final haze toggle, reduced motion, 207 unit tests, formatting, archived assets, viewer hashes and production build. The overview manifest shares the presentation haze settings and retains all 611 building outlines. The startup haze is local and uncommitted in the Pages release worktree. [Browser receipts](D:/github/opencampus-interior-research-20261116/exterior-l2/startup-fog-20261201/tuned/verification.json).
- Three Playwright regressions pass locally. They cover the initial clear focus on a phone, outward reveal during building upgrades, and completion after an Overview rotation and a scenery block that returns 404 on both attempts. [Matched desktop frames](D:/github/opencampus-interior-research-20261116/exterior-l2/startup-fog-20261201/tuned/desktop-loading-haze.jpg).
- On December 2, all three regressions passed again, along with the startup retry case. When the detail manifest returned 503, the overview stayed interactive and displayed the retry panel. A cold-cache desktop run of the production build reached the final haze with 611 exteriors and 110 scenery blocks, with no request or browser errors. Reduced motion started with the final haze. [Desktop receipt](D:/github/opencampus-interior-research-20261116/exterior-l2/startup-fog-20261201/recheck-20261202/desktop.json) · [Reduced-motion receipt](D:/github/opencampus-interior-research-20261116/exterior-l2/startup-fog-20261201/recheck-20261202/reduced.json).

## 2026-12-01 - Complete the Moss Street corridor through East 17th Avenue

- Register both street junctions, the paired Moss sidewalks, the campus cross-path, the south parking crossing and the Kalapuya Ilihi east walk. The four packages add 263 outdoor route edges. At East 17th, model inventory crossings 435 and 3144, eight curb ramp pieces, two unmarked links, curbside parking and low planting. The 2025 TIGER centerline places the named vehicular junction about 118 m south of the campus cross-path. Corrected the two earlier site headings and inventory labels while retaining their evidence anchors. The geometry represents dated aerial and street imagery. [Site review](docs/glenn-starlin-courtyard-2026-11-28.md#moss-street-and-the-verified-east-17th-avenue-junction).

- Cold desktop and phone Chrome in the research preview each loaded 611 exteriors and passed 2,192 new route probes, 854 preceding probes, 36 stripe checks, 18 colored disk checks and 40 ramp checks at East 17th. Ten keyboard walks and two injected 404 fallback cases passed. [Research verification](D:/github/opencampus-interior-research-20261116/exterior-l2/moss-east17-junction-20261201/verification.json).

- In the release checkout, all four packages rebuilt twice with byte-identical outputs and retained all 33 preceding route coverage records. Re-exported the scenery catalog, matching all 110 block GLBs byte for byte. Verified 677 archived assets, viewer pins, 206 unit tests, the production build, formatting and Ruff. Publish this batch through the downstream GitHub Pages workflow.

## 2026-12-01 - Release the Bean Hall south walks, stairs and bicycle shelters

- This Pages release connects the two Bean Hall south approaches and extends the East 15th sidewalk to the Bean East bicycle shelters and the Moss Street northwest curb ramps. Four packages each rebuilt twice with byte-identical geometry and descriptors. All 30 earlier route coverage records were retained and three site records added. All 110 scenery block meshes match the preceding release byte for byte. The regenerated catalog pins the current presentation and installed site descriptors. The release also applies Glenn Starlin's configured ten-path limit when validating it as a predecessor.
- Release checks passed for 206 unit tests, 669 archived assets, viewer pins, formatting, Ruff, the production build and ground, activity and campus expansion audits. Verified in the Pages release worktree. Pushing this commit to main triggers the Pages deployment.

## 2026-12-01 - Extend the East 15th walk to the Bean East shelters and Moss

- Register 545.128 m² of pavement, 48.618 m² of planted ground, two bike shelters and 14 representative hoops. Connect the north sidewalk and angled walk to Moss Street's west side, both shelter aisles and two curb ramps on 74 path edges. Add tactile panels, the corner curb, lamps, hydrant, posts and sign from dated references. Exact fixture and roof sections use imagery-based estimates. [Site review](docs/glenn-starlin-courtyard-2026-11-28.md#bean-east-shelters-and-moss-street-west-approach).
- Desktop and phone with caches disabled each loaded 611 exteriors and passed 2,342 new path samples, 530 surrounding samples, 18 roof probes, 26 rack and post probes, six fixtures and both tactile panels. All 12 keyboard walks and two GLB 404 fallbacks passed. Verified 83 retained route coverage shapes, six unchanged Commons meshes, two repeat exports for each site, five served hashes, 685 archived assets, 203 tests, production build, formatting, Ruff and viewer pins. Verified in the research worktree. Included in this release. [Matched views](D:/github/opencampus-interior-research-20261116/exterior-l2/bean-moss-walk-20261201/bean-moss-comparison.jpg) · [Verification](D:/github/opencampus-interior-research-20261116/exterior-l2/bean-moss-walk-20261201/verification.json).

## 2026-12-01 - Connect the Bean Hall south commons steps and diagonal walk

- Add the western diagonal walk, two stair flights, an intermediate path, the East 15th sidewalk extension, four planted beds and a green acorn lamp. The site adds 323.286 m² of paving and 64 outdoor route edges. Fit the south door and landing to the 2023 ground profile. The typical step dimensions and planted forms use imagery-based estimates. [Site review](docs/glenn-starlin-courtyard-2026-11-28.md#bean-hall-south-commons-approach).
- Cold desktop and phone each loaded 611 exterior models and passed 2,172 new-route samples, 616 adjacent samples, 24 tread checks, rail and wall collisions, and the four bed checks. The largest route footing discrepancy was 4.00 mm. Six keyboard traversals and both GLB 404 fallback cases passed. Verified 82 retained coverage records, four byte-identical control packages, 219 terrain seams, seven served hashes, 683 archived assets, 203 tests, the build, Ruff, formatting and viewer pins. Verified in the research worktree. Included in this release. [Matched views](D:/github/opencampus-interior-research-20261116/exterior-l2/bean-south-walk-20261201/bean-south-commons-comparison.jpg) · [Verification](D:/github/opencampus-interior-research-20261116/exterior-l2/bean-south-walk-20261201/verification.json).

## 2026-12-01 - Reconstruct the Bean Hall south exterior stair

- Register a descending flight, both cheek walls, two handrails, a closed gate, six terrain cells and 24.989 m² of apron, tread and landing paving. Nine walk edges join the earlier East 15th sidewalk with the exterior landing. The estimated nine risers drop 1.36 m. Rails, walls and gate profiles use image-based dimensions. [Site review](docs/glenn-starlin-courtyard-2026-11-28.md#bean-hall-south-exterior-stair-and-gated-landing).
- Cold desktop and phone each loaded 611 exteriors and passed 27 footing checks, six rail rays, ten wall checks and 228 stair route samples with 3,962 adjacent probes. Keyboard walks passed both ways and stopped at the closed gate. The two forced GLB 404 cases retained all exteriors and restored the prior terrain. Repeat exports, 343 seam controls, 81 retained route coverage rows, 681 archived files, 203 unit tests, production build, Ruff, formatting and viewer pins passed. Verified in the research worktree. Included in this release. [Matched views](D:/github/opencampus-interior-research-20261116/exterior-l2/bean-south-stair-20261201/bean-south-stair-comparison.jpg) · [Verification](D:/github/opencampus-interior-research-20261116/exterior-l2/bean-south-stair-20261201/verification.json).

## 2026-12-01 - Release the museum crossing and East 15th north sidewalk

- This Pages release adds the Glenn Starlin north entry fixtures, the museum crossing and sign, and the north sidewalk and Unthank approaches. Two release exports match the verified research geometry and descriptor byte for byte. The other 29 route surface records and all 110 scenery block GLBs match the preceding release. The 206 unit tests, 663 archived asset checks, viewer pins, formatting, Ruff and production build passed. The cold release preview matched 611 exterior geometry IDs and passed 3,398 samples on ten new route directions. Keyboard walks covered the sidewalk and east approach in both directions. A forced site GLB 404 kept all 611 models and restored the earlier ground. Bean Hall’s south staircase remains under field-reference review.

## 2026-12-01 - Connect the East 15th north sidewalk and Unthank approaches

- Add 1,066.564 m² of sidewalk and exterior plaza paving. Tie five path branches and 74 edges to the museum crossing. Restore the Unthank south approaches and Bean passage, 286.607 m² of beds, 20 representative shrub groups and four lamps. Fit 60 local terrain cells from DOGAMI's 2023 data. Lamp dimensions, the estimated pavement sections and the planted profiles need field confirmation. [Site review](docs/glenn-starlin-courtyard-2026-11-28.md#east-15th-north-sidewalk-and-the-unthank-approaches).
- Cold desktop and phone each loaded 611 exteriors and passed 3,398 new-route samples, 1,046 adjacent route probes, four lamp checks and five grade probes. First-person keyboard traversals passed on the sidewalk and east ramp in both directions. The forced GLB 404 restored the old ground and all 611 exterior models. Repeat exports, 12 unchanged meshes, 6,740 retained pavement triangles, 340 terrain edge controls, a byte-identical Knight Museum stair rebuild, six served hashes, 203 tests, 679 archives, viewer pins, Ruff, formatting and the production build passed. Verified in the research worktree. Included in this release. [Matched views](D:/github/opencampus-interior-research-20261116/exterior-l2/museum-fifteenth-north-walk-20261201/north-sidewalk-comparison.jpg) · [Verification](D:/github/opencampus-interior-research-20261116/exterior-l2/museum-fifteenth-north-walk-20261201/verification.json).

## 2026-12-01 - Reconstruct the museum crossing and street wayfinding

- Register twelve painted bars, both approach landings and a two-sided museum name board using three aerial dates and July 2024 street views. Add a 15.530 m outdoor crossing alignment and ten graph edges, replacing one offset path edge. Fixture heights and road sections use image-based estimates. [Site review](docs/glenn-starlin-courtyard-2026-11-28.md#east-15th-crossing-and-museum-wayfinding).
- Cold desktop and phone each loaded 611 exterior models and passed 336 crossing samples, 1,044 surrounding route checks, marking and sign probes. Desktop key input walked 14.95 m each way. Forced site GLB 404 retained 611 exteriors and 1,020 available route probes. Repeat exports, ten retained meshes, 3,676 walkway triangles, 80 other route coverage rows, five served hashes, 203 tests, 679 archive checks, viewer pins, formatting, Ruff and build passed. Verified in the research worktree. Included in this release. [Matched views](D:/github/opencampus-interior-research-20261116/exterior-l2/museum-north-sign-20261201/museum-frontage-comparison.jpg) · [Verification](D:/github/opencampus-interior-research-20261116/exterior-l2/museum-north-sign-20261201/verification.json).

## 2026-12-01 - Refine the Glenn Starlin north gateway and seating

- Use three aerial dates, the museum's site photograph and a licensed courtyard view to place three globe lamps and a wooden bench and model four sleeved round timber posts. Remove two schematic stones at the bench footprint. Placement and fixture sections use image-based estimates. [Site review](docs/glenn-starlin-courtyard-2026-11-28.md#north-gateway-lamps-bench-and-post-sleeves).
- Cold desktop and phone each loaded 611 exteriors and tested all three lamps, four sleeves, six seat slats, eight approach points and 1,040 matching route probes. A forced GLB 404 retained 611 exterior models and 1,020 samples on available routes. Both exports, eight retained mesh attributes, route coverage, five served resources, 203 unit tests, 679 archive checks, viewer pins, formatting, Ruff and the build passed. Verified in the research worktree. Included in this release. [Matched views](D:/github/opencampus-interior-research-20261116/exterior-l2/museum-basalt-courtyard-20261201/north-entry-comparison.jpg) · [Verification](D:/github/opencampus-interior-research-20261116/exterior-l2/museum-basalt-courtyard-20261201/verification.json).

## 2026-12-01 - Release the SRC north porch and Mays sundial details

- The release integrates the SRC north entrance porch, the Mays dial, equation table and mosaic, and the east Science Walk bench row and forecourt. Both site assets and descriptors reproduce the verified research exports byte for byte. The dependent west Science Green descriptor follows the new east pin. The route generator retains 28 other coverage records. The scenery index is rebuilt with all 110 block GLBs byte-identical. All 206 unit tests, 663 archived asset checks, viewer pins, formatting, Ruff and the production build passed.

## 2026-12-01 - Refine the Mays sundial engraving and west equation table

- Fit the oxidized plate, Latin mottos, dedication, compass rose, openwork gnomon and twelve-month table from the university's November 2025 field views. Model 1.382 m² of nearby colored inlay. Letterforms, joint layout and small profiles use estimates. [Site review](docs/science-green-sundial-2026-11-27.md#mays-sundial-face-and-equation-table).
- Cold desktop and phone each matched 611 exteriors, 34 engraving rays, 12 inboard plaque checks, 49 mosaic checks and 2,170 unchanged walk samples. A forced GLB 404 retained the exterior scene and East 13th paving. Repeat exports, nine retained meshes, six dependent rebuilds, seven served hashes, route coverage, 203 tests, 679 archive checks, viewer pins, formatting, Ruff and the production build passed. Refresh the previously stale Onyx source hashes in both Franklin builders after byte-for-byte comparison. Verified in the research worktree. Included in this release. [Matched views](D:/github/opencampus-interior-research-20261116/exterior-l2/mays-sundial-engraving-20261201/mays-sundial-comparison.jpg) · [Verification](D:/github/opencampus-interior-research-20261116/exterior-l2/mays-sundial-engraving-20261201/verification.json).

## 2026-12-01 - Connect the SRC north terrace to the entrance porch

- Fit three pairs of exterior doors, a glazed tower, curved metal canopy and 18.833 m² apron to the university plan and dated imagery. Relieve two terrain cells and add three paved route edges to the closed doors. The modeled riser-free grade, threshold and canopy dimensions use estimates. [Site review](docs/east-fifteenth-hayward-review-2026-11-27.md#student-recreation-center-north-entrance-porch).
- Desktop and phone Chrome each matched 611 exteriors and tested 972 samples on six route directions. First-person keyboard walking reached the doors and returned. A forced GLB 404 retained all exteriors. Repeat export, 14 retained meshes, 3,528 retained terrain triangles, 103 retained route edges, 416 apron rays, five served hashes, 679 archive checks, 203 tests, viewer pins, formatting, Ruff and the production build passed. Verified in the research worktree. Included in this release. [Matched views](D:/github/opencampus-interior-research-20261116/exterior-l2/src-north-porch-20261201/src-north-porch-comparison.jpg) · [Verification](D:/github/opencampus-interior-research-20261116/exterior-l2/src-north-porch-20261201/verification.json).

## 2026-11-28 - Fit the east Science Walk bench row and forecourt

- Use the 2018 pedestrian panorama and 2023 and 2025 county aerials to add four slatted benches, a 33.700 m planter wall, 49.716 m² of planting and 55.957 m² of concrete. Seven registered edges extend the modeled pavement 21.449 m east. Placement uses aerial controls. Finish, section sizes and nine shrub placements are estimates. The branch reaches the open approach to the covered passage. Verified in the research worktree. Included in this release. [Site review](docs/science-green-sundial-2026-11-27.md#science-walk-east-forecourt-bench-row).
- Cold desktop and phone each loaded 611 exterior IDs and 541 resources. Both passed 1,590 foot probes across six east approach directions, 42 paving and seam probes, 100 seat-slat hits, four seat backs and collisions, and 20 wall probes. All 497 sampled east route points hit the added pavement and the largest join spread is 5.88 mm. Desktop keyboard input covered 12.84 m. Eight existing route directions and 2,920 control probes match. Missing detail retains East 13th pavement and 611 exterior IDs. Five existing meshes, 1,611 existing pavement triangles, the unchanged west GLB, 3,938 static rays, repeat exports, seven served hashes, 655 archives, viewer pins, 202 tests and build passed. [Matched views](D:/github/opencampus-interior-research-20261116/exterior-l2/science-green-fixtures-20261128/science-walk-east-forecourt-comparison.jpg) · [Verification](D:/github/opencampus-interior-research-20261116/exterior-l2/science-green-fixtures-20261128/comparison.json).

## 2026-12-01 - Release the SRC north approaches and bicycle court

- This release includes the north entrance stairs and terrace, west sloped approach and garden, two bicycle shelters and the east stair garden. The SRC descriptor can register 16 authored paths. The release worktree reproduced the GLB, descriptor and route coverage byte for byte and passed 206 unit tests, 663 archive checks, viewer hashes, formatting, Ruff and the production build.
- Cold-cache desktop Chrome verified 611 exterior geometry IDs, 110 scenery blocks, 159 detail jobs, 16 treads, 18 roof probes and 1,216 samples across 10 route directions. First-person keyboard walks passed all three flights both ways. A forced corridor GLB 404 retained 611 exteriors.

## 2026-12-01 - Register the SRC east stair garden and tiered retaining walls

- Fit the east retaining walls and three planter beds, second campus name panel, ornamental tree and stair-side apron from dated photographs and aerials. Clip overlapping promenade paving inside the apron. Walls, canopy and planting dimensions use estimates. [Site review](docs/east-fifteenth-hayward-review-2026-11-27.md#student-recreation-center-east-stair-garden).
- Cold desktop and phone each loaded 611 exteriors and passed seven wall checks, three sign-face checks and 426 existing route samples. Keyboard walks passed all flights both ways and forced GLB 404 retained all exteriors. Matched exports, 11 retained meshes, the remaining legacy planting triangles, 16 tread controls, 103 route edges, 516 single-surface apron checks, five served hashes, 679 archive files, 203 unit tests, formatting, Ruff and the production build passed. Verified in the research worktree and included in this release. [Matched views](D:/github/opencampus-interior-research-20261116/exterior-l2/src-east-stair-garden-20261201/src-east-garden-comparison.jpg) · [Verification](D:/github/opencampus-interior-research-20261116/exterior-l2/src-east-stair-garden-20261201/verification.json).

## 2026-12-01 - Reconstruct the SRC north bicycle court

- Fit both barrel-vault shelters, four columns, 15 representative hoops and the sidewalk apron from dated aerials and ground views. Add 12 route edges to the two shelter aisles. Join two contiguous existing path sections within the descriptor's path-count limit and retain all 91 previously authored edges. [Site review](docs/east-fifteenth-hayward-review-2026-11-27.md#student-recreation-center-north-bicycle-parking).
- Cold desktop and phone each loaded 611 exteriors and checked 18 roof positions, four columns, 15 rack collisions, 15 gap positions and 432 calculated route samples. First-person keyboard walks passed into and out of both shelters. The forced GLB 404 retained all exteriors. Repeat exports, nine retained meshes, 262 clearance probes, 111 sidewalk controls, five served hashes, 679 archived files, 203 unit tests, viewer pins, formatting, Ruff and build passed. Verified in the research worktree and included in this release. [Matched views](D:/github/opencampus-interior-research-20261116/exterior-l2/src-north-bike-shelters-20261201/src-bicycle-parking-comparison.jpg) · [Verification](D:/github/opencampus-interior-research-20261116/exterior-l2/src-north-bike-shelters-20261201/verification.json).

## 2026-12-01 - Register the SRC west sloped approach and entrance garden

- Fit the continuous west walk, curved bed, brick edges, two lantern piers, seven chain posts, shrubs, flowers and green name sign from three aerial dates and ground views. Add 12 route edges from the marked crossing and south sidewalk to the existing terrace. Paving grades, plant dimensions and the sign profile are estimates. [Site review](docs/east-fifteenth-hayward-review-2026-11-27.md#student-recreation-center-west-sloped-approach-and-entrance-garden).
- Desktop and phone each loaded 611 exteriors and passed 137 walk probes, 358 calculated route probes, 45 sidewalk controls and all garden and fixture checks. Keyboard walks passed both ways. The forced GLB 404 retained all models. Repeat export, 16 retained treads, seven matching meshes, 182 grade probes, 79 retained route edges, five served hashes, 679 archive checks, 203 unit tests, viewer pins, formatting, Ruff and production build passed. Verified in the research worktree and included in this release. [Matched views](D:/github/opencampus-interior-research-20261116/exterior-l2/src-north-ramp-20261201/src-west-walk-comparison.jpg) · [Verification](D:/github/opencampus-interior-research-20261116/exterior-l2/src-north-ramp-20261201/verification.json).

## 2026-12-01 - Reconstruct the SRC north stairs and terrace

- Register three flights, nine rails, three lantern piers, an intermediate landing and the common terrace from ground views and aerials. Add 25 walking edges for both approaches, the south sidewalk and the marked East 15th crossing. Stair heights and the upper east tread count use estimates. [Site review](docs/east-fifteenth-hayward-review-2026-11-27.md#student-recreation-center-north-stairs-and-terrace).
- Cold desktop and phone each loaded 611 exteriors and checked 16 treads, six collision positions, 404 new approach samples and 904 prior route controls. First-person keyboard walks covered all flights in both directions. The forced GLB 404 retained 611 exteriors and matched 954 prior fallback samples. Two matching exports, six retained meshes, 117 off-approach pavement points, five served hashes, 679 archive checks, 203 unit tests, viewer pins, Ruff, formatting and production build passed. Verified in the research worktree and included in this release. [Matched views](D:/github/opencampus-interior-research-20261116/exterior-l2/src-north-stairs-20261201/src-north-stair-comparison.jpg) · [Verification](D:/github/opencampus-interior-research-20261116/exterior-l2/src-north-stairs-20261201/verification.json).

## 2026-12-01 - Release the Student Recreation Center fountain and Outdoor Program Barn streetscape

- This release includes the verified fountain, the Barn planting and the East 18th roadside details. In the release worktree, both site exports and three dependent exports reproduced the installed files byte for byte, the route coverage matched, and 206 unit tests, 663 archive checks, viewer pins, formatting, Ruff and the production build passed. A cold desktop Chrome run matched all 611 exterior geometry IDs, completed 110 scenery blocks and 159 detail jobs, and checked the fountain, the Barn stair, planting, curb, parking paint, sign and existing routes.

## 2026-12-01 - Reconstruct the Student Recreation Center basalt fountain

- Fit a 12.029 m² recessed basin, 19 representative basalt pieces, 11.600 m of flanking brickwork and two lanterns from dated views and orthophotos. Recess the basin through four source-pinned terrain cells. Water models the documented running state with static geometry. [Site review](docs/east-fifteenth-hayward-review-2026-11-27.md#student-recreation-center-basalt-fountain).
- Desktop and phone each loaded 611 exteriors, checked 43 clear sidewalk points and 904 samples on eight retained route directions. The forced GLB 404 restored the prior terrain and fallback routes. Two matching exports, 85 static sidewalk controls, five served hashes, 679 archive checks, 203 unit tests, formatting, Ruff and the production build passed. Verified in the research worktree and included in this release. [Matched views](D:/github/opencampus-interior-research-20261116/exterior-l2/src-basalt-fountain-20261201/src-fountain-comparison.jpg) · [Verification](D:/github/opencampus-interior-research-20261116/exterior-l2/src-basalt-fountain-20261201/verification.json).

## 2026-12-01 - Register the East 18th curb and parking panel at the Barn

- Fit 52.75 m of curb and 85.16 m² of roadside soil. Trim the former asphalt, restore three stall marks and use three ground views to locate the July 2024 parking panel. Heights and profiles are estimated. [Site review](docs/hayward-square-track-review-2026-11-27.md#east-18th-verge-curb-and-parking-panel).
- Cold-cache desktop and mobile loaded 611 exteriors each. The pavement, sign, collision and three clear-point probes passed. Eight prior route directions matched 944 samples per profile. The forced site GLB 404 matched the earlier fallback. Two deterministic exports, 66 off-verge ground controls, three byte-identical dependent rebuilds, nine served hashes, 679 archive checks, 203 unit tests, formatting, Ruff and production build passed. Verified in the research worktree and included in this release. [Before and after](D:/github/opencampus-interior-research-20261116/exterior-l2/barn-entry-sign-20261201/east-18th-verge-comparison.jpg) · [Verification](D:/github/opencampus-interior-research-20261116/exterior-l2/barn-entry-sign-20261201/verification.json).

## 2026-12-01 - Register planting beside the Outdoor Program Barn south stair

- Fit two soil beds covering 65.016 m² and eleven representative shrub groups to the registered imagery. Retain the prior stair, apron, road, walkable surfaces and existing trees. Species, crown sizes and individual planting counts are estimates. [Site review](docs/hayward-square-track-review-2026-11-27.md#outdoor-program-barn-south-planting-beds).
- Cold-cache desktop and phone each loaded 611 exteriors and verified eleven shrub centers, six soil samples, twelve clear points and 944 samples along eight unchanged route directions. The forced GLB 404 retained all exterior models and the earlier fallback routes. Two deterministic exports, three byte-identical dependent packages, nine served file hashes, 679 archived files, 203 unit tests, formatting, Ruff and production build passed. Verified in the research worktree and included in this release. [Before and after](D:/github/opencampus-interior-research-20261116/exterior-l2/barn-south-planting-20261201/barn-planting-comparison.jpg) · [Verification](D:/github/opencampus-interior-research-20261116/exterior-l2/barn-south-planting-20261201/verification.json).

## 2026-12-01 - Verify the E 171 and E 170 cemetery plots and the Barn stair on Pages

- GitHub Pages deployed `c2d2697`. Cold-cache desktop and mobile Chrome each matched 611 exterior geometry IDs and completed 110 scenery blocks and 159 detail jobs. Each checked 12 E 171 markers, 14 E 170 rail hits, eight posts, four crown points, 18 Barn tread probes, six rail collision points and the Barn's 6.264 m route in both directions. Each matched 2,797 cemetery route samples. The 130 deployed file hashes matched the release build. [Pages run](https://github.com/williamQ96/open-campus-uo/actions/runs/46646325770) · [Verification](D:/github/opencampus-interior-research-20261116/exterior-l2/uo-bike-repair-l2-20261201/pages-online/release-verification.json).

## 2026-12-01 - Release the E 171 and E 170 cemetery features and the Barn stairs

- This batch includes the three verified exterior refinements. The release worktree passed 206 unit tests, 663 archive checks, both deterministic site rebuilds, the route coverage regeneration, six asset pins, formatting and the production build.

## 2026-12-01 - Reconstruct the Outdoor Program Barn south stair

- Reconstruct the south approach with six representative treads, two green handrails and an 18.627 m² apron. Join the existing East 18th sidewalk. The flight drops 0.86 m and the calculated route is 6.264 m in either direction. The exact tread count awaits field confirmation. [Site review](docs/hayward-square-track-review-2026-11-27.md#outdoor-program-barn-south-stair-and-apron).
- Cold-cache desktop and phone each loaded 611 exteriors and passed 18 tread checks, six rail collision checks and 56 branch samples. Six existing route distances matched, keyboard traversal passed in both directions, and the forced site GLB 404 retained all exteriors. Repeat export, three unchanged dependent exports, 203 unit tests, 679 archive files, viewer pins, formatting and the production build passed in the research worktree. Verified in the research worktree and included in this release. [Browser evidence](D:/github/opencampus-interior-research-20261116/exterior-l2/uo-bike-repair-l2-20261201/verification.json) · [Before and after](D:/github/opencampus-interior-research-20261116/exterior-l2/uo-bike-repair-l2-20261201/barn-approach-comparison.jpg).

## 2026-12-01 - Reconstruct Griffin E 170 railing and the shaft crown

- Fit 12.150 m of double rail and eight posts to the existing east and north curb traces and the 2016 ground view. Add two narrow collision strips. Refit the shaft’s stepped base and four arches around a raised dome. Its height remains 2.14 m. Rail widths, crown dimensions and finish are estimates. Gate location and the remaining rails need field confirmation. [Site review](docs/pioneer-cemetery-inner-grid-2026-11-27.md#griffin-e-170-ironwork-and-monument-cap).
- Cold-cache desktop and phone each loaded 611 exteriors and matched 14 rail hits, eight post tops, four crown details, 12 neighboring E 171 markers and 2,797 support and collision probes on eight existing route directions. Forced GLB 404 retained 611 exteriors and four base directions with 1,612 probes. Two exports, 38 retained meshes, five served hashes, 203 unit tests, 679 archive checks, viewer pins, Ruff, formatting and production build passed. Verified in the research worktree and included in this release. [Matched views](D:/github/opencampus-interior-research-20261116/exterior-l2/pioneer-griffin-ironwork-20261201/griffin-comparison.jpg) · [Verification](D:/github/opencampus-interior-research-20261116/exterior-l2/pioneer-griffin-ironwork-20261201/verification.json).

## 2026-12-01 - Model the E 171 veterans plot at Pioneer Cemetery

- Register eight upright stones and four low tablets using the 1930 numbered plat, burial register, ground photo and historic lidar. Seat the markers on the existing rendered grade and add eight upright collision footprints. Marker positions, profiles and dimensions are approximate. Exact grave assignments and inscriptions await field confirmation. [Site review](docs/pioneer-cemetery-inner-grid-2026-11-27.md#spanish-american-war-veterans-plot-e-171).
- Cold-cache desktop and phone each loaded 611 exterior models, passed 12 marker probes and matched 2,797 support and collision probes on eight prior route directions. An inner-grid GLB 404 retained 611 models, four base directions and 1,612 route samples. The repeat exports, 37 retained meshes, 60 static rays, five served hashes, production build, 203 unit tests, 679 archive checks, viewer pins, formatting and Ruff passed. Verified in the research worktree and included in this release. [Matched views](D:/github/opencampus-interior-research-20261116/exterior-l2/pioneer-veterans-e171-20261201/e171-comparison.jpg) · [Verification](D:/github/opencampus-interior-research-20261116/exterior-l2/pioneer-veterans-e171-20261201/verification.json).
- Correct the acquisition date for the E 171 and Walton west point source to 2013–2015. The shared tile header records file creation in 2017. The dated 2017 aerial remains a separate source. [NOAA acquisition record](https://www.fisheries.noaa.gov/inport/item/57407).

## 2026-12-01 - Verify Spangler South Garden, Walton Avenue west and the GAR plot on Pages

- GitHub Pages deployed `cf4e757`. Desktop Chrome and phone emulation each verified 611 exterior IDs, 110 scenery blocks, 159 detail jobs, 12 bench and eight planter probes, 55 Walton probes, 25 GAR probes, 15 Hayward surface hits and 1,720 route samples. All 128 served files matched the release build by SHA-256. The 12 targeted landscape browser cases, including forced asset failures, passed locally. [GitHub Pages](https://github.com/williamQ96/open-campus-uo/actions/runs/46638925706) · [Verification](D:/github/opencampus-interior-research-20261116/exterior-l2/spangler-walton-gar-pages-20261201/online/release-verification.json).

## 2026-12-01 - Release Spangler South Garden, Walton Avenue west and the GAR plot

- The release includes the Spangler benches and planting beds, Walton west grass and plot stones, GAR foreground paving and tablet, and Hayward terrain diagnostics. Earlier checks for the cemetery details are linked from the [west plot stones](docs/pioneer-cemetery-inner-grid-2026-11-27.md#walton-avenue-west-plot-stones) and [GAR plot](docs/pioneer-cemetery-landscape-review-2026-11-26.md#gar-plot-paving-and-the-2007-rededication-tablet) reviews.
- From the Pages worktree, both site packages rebuilt byte for byte with all 29 route profiles. The production build, 206 unit tests, formatting, 663 archived files, viewer hashes and 128 locally served file hashes passed. The cemetery package permits its ninth walkable bound for GAR paving. The scenery catalogue is pinned to the two new site descriptors.

## 2026-12-01 - Restore separate landscape surface diagnostics

- On sites with distinct terrain and walkable meshes, expose both named meshes in the viewer probe. Hayward's south apron can now report paving and replacement terrain independently. Align the browser census with six source-tree removals recorded in the site descriptors, including pilot tree 230 at the museum retaining wall. [Hayward review](docs/hayward-midblock-review-2026-11-27.md#hayward-pavement-and-terrain-diagnostics).
- Desktop Chrome and phone emulation each matched 15 independent mesh hits over 12 positions. Both forced GLB 404 scenarios retained 611 exterior models. Hayward restored ten context trees and the museum restored one pilot tree. The production build, 203 unit tests, five served hashes, 679 archive checks, viewer pins and formatting passed. Verified in the research worktree and included in this release. [Verification](D:/github/opencampus-interior-research-20261116/exterior-l2/hayward-landscape-diagnostics-20261201/verification.json).
- The historic landscape and context-tree suites passed all 12 cases on the development server. The two earlier historic landscape failures now pass with the named Hayward surfaces and the recorded tree census. [Full browser log](D:/github/opencampus-interior-research-20261116/exterior-l2/hayward-landscape-diagnostics-20261201/dev-suite.log).

## 2026-12-01 - Refit Spangler South Garden outside Knight Library

- Register the four wooden benches and two inset beds from county aerials and the artist's site photograph. Restore the paved bench recesses and route the 48.591 m terrace branch around the planters and lamp. Bench dimensions, planter rims and plant forms are estimates. The three sculptural lights still need anchor and artwork evidence. [Site review](docs/southwest-campus-green-review-2026-11-27.md#spangler-south-garden-seating-and-inset-planting).
- Cold-cache desktop Chrome and phone emulation each loaded 611 exteriors and passed 12 bench, eight planter, 2,020 registered-route and 2,112 calculated-route probes. The forced GLB 404 matched the earlier fallback of 610 exteriors in both builds. Two exports, six byte-identical neighboring packages, 80 route profiles, 15 served hashes, 203 unit tests, 679 archive checks, viewer pins, formatting, Ruff and the production build passed. Verified in the research worktree and included in this release. [Verification](D:/github/opencampus-interior-research-20261116/exterior-l2/spangler-south-garden-20261201/verification.json).
- The broader historic landscape browser spec reports mismatches in the Hayward midblock surface probes and pilot-tree count. A comparison using the previous garden files reproduced those readings and matched every state field outside the changed seats and planter collisions. [Browser log](D:/github/opencampus-interior-research-20261116/exterior-l2/spangler-south-garden-20261201/historic-landscape.log) · [Baseline comparison](D:/github/opencampus-interior-research-20261116/exterior-l2/spangler-south-garden-20261201/historic-control.json).

## 2026-12-01 - Join the evidenced grass reaches on Walton Avenue West

- Use dated Lane County aerials and 65 classified 2017 ground returns to join the central grass patches and extend the Kelley-side margin. The new surface covers 49.961 m² and follows the pinned grade. The grass width is estimated and the remaining shaded intervals still need recent ground evidence for through access. [Site review](docs/pioneer-cemetery-inner-grid-2026-11-27.md#walton-avenue-west-grass-continuity).
- Cold-cache desktop Chrome and phone emulation each loaded 611 exteriors and passed 27 new grass probes, 13 controls and 2,338 support and collision probes. The eight route directions match the baseline, including the 293.037 m west detour. The GLB 404 check retained 611 exteriors and passed 1,374 probes. Two repeat exports, 1,590 grade probes, 36 retained meshes, seven served hashes, 203 unit tests, 679 archive checks, viewer pins, formatting and the production build passed. Verified in the research worktree and included in this release. [Matched views](D:/github/opencampus-interior-research-20261116/exterior-l2/pioneer-walton-west-continuity-20261201/walton-west-continuity-comparison.jpg) · [Verification](D:/github/opencampus-interior-research-20261116/exterior-l2/pioneer-walton-west-continuity-20261201/verification.json).

## 2026-12-01 - Verify the McKenzie garden and Dads’ Gates approach on Pages

- GitHub Pages deployed `fbd5e54`. Cold-cache Chrome desktop and phone emulation each verified 611 exterior IDs, loaded 110 scenery blocks and settled 159 refinements. Both passed 668 bidirectional probes on the 58.301 m route, 36 tread probes, five standing-stone collision probes, four tree-trunk collision probes and nine crossing-mark probes. The 126 served files matched the release build by SHA-256. Both local forced-404 cases retained 611 exterior models. [Deployment](https://github.com/williamQ96/open-campus-uo/actions/runs/46630945618) · [Verification](D:/github/opencampus-interior-research-20261116/exterior-l2/mckenzie-approach-pages-20261201/online/release-verification.json).

## 2026-12-01 - Connect the McKenzie garden stair to Dads’ Gates Axis

- Register the existing approach around the south planting bed using county aerials, university maps and ground returns. Add 52.529 m² of concrete, three crossing bars, a 10.280 m² planted verge and four inventory trees. Link the new 30.495 m approach to the original axis. Under-canopy width, grade and crown geometry remain estimates. [Site review](docs/friendly-collier-mckenzie-exterior-review-2026-11-24.md#upper-approach-to-dads-gates-axis).
- Cold-cache desktop Chrome and phone emulation each loaded 611 exteriors. Both passed 668 samples on the bidirectional 58.301 m garden-to-axis route, four trunk collisions, nine marking probes, and 1,540 nearby route samples. The nearby lawn approach detours by 6.442 m around cedar 119 in each direction. Two forced GLB 404s each retained 611 exteriors. Two matching exports, 80 route profiles, seven served hashes, format, Ruff, 203 unit tests, 679 archive files, viewer pins and the production build passed. Verified in the research worktree and included in this release. [Verification](D:/github/opencampus-interior-research-20261116/exterior-l2/mckenzie-campus-approach-20261201/verification.json).

## 2026-12-01 - Rebuild the lower stair at the McKenzie garden

- Register the south stair using the original plan, historic and current photographs, and the 2017 grade returns. Add the 12 modeled risers, two rails, a concrete landing and the 25.153 m garden-to-landing route. Replace six terrain cells and 25 intersecting lawn faces. Restrict endpoint access to the modeled approach. Exact dimensions and the upper approach toward the campus network remain to be confirmed. [Site review](docs/friendly-collier-mckenzie-exterior-review-2026-11-24.md#south-stair-and-landing).
- Desktop Chrome and phone emulation each loaded 611 exteriors and passed 36 visible tread probes, 24 rail collision probes, 338 bidirectional stair-route samples and 1,500 nearby route samples. Keyboard traversal passed uphill and downhill. The forced GLB 404 retained 611 models and passed 1,486 route samples. Two exports matched, two dependent packages reproduced, and the 79 route profiles, formatting, Ruff, 203 unit tests, the Friendly, Collier and McKenzie browser regression, 677 archived files, viewer pins and production build passed. Verified in the research worktree and included in this release. [Verification](D:/github/opencampus-interior-research-20261116/exterior-l2/mckenzie-east-stairs-20261201/verification.json).

## 2026-12-01 - Reconstruct the McKenzie courtyard standing stone

- Fit the stone beside the timber seat using the 2023 county aerial and university photographs from 2024–2025. Model the widened crown and add the collision footprint. The identification as Steve Gillman's 1979 *Keeper*, the 1.50 m height and the profile are estimates. [Site review](docs/friendly-collier-mckenzie-exterior-review-2026-11-24.md#standing-stone-beside-the-south-seat).
- Cold-cache desktop Chrome and phone emulation each loaded 611 exteriors and passed five stone collision probes, three clear controls, 144 local walk samples and 1,500 nearby route samples. A forced GLB 404 retained 611 exteriors and passed 1,486 route samples. Two exports matched. The seven existing meshes, two dependent packages and 79 compiled route profiles passed comparison. Format, Ruff, 202 unit tests, 677 archive records, viewer pins and the production build passed. Verified in the research worktree and included in this release. [Verification](D:/github/opencampus-interior-research-20261116/exterior-l2/mckenzie-keeper-20261201/keeper-verification.json).

## 2026-12-01 - Reconstruct the McKenzie Hall east garden

- Register the built gravel, drain strip, paving, three beds, two conifers and about 14.66 m of timber seating. Add a 14.35 m route within the court. The finishes and planting geometry are estimates. The external stair connection and stone obelisk still need field verification. [Site review](docs/friendly-collier-mckenzie-exterior-review-2026-11-24.md#east-sunken-garden-timber-seating-and-walk).
- Cold-cache desktop and phone each loaded 611 exterior models and passed 144 local walk samples and 1,500 samples on nearby routes. The keyboard walk covered 10.43 m, and an injected GLB 404 retained 611 exteriors. Two exports matched, and the older meshes kept their original buffers. Verified in the research worktree and included in this release. [Matched views](D:/github/opencampus-interior-research-20261116/exterior-l2/mckenzie-east-garden-20261201/mckenzie-garden-comparison.jpg) · [Verification](D:/github/opencampus-interior-research-20261116/exterior-l2/mckenzie-east-garden-20261201/garden-verification.json).

## 2026-12-01 - Register the Many Nations Flag Project hardware at EMU

- Fit nine pole centers to two county aerials and corroborate the installation with university records and ground photographs. Build the tapered shafts, rounded concrete bases, plate settings, collars and halyards. The 7.62 m shaft height and hardware profiles are estimates. Flags and individual plaque designs await further source review. [Site review](docs/pilot-hardscape-l2-2026-11-26.md#many-nations-flag-project-at-the-emu-amphitheater).
- Desktop and phone cold-cache runs each loaded 611 exteriors and passed nine pole heights, 45 pedestal collision probes, nine plaque probes and 2,468 walk samples. Five bidirectional routes match the baseline. One route detours around a base by 0.201 m in both directions. First-person keyboard movement stops at the west pedestal. A forced GLB 404 restores all six baseline routes and retains 611 exteriors. The two older mesh buffers, three regenerated dependent packages, 78 route coverage records, nine served hashes, 677 archived assets, 202 unit tests and the production build passed. Verified in the research worktree and included in this release. [Matched views](D:/github/opencampus-interior-research-20261116/exterior-l2/emu-tribal-flagpoles-20261201/emu-plaza-comparison.jpg) · [Verification](D:/github/opencampus-interior-research-20261116/exterior-l2/emu-tribal-flagpoles-20261201/flagpole-verification.json).

## 2026-12-01 - Refit the three Duck Dunes sand courts

- Model the 5 cm perimeter tapes, dark net bands, open mesh with yellow woven lettering, padded posts and striped antennae. Use the facility plan, 2026 opening photographs and USA Volleyball dimensions. Equipment profiles and lettering size are estimates. The original sand grade, physical access and collision boxes match the baseline. [Site review](docs/hamilton-great-lawn-duck-dunes-2026-11-26.md#court-boundary-tapes-and-net-hardware).
- Cold-cache desktop and phone previews each loaded 611 exteriors and passed 72 boundary, 12 pole and antenna, and 852 route probes. The overhead view confirms the tape contrast at all 72 points. A forced GLB 404 restores the legacy buildings and retains two bidirectional access routes with 248 probes. Two matching exports, four regenerated dependent sites, 78 route profiles, seven served hashes, 677 archive files, viewer pins, formatting, 202 unit tests and the production build passed. Verified in the research worktree and included in this release. [Matched views](D:/github/opencampus-interior-research-20261116/exterior-l2/duck-dunes-court-fixtures-20261201/duck-dunes-net-comparison.jpg) · [Verification](D:/github/opencampus-interior-research-20261116/exterior-l2/duck-dunes-court-fixtures-20261201/court-verification.json).

## 2026-12-01 - Complete the low return and apron at the museum north stair

- Rebuild the 3.809 m low return, short round pier, one through slit, two shallow recesses and the visible face of the wall fixture. Restore 5.381 m² of paving beside the wall. The 2021 County aerial and two 2011 ground views inform the locating estimate and about 1.16 m exposed pier height. The wall section and fixture depth remain estimates. The shaded southern end awaits direct evidence. [Site review](docs/gerlinger-field-green-review-2026-11-26.md#low-return-at-the-museum-north-stair).
- Desktop and phone previews each loaded 611 exterior models and passed 287 apron, 13 coping, one pier, seven opening and fixture, and 853 route samples. The north approach is 1.23 m shorter in both directions. Two other bidirectional routes match the baseline. A forced 404 retained all exteriors and the long through-route detour, with 1,207 supported samples. Repeat exports, the unchanged Annex files, 77 unchanged route profiles, seven served hashes, 677 archive entries, viewer pins, 202 unit tests and the production build passed. Verified in the research worktree. Included in the current Pages release. [Matched views](D:/github/opencampus-interior-research-20261116/exterior-l2/museum-low-return-20261201/low-return-comparison.jpg) · [Verification](D:/github/opencampus-interior-research-20261116/exterior-l2/museum-low-return-20261201/low-return-verification.json).

## 2026-12-01 - Refit Moon, Baby Warnock and the East 18th white rose

- Register estimated root positions for Moon at F 247 and Baby Warnock at A 490A using the association's tour, burial register and county aerials. Replace the older tall canopy at Baby Warnock with the photographed shrub form. Reconstruct the historic white-bloom shrub along East 18th from lidar, aerials and dated ground views. Its connection to the Wellborn tour stop remains unresolved. The newsletter's separately attested Charles Lawson at H 597 is retained. [Site review](docs/pioneer-cemetery-landscape-review-2026-11-26.md#moon-baby-warnock-and-the-east-18th-white-rose).
- Cold-cache desktop and phone previews each loaded 611 exterior models, passed 2,912 samples on five unchanged bidirectional routes, and returned 40, 57 and 36 crown hits. A forced cemetery GLB 404 retained the 610 other models and passed 1,310 route probes. Ten prior meshes and 78 route profiles were preserved. Two exports matched by hash, and seven served hashes, 202 unit tests, 677 archive entries, viewer pins and the production build passed. Verified in the research worktree. Included in the current Pages release. [Matched views](D:/github/opencampus-interior-research-20261116/exterior-l2/pioneer-three-roses-20261201/rose-comparison.jpg) · [Verification](D:/github/opencampus-interior-research-20261116/exterior-l2/pioneer-three-roses-20261201/rose-verification.json).

## 2026-12-01 - Prepare Hayward Field 3 and University Hall Walk for Pages

- Publish the seven-step north flight, 20.299 m curved ramp, guards and planted island at Hayward Field 3. Rebuild 1,112.680 m² of the University Hall Walk and McKenzie court with 19 Douglas firs and four dated concrete inscriptions. The modeled rise, material and planting details use estimates. The separate Hayward divider stair, the 1906 inscription and the historic west stair need field confirmation. [Landscape inventory](docs/landscape-l2-inventory.md).
- Reproduce both models in the release worktree. Verify tree positions against the release inputs and attach the University Hall Walk to the published Dads’ Gates and Hello Walk paths. Regenerate the 110-block scenery catalog with three revised blocks and preserve the prior 26 route coverage records. Formatting, 205 unit tests, the production build, 661 archive hashes, viewer pins and the expansion, activity and land-cover audits pass. The main-branch push triggers [GitHub Pages](https://github.com/williamQ96/open-campus-uo/actions/workflows/pages.yml).
- GitHub Pages deployed `951a75d`. Cold-cache desktop Chrome and phone emulation each matched all 611 exteriors, completed 110 scenery blocks and settled 158 detail jobs without exterior fallbacks. The run matched 145 published file hashes. Each profile passed 1,604 samples on three bidirectional routes for the two new sites, 35 stair surface probes, six rail collisions, 19 fir checks and four inscription checks. [Deployment](https://github.com/williamQ96/open-campus-uo/actions/runs/46608249378) · [Verification](D:/github/opencampus-interior-research-20261116/exterior-l2/landscape-two-pages-20261201/viewer-pages-951a75d-receipt.json).

## 2026-11-30 - Release four campus landscape L2 refinements

- Refit the Carter and A. J. Niles heritage roses in Pioneer Cemetery. Add the Hayward practice-field divider net and floodlight, and refine the Condon Oak and Class of 1897 plaque in Old Campus Quad. Add the Glenn Starlin courtyard walks, planting beds, timber gateways, Tomanowos display, granite glacial erratic, petrified wood and specimen signs. Photographs and aerials inform placement and appearance. Exact dimensions and some positions remain estimates. [Landscape inventory](docs/landscape-l2-inventory.md).
- Reproduce all four asset exports in the release worktree. Preserve the 25 existing route coverage footprints and add courtyard coverage. Regenerate the scenery catalog with the updated site hashes and verify that all 110 scenery meshes match the previous release byte for byte. Formatting, 205 unit tests, Vite production build, viewer pins and 659 archive checks pass. The main-branch push triggers the [GitHub Pages workflow](https://github.com/williamQ96/open-campus-uo/actions/workflows/pages.yml).
- GitHub Pages deployed `94b19a6`. Cold-cache desktop and mobile Chrome each matched all 611 exterior IDs to geometry, loaded 110 environment blocks, settled 157 detail jobs and matched 141 served file hashes. Each profile passed 2,130 walking probes over five bidirectional routes around the four sites and 1,310 probes at the cemetery west entry. [Deployment](https://github.com/williamQ96/open-campus-uo/actions/runs/46600813480) · [Desktop receipt](D:/github/opencampus-interior-research-20261116/exterior-l2/landscape-four-pages-20261130/viewer-pages-94b19a6-desktop-receipt.json) · [Mobile receipt](D:/github/opencampus-interior-research-20261116/exterior-l2/landscape-four-pages-20261130/viewer-pages-94b19a6-phone-receipt.json).

## 2026-11-29 - Prepare the Pioneer Cemetery west pedestrian entry for Pages

- Add the 34.041 m footway from Lot 20 to Dorris Avenue, with 87.341 m² of asphalt, 24.260 m² of gravel and 14 pedestrian edges. The bend, widths and surface transition under canopy use estimates. The research browser checks measured 33.53 m between the entry junctions and restored the original detour when the GLB was unavailable. [Site review](docs/pioneer-cemetery-landscape-review-2026-11-26.md#lot-20-and-the-west-pedestrian-entry).
- Reproduce the site bytes in the release worktree. Regenerate the scenery catalog with the added site and compare all 110 scenery GLBs byte for byte. The 24 existing route coverage records match. Formatting, 205 unit tests, the production build, 657 archive checks and viewer pins pass. This revision targets the main branch's [GitHub Pages workflow](https://github.com/williamQ96/open-campus-uo/actions/workflows/pages.yml).
- GitHub Pages deployed `af24179`. Cold-cache desktop Chrome and Chrome phone emulation matched 135 served files and loaded 611 exterior models, 110 environment blocks and all 156 detail jobs. Each passed 1,310 west-entry route probes. The two bidirectional sample routes measure 33.53 m and 95.30 m. [Deployment](https://github.com/williamQ96/open-campus-uo/actions/runs/46326546926).

## 2026-11-29 - Stream environment models in spatial blocks

- Prepack the main tree layers, shrubs, ferns, planted beds, benches and fixtures into 110 GLBs across 70 occupied 120 m cells. Dense cells use several bounded files. There is one active download and parse, up to three decoded blocks waiting to render, and a 265 kB upload budget per frame. Refresh the priority of waiting blocks from the camera's current projected coverage. Already started requests finish when the camera moves. Blocks fade in over 260 ms and upload their buffers once even outside the current view. A failed block retries once and the rest of the queue continues.
- The catalog pins its inputs and each block. Site review removals and the Bailey oak replacements remain represented. Walkable surfaces and fixture collision data are available at campus handoff. An unavailable catalog or incompatible site assembly uses the preceding environment layers. The Vite development server and `node scripts/export-scenery-blocks.mjs <new-directory>` regenerate the pinned blocks after source changes. The build and Pages workflow publish this revision from main.
- The cold-cache desktop Chrome SwiftShader run measured 110 of 110 blocks and one request at a time. Their combined size was 4.47 MB, down from 5.68 MB for the four previous environment GLBs. The largest new block was 152.5 kB. Detail handoff was 12.20 s versus 14.19 s in the comparison, and the last environment block attached at 67.52 s. A roughly 1.8 s handoff frame gap is still visible in software rendering. Three browser regressions passed, including a held block, a camera rotation, a retried 404 and queue completion. Formatting, 205 unit tests, production build, 655 archive records and viewer pins passed.

- GitHub Pages deployed `e6f00be`. Cold-cache desktop Chrome and Chrome phone emulation matched 133 served files and loaded all 110 scenery files, 611 exterior models and 155 detail jobs. Both profiles verified the environment triangle count, the eight Bailey oaks and 1,265 route probes each. [Deployment log](https://github.com/williamQ96/open-campus-uo/actions/runs/46268425767).

## 2026-11-29 - Publish the museum garden edge and cemetery interior refinements

- Update the museum garden's west retaining wall with two runs, stone coping and a northern pier. Fit five registered Portuguese laurels along the wall. Retain the Gerlinger Annex path and publish its reviewed predecessor reference. [Museum garden review](docs/knight-north-plaza-review-2026-11-27.md#south-continuation-of-the-museum-retaining-wall).
- Update Pioneer Cemetery's Covell sculpture, Garrett plot, documented interior grave features and northeast ground cover. Add 399.59 m² of grass and a 94.24 m walking connection along east Walton Avenue. Register 203.85 m² of visible lawn in three west Walton openings. West Walton keeps its existing detour. [Cemetery landscape review](docs/pioneer-cemetery-landscape-review-2026-11-26.md) · [Interior grid review](docs/pioneer-cemetery-inner-grid-2026-11-27.md).
- Rebuilt five scene packages, including the Rankin frontage dependency, with matching model and descriptor hashes. The route coverage export also matched. The local production browser confirmed all 611 exterior models and 155 settled jobs with zero fallbacks. The combined candidate passed the production build, formatting checks, 205 unit tests and verification of 544 archived files. The release is targeted to the main branch's [GitHub Pages workflow](https://github.com/williamQ96/open-campus-uo/actions/workflows/pages.yml).

- GitHub Pages deployed `f6ef109`. Cold-cache Chrome on desktop and phone emulation verified all 611 model IDs, including 520 background models, with no fallbacks. Both profiles settled all 155 detail jobs and displayed 100 ground blocks and 34 vegetation groups. The first detailed building appeared in 1.01 s and 1.26 s respectively. Both passed 1,265 route probes each and verified the museum wall, five laurels, Walton grass and Rankin frontage geometry. [Pages deployment](https://github.com/williamQ96/open-campus-uo/actions/runs/46265703600).

## 2026-11-29 - Apply nine building screenshots and stream the landscape in blocks

- Move 49 screenshot-matched IDs to background scope. The directory now has 91 tracked buildings and 520 background-only buildings. All 611 exterior models and their collisions remain. The new exclusions have no labels, cards, search entries or interior access and are skipped by future building refinement. [Screenshot mapping](docs/building-scope-screenshots-2026-11-29.md).
- Start the pinned L2 foundation while the building queue is running. Fade the first camera-prioritized 200 m ground blocks into the overview. During handoff keep the provisional ground until the corresponding authored block is visible. Reveal final ground, trees, understory and planting beds in batches of two to eight spatial blocks, based on frame time. The queue continues after a camera move. Each finished source mesh returns to its original batched draw. The viewer downloads one pinned foundation GLB, and the terrain grade, site cuts and navigation use the same authoritative data.
- A cold-cache desktop Chrome run with software rendering showed the first ground block at 2.09 s. The prior build first showed the fine foundation at 15.32 s. Full scene handoff took 15.01 s, and all 100 ground blocks and 34 vegetation groups were shown by 30.83 s. The longest main-thread task around handoff fell from 2.44 s to 2.00 s, while the longest sampled gap between frames remained around 1.8 s. All 155 detail jobs settled with no exterior fallbacks. Included in this Pages release candidate.
- A production-browser census matched geometry for all 611 exterior IDs. Clicking the retained Alderwood Manor roof confirmed a collision and opened no card. Three bidirectional routes passed 1,265 ground support and collision probes. Five production-browser regressions passed, including the held-resource case, camera input and excluded interior access. The production build, 205 unit tests, formatting, viewer hashes and 544 archived assets passed.

## 2026-11-29 - Apply the edited building list and stream exterior upgrades

- Apply all 468 CSV decisions by stable ID. The 328 new exclusions bring background-only buildings to 471. The directory retains 140 tracked buildings and the scene keeps all 611 exteriors. Background records keep their existing exterior geometry and collision. Labels, search, selection and entrance actions use the tracked directory. Direct interior URLs for excluded IDs return to the campus. Future building and interior refinement follows the same registry. [Building scope](docs/building-scope-2026-11-28.md#november-29-csv-decisions).
- Render lightweight terrain and roads first and fade the two batched white-model meshes in over 200 ms. Queue pinned exterior assets by the largest clipped on-screen building in each package. A camera move reorders waiting jobs, and workers continue until the queue settles. Once pinned geometry and vertex-color materials are ready, each building uses a complementary screen-space dither for its 300 ms swap. Both the base exterior models and the site review GLBs use texture-free materials. The final scene retains the camera and restores the earlier model or whitebox if an individual load fails.
- In local cold-cache Chrome with software rendering, the previous first detailed frame appeared at 6.91 s desktop and 6.69 s phone. The candidate displayed its first detailed building around 0.70 s on both. Both completed all 155 queued reviews with 611 exterior records. The production Pages results follow deployment.

- GitHub Pages deployed `5fd6076`. With a cold browser cache and desktop/phone emulation, time to the first detailed exterior fell from 19.30/19.19 s on the previous deployment to 2.14/2.12 s. The overview first frame was 1.34/1.33 s versus 1.00/1.01 s in the paired runs. Full walking and routing readiness was 23.99/22.49 s versus 19.30/19.19 s. Test timings are browser measurements on this connection. Both profiles checked all 611 IDs against rendered geometry, with zero model fallbacks and 155 of 155 jobs settled. The published directory matched all 140 tracked IDs, and a direct interior URL for an excluded ID returned to Overview without requesting the interior module. The production build, 205 unit tests, focused browser cases and asset pins passed. [Pages deployment](https://github.com/williamQ96/open-campus-uo/actions/runs/46257747791).

## 2026-11-29 - Stage the Knight terrace, museum stairs and Gerlinger south walk

- Register the north terrace stairs, portals, bronze fittings, fountain details and East Library Garden paving and furniture. Extend the garden through the two curved flights and the Gerlinger Annex west walk. Add the Lot 26 aisle and its connection to the existing south field path and west University Street sidewalk. The Annex west path and parking aisle remain separate near the fence. [Knight review](docs/knight-north-plaza-review-2026-11-27.md) · [Gerlinger review](docs/gerlinger-field-green-review-2026-11-26.md#west-annex-walk-and-lot-26-lane).
- The local production candidate matched all 611 exterior IDs to geometry and settled 155 detail jobs. Chrome verified the three bidirectional routes at 70.496 m, 25.410 m and 209.516 m. Four scene exports, 24 coverage records, 544 archived files, viewer hashes, formatting, 204 unit tests and production build passed. GitHub Pages verification follows the release workflow.

- GitHub Pages deployed `27ea199`. Cold-cache desktop and phone Chrome each matched all 611 exterior IDs to geometry, including 143 background models, settled all 155 detail jobs and loaded 430 resources with zero fallback exteriors. Each checked the three new routes in both directions at 1,265 supported, collision-free points, with one existing boundary anchor recorded separately. The direct gap near the Lot 26 fence remains closed in the route graph. [Pages deployment](https://github.com/williamQ96/open-campus-uo/actions/runs/46254761995).

## 2026-11-29 - Keep Overview panning horizontal

- Repeated vertical screen-space drags could lower the orbit target from 5.0 m to −184.5 m. Zooming in then put the camera at −7.3 m, below the campus. Use ground-plane panning so right drags preserve the pivot height. The same Chrome sequence kept the target at 5.0 m and the camera at 183.7 m after zooming to 269.5 m. The lower-left readout reports the live camera coordinates, heading and pitch, along with the Overview pivot and range.
- The production build, formatting, viewer hashes and 204 unit tests passed. Five focused Chrome cases passed, including the wheel-over-label case on rerun after replacing a fixed delay with a camera-settling check. Coverage includes consecutive vertical drags, wheel and right drags over building labels, left rotation, touch pan and pinch, and the Overview-to-detail transition.
- GitHub Pages deployed `8c000a0`. Cold-cache desktop and phone checks matched all 611 exterior IDs to geometry. Each completed 152 detail jobs and loaded 424 resources with zero fallback models. [Pages deployment](https://github.com/williamQ96/open-campus-uo/actions/runs/46246063739).

## 2026-11-28 - Display the camera pose and apply the three additional building outlines

- Add a small lower-left camera readout for local east, north, height, heading and pitch. Overview includes the orbit target and range. The readout appears on the first lightweight frame and tracks the actual camera through the transition and walking views.
- Add 105 stable IDs to the reversible background scope. The scene keeps the 143 background models and their collisions. Their labels, cards, directory entries and interactive entrances are disabled, and future building refinements skip them. The 1864 Moss Street roof sits outside the east outline and is pending review. [Building IDs and camera readout](docs/building-scope-2026-11-28.md).
- The production build, formatting, 204 unit tests and 513 viewer hashes passed. The three focused Overview browser cases passed, including the camera input case on a separate rerun after a test timeout. Six production browser gesture cycles responded. The reported near-stall remains unreproduced.
- GitHub Pages deployed `590c118`. Cold-cache desktop and phone checks matched all 611 exterior IDs to geometry and completed all 152 detail jobs with zero fallback IDs. Clicking the solid Fire Station 13 roof opened no building card. [Pages deployment](https://github.com/williamQ96/open-campus-uo/actions/runs/46137268094).

## 2026-11-28 - Extend the lawn color repair at the three marked campus sites

- Used the 2023 and 2025 Lane County aerials to trace five more planted areas at Collier House, Old Campus Quad and Memorial Quad. The changes recolor the existing L2 foundation, including the lawn beside Fenton Hall, the planting north of the Friendly Hall path fork and the grass beside the museum frontage. The production Chrome comparison changed 3,955 pixels at the same camera pose. Eight pavement, road, parking and verge samples matched pixel for pixel, and the 54,084-pixel live-shadow mask matched. The production build, all 204 unit tests and viewer hashes passed. The main-branch push triggers the GitHub Pages deployment. [Comparison and sources](docs/overview-release-2026-11-27.md#additional-verified-lawn-edges).

## 2026-11-27 - Correct the remaining ground-color patches at three campus lawns

- Use the two Lane County aerials to extend the L2 foundation color correction around Collier House, Old Campus Quad and Memorial Quad. Ten polygons cover confirmed planted ground along the existing paths and verges. The rightmost arrow points to the existing paved University District lot. The matched Chrome view changed 8,950 pixels. Eight road, paving, parking and verge samples matched exactly, as did the 52,793-pixel shadow mask above nine levels. The production build, 204 unit tests, formatting and viewer hashes passed. The main-branch push triggers GitHub Pages. [Ground comparison and sources](docs/overview-release-2026-11-27.md#remaining-ground-color-patches-from-the-annotated-screenshot).

## 2026-11-27 - Restore the paved surface in the University District parking lot

- The 2023 and 2025 Lane County aerials show a continuous paved interior at the west-side parking lot marked in the Overview screenshot. Remove 181 triangles from an inferred lawn overlay to expose the existing L2 asphalt. The matched browser renders changed 7,533 pixels inside the lot. Five parking, verge, road and paving samples were identical, and the 54,083-pixel live-shadow mask matched. All 204 unit tests, formatting, the production build and viewer pins passed. The main-branch push triggers the GitHub Pages deployment. [Ground comparison and sources](docs/overview-release-2026-11-27.md#university-district-parking-follow-up).

## 2026-11-27 - Offer retry while keeping the overview usable

- Keep the retry control available if the full detail manifest fails. Move its panel outside the main interaction area when the overview is already rendered. Report solid fallback outlines separately from the detailed building count and avoid inferring entrances from those outlines. Production browser regressions cover a manifest returning 503 and the Education Annex fallback. The follow-up is part of the main-branch Pages release. [Verification](docs/overview-release-2026-11-27.md).

## 2026-11-27 - Keep a building outline when the detailed site is its only model

- Attach the stable IDs to the 191 KB overview geometry and keep a solid outline for unavailable buildings that have no model in the underlying scene. A retained predecessor covering the same outline supplies the fallback where applicable. Production browser checks with deliberate 404s for Education Annex and Old Campus Quad kept all 611 IDs and drained 152 review jobs. The first map and first drag-response medians were 0.50 s and 0.58 s. All 204 unit tests, the production build, 538 archived asset checks and viewer pins passed. The follow-up is part of the main-branch Pages release. [Verification](docs/overview-release-2026-11-27.md).

## 2026-11-27 - Make Overview interactive before loading detail

- Draw the 180 KB terrain, roads and building footprints first, continue loading detailed sites in camera priority, and switch scenes with the same camera. Hide directory actions for 38 verified background building IDs while retaining their modeled exteriors and collisions. Restore color to the confirmed lawns around Collier House, Old Campus Quad and Memorial Quad. Route right-button pan and wheel events through the viewport, including over labels. [Release notes and browser checks](docs/overview-release-2026-11-27.md).
- Local production checks record cold-cache medians of 0.49 s to the first map and 0.59 s to the first drag response, previously 130.50 s and 133.96 s. All 152 jobs settled in the camera-away and missing-mesh test. The browser geometry audit found all 611 IDs. Three overview zoom levels, five building-card cases and two search cases passed. Formatting, 203 unit tests, the production build, 538 archived asset checks and viewer hashes passed. This change is the input to the main-branch GitHub Pages workflow.

## 2026-11-27 - Release the Onyx Bridge passage, Science Green west and Old Campus Quad

- This release collects the three verified L2 landscape packages below. It preserves the 611 exterior model IDs and adds 94 pedestrian links across the three sites. Release-worktree formatting, 201 unit tests, the production build, 537 archived asset checks and the viewer pins pass. The main-branch push triggers the GitHub Pages workflow.

## 2026-11-27 - Register Old Campus Quad paths and the Class of 1893 stone

- Model the memorial stone and carved lettering from the 2022 Villard close view. Match the 2007 survey location with about two metres of site uncertainty. Reconstruct 441.27 m² of cross-paths and three north-lawn and three east-side inventory trees. The five path branches add 37 links. The existing Hello Walk coverage prevents an off-pavement shortcut at the northwest tie. [Site review](docs/old-campus-quad-landscape-2026-11-27.md).
- Both local production profiles load 611 exterior IDs and 414 successful resources, with 93 file hashes and 1,670 samples per profile across four paved routes. Five focused browser cases, 201 unit tests, 537 archive checks, viewer hashes, build and repeat exports pass.

## 2026-11-27 - Complete the Science Green oval walk and model the glass stair enclosure

- Register the west and north arcs, three planting areas, 11 inventory trees and the above-grade glass exit enclosure. Replace the overshooting apron with the modeled oval enclosing 968.74 m². The 214.22 m² of new paving and 30 walking links connect East 13th, the Huestis-side branch and the sundial. The enclosure height, detailed planting and the central island fixture face use estimates. [Site review](docs/science-green-west-2026-11-27.md).
- Each production preview matches 611 exterior IDs, 412 successful responses, 91 served-file hashes and 1,839 successful samples on four routes. The 72.898 m route from East 13th to the north forecourt stays on registered paving. Five focused browser cases, 201 unit tests, the build, 535 archive checks, viewer pins and repeat exports pass.

## 2026-11-27 - Connect Onyx Bridge below the deck to the north map station

- Use four county orthophoto dates, the campus accessibility map and the 2023 terrain surface to fit 203.28 m² of paving and the restored north garden loop. Add 27 walking links, three beds and both campus-inventory trees. Grade under the bridge and curb and planting details use estimates. [Site review](docs/onyx-bridge-underpass-2026-11-27.md).
- The local desktop and phone each match 611 exterior IDs, 410 responses and 89 file hashes. All 1,133 samples per profile on three routes pass. The 54.025 m passage route and north garden have 0.857 m minimum sampled clearance to modeled obstacles. The minimum modeled headroom at five opening probes is 3.804 m. Three browser cases, 201 unit tests, production build, 533 archive checks, viewer hashes and repeat exports pass.

## 2026-11-27 - Release Cascade, Science Walk, Onyx Green and the Price courtyard at exterior L2

- Publish the connected Volcanology, Pacific Hall and Cascade courtyard walks and stairs, the dry Cascade Charley basin, the lower Science Walk and inventory Dawn redwood, both Onyx Green planting islands, and the Price Science Commons lower garden and public overlook. The four pinned scene packages add 130 pedestrian links. The walkway grades below the arch and the courtyard furnishings and planting include estimates. [Cascade access](docs/cascade-courtyard-access-2026-11-27.md) · [Science Walk east](docs/science-walk-east-2026-11-27.md) · [Onyx Green](docs/onyx-green-walks-2026-11-27.md) · [Price courtyard](docs/price-courtyard-2026-11-27.md).
- The release-candidate desktop and phone each match all 611 exterior IDs by geometry, including the earlier 610, with 609 individual objects, two IDs in shared geometry, 458 entrances and 408 successful tracked resource responses. All 87 sampled files match the build. The 201 unit tests, format check, production build, 531 archive checks and viewer pins pass. This commit is the GitHub Pages deployment input.

## 2026-11-27 - Model the Price Science Commons sunken courtyard and overlook

- Use the July 2023 DOGAMI surface and the contemporary design records to fit the 144.09 m² garden, 72.64 m² public terrace, 63.45 m² of planted beds and 37.61 m of glass guard. Add four overlook links from Onyx Green. The lower garden is visible from the upper route. Seating, planting and the representative pavilion face use estimates. The NOAA legacy tile’s 2017 header is a file creation date. Its Lane County collection dates to 2013–2015, which corrects the date used in the earlier Cascade and Onyx entries. [Site review](docs/price-courtyard-2026-11-27.md) · [Earlier NOAA collection](https://www.fisheries.noaa.gov/inport/item/57407).
- Both preview profiles match 611 exterior IDs, 408 successful responses and 87 file hashes. Six route paths are on registered paving and all 1,432 standing and collision probes pass. The 15.531 m overlook route is 4.072 m above the measured center floor sample at its endpoint. Five focused browser cases, 201 unit tests, the build, 531 archived-file checks and repeat exports pass. The update is local in the research worktree.

## 2026-11-27 - Close the Onyx Green walking loop and model the two planting islands

- Connect the Cascade apron to the East 13th sidewalk, the west plaza spine, the library’s south approach and the Willamette north passage. Register 706.18 m² of pavement, 309.90 m² of terrain transitions, 41 navigation links and 121.14 m² of planting islands with 75 representative clusters. Grade under screened edges and species are estimates. [Site review](docs/onyx-green-walks-2026-11-27.md).
- Both production profiles match 611 exterior IDs, 406 successful tracked responses and 85 served-file hashes. Five routes stay on the registered paving within 0.13 m and all 1,346 dense samples pass. The East 13th and west-spine routes measure 73.413 m and 42.442 m. Seven focused browser cases, 201 unit tests, production build, 529 archive checks, viewer hashes and repeated exports pass. The Onyx Green work is local in the research worktree.

## 2026-11-27 - Connect lower Science Walk to the west edge of Onyx Green

- Follow the museum’s lower east turn and separate the bridge deck from the low lidar returns. Add a 31.77 m alignment with 100.12 m² of pavement, 205.22 m² of grade transitions and 13 navigation links, plus the inventoried Dawn redwood 2448. Grade under the deck and the crown form use estimates. [Site review](docs/science-walk-east-2026-11-27.md).
- Desktop and mobile production previews match 611 exterior IDs, 404 successful tracked resources and 83 file hashes. The courtyard-to-apron route is 43.777 m, the lowest sampled under-deck separation is 3.897 m and all 1,977 dense samples pass. Eight focused browser cases, 200 unit tests, build, 527 archive checks, viewer hashes and repeated exports pass. The change is local in the research worktree.

## 2026-11-27 - Model the dry Cascade Charley fountain

- Fit the 18.47 m² lower pool against four county orthophotos and the 2017 lidar. The 0.239 m floor-to-coping difference and the 2026 dry-state photographs inform the stepped concrete, recessed outlet, blue tile and eight representative rocks. The upper water path, exact decorative inlays and listening markers remain open. [Fountain review](docs/cascade-charley-fountain-2026-11-27.md).
- Both production previews match the same 611 exterior IDs, 404 tracked responses and 83 file hashes. The seven route samples retain their paths, stay within the registered paving tolerance and clear the new courtyard collision by at least 0.680 m. All 1,467 dense samples pass. Eight focused browser cases, 200 unit tests, build, 527 archive checks, viewer pins and deterministic exports pass. The fountain and courtyard updates remain local to the research worktree.

## 2026-11-27 - Register the Pacific Hall east walkway and Cascade north access

- Register the 2026 campus access map against ten building corners with 0.151 m RMS. Fit the walk behind Columbia and along Pacific Hall and its junction to the Cascade courtyard. Model three treads and the photographed side rail to the Cascade arch. The new package covers 322.12 m² of paving, 101.80 m² of verge transitions and 44 navigation edges. Covered approach heights and rail dimensions use estimates. [Site review](docs/cascade-courtyard-north-2026-11-27.md).
- Desktop and phone production previews each match 611 exterior IDs, 404 tracked responses and 83 file hashes. The seven north and southwest samples stay within the 0.13 m paving tolerance and leave at least 0.680 m of fixture clearance. All 1,467 dense probes pass and the arch retains 2.932 m of minimum sampled headroom. Eight focused browser tests, 200 unit tests, production build, 527 archive checks, viewer pins and repeat exports pass. The package remains local in the research worktree.

## 2026-11-27 - Register the Volcanology west walk and Cascade courtyard southwest stair

- Use the museum guide, four orthophoto dates and 51,123 points from the 2017 lidar tile to fit 229.70 m² of walk and court. Build a seven-tread flight with two handrails, 44.66 m² of verges and seven shrub groups. Add 28 navigation edges from East 13th and reserve collision for the documented fountain footprint. Riser height, rail sections and screened path edges use estimates. [Site review](docs/cascade-courtyard-access-2026-11-27.md).
- Both production previews match 611 exterior IDs, 402 successful responses and 81 served-file hashes. Three routes stay on the registered paving within 0.13 m and clear the reserved basin or rails by at least 0.595 m. All 920 sampled positions return the new standing surface and a clear centerline. The six focused browser cases, 200 unit tests, build, 525 archived assets, viewer hashes and repeated exports pass. The change is local to the research worktree. Pages serves the Oregon Hall and Science Green release at `feb3fdf`.

## 2026-11-27 - Verify the Oregon Hall and Science Green release and screen Cascade Charley

- GitHub Pages published `feb3fdf`. Fresh desktop and phone sessions each match the same 611 exterior IDs, including the earlier set of 610. Each profile found 609 individual models, two IDs backed by shared geometry, 458 entrances and 400 successful tracked responses. All 79 sampled online files match the build. Both Science Green routes and all three Oregon Hall routes pass the 0.13 m paving tolerance. The eight release browser cases, 200 unit tests, viewer pins and 523 archive checks passed. [Release commit](https://github.com/williamQ96/open-campus-uo/commit/feb3fdf90a53092c6e875dd8831f87a4742d8ce3) · [Pages workflow](https://github.com/williamQ96/open-campus-uo/actions/runs/46074118812).
- The next local survey uses the Volcanology plan, four county orthophotos and the 2026 field views to register the Cascade Charley basin and a stair landing candidate. The four picks give a center near east −245.93 m and north 62.97 m; the current source graph has no node in the scanned courtyard. Stair, paving and art geometry remain pending. [Cascade Charley evidence](docs/cascade-charley-science-walk-screen-2026-11-27.md).

## 2026-11-27 - Publish Oregon Hall southeast grounds and Science Green east approach

- Register Oregon Hall's campus map station, two pedestrian lamps, stop sign, three benches, receptacle and thirteen shrub groups. Add 105.96 m² of foundation planting, 26.56 m² of map apron and 35.61 m² of seating paving connected by nine navigation edges. The map display is a project schematic. Fixture dimensions and partly obscured bed edges use estimates. [Oregon Hall review](docs/oregon-hall-southeast-landscape-2026-11-27.md).
- Register the 1912 Mays memorial sundial, 409.89 m² of Science Green paving, a 33.55 m² north bed, seven shrub groups and three trees from the campus inventory. Replace the inferred tree on the east walk. Twenty-five new navigation edges connect to the East 13th north sidewalk. Precise dial lettering and current plaque condition remain unresolved. [Science Green review](docs/science-green-sundial-2026-11-27.md).
- The desktop and phone research production previews match all 611 exterior IDs. They verify Oregon Hall seating routes of 7.738 m and 8.660 m and Science Green routes of 98.905 m and 89.204 m on the registered paving. The isolated Pages build, format check, 200 unit tests, 523 archived assets, viewer hashes and repeat exports pass. This changeset uses the existing main-branch GitHub Pages workflow.

## 2026-11-27 - Release Education Annex and its west approach

- Add University of Oregon building B0048 as a selectable L2 exterior, preserving the previous 610 exterior IDs. Its west porch, 7.39 m ramp, four-tread stair, name sign and planting beds model the outdoor approach. Eight route edges connect the entrance to the Kendall Plaza bypass. The ramp and door thresholds use image-based estimates. [Annex review](docs/education-annex-landscape-review-2026-11-27.md).
- A damaged Annex bundle or unavailable approach dependency leaves the previous 610-model scene available. The production build, formatting, 200 unit tests, 519 asset archive records, viewer hashes and repeated asset and route coverage exports pass. Desktop and phone production previews each matched all 611 exterior IDs to loaded geometry, with 458 entrances and 396 successful tracked responses. All 75 sampled files match the build by SHA-256. This release targets GitHub Pages from `main`. [Pages workflow](https://github.com/williamQ96/open-campus-uo/actions/workflows/pages.yml).

## 2026-11-27 - Release Frohnmayer east drive, Pioneer Cemetery west belt and HEDCO courtyard

- Register the Frohnmayer service drive, two walks and the Lot 20 to East 18th connection. Add 46 navigation edges and retire 30 inferred road edges while the replacement surfaces are loaded. The sampled end-to-end route is 218.729 m. [Frohnmayer review](docs/frohnmayer-east-drive-2026-11-27.md).
- Model 18 mature trees, four vine maples and six low plant groups along Pioneer Cemetery. Add 16 trunk collision bounds and 181.98 m² of verge cover. The Conger Lane stem positions for trees 4444 and 4446 still need field confirmation. [Western tree belt review](docs/pioneer-west-tree-belt-2026-11-27.md).
- Refine the HEDCO courtyard lawn, paving, two raised planters, south garden and west parapet. Add three benches, three lamps, one registered crabapple and nine fixture collision bounds. The overlay follows the existing scene grade. The west threshold and precise courtyard levels still need measurements. [Courtyard review](docs/hedco-courtyard-landscape-2026-11-27.md).
- Before deployment, desktop and phone production previews each matched 610 exterior IDs to loaded geometry with 608 individual models, two IDs backed by shared geometry, 457 entrances and 394 tracked resources. The build, formatting, 200 unit tests, nine targeted browser tests, 517 asset archive records, viewer hashes, 73 served-file comparisons and repeat exports pass. This release targets GitHub Pages from `main`. Education Annex remains in the research worktree. [Pages workflow](https://github.com/williamQ96/open-campus-uo/actions/workflows/pages.yml).

## 2026-11-27 - Release Pioneer Cemetery south plots, PLC courtyard and northeast wayfinding

- Add 12 exposed curb traces totaling 103.09 m and 36 anonymous markers between Cherry Avenue and Rankin Lane. Seven taller markers register collision. Connect Cherry east and Risdon south to the existing gravel network with eleven navigation edges. [Cemetery review](docs/pioneer-cemetery-inner-grid-2026-11-27.md#cherry-avenue-to-rankin-lane).
- Refit the PLC courtyard with a tapered Vigil plinth, two stair handrails, a 5.72 m guard and seven representative winter rose groups. Add the Agate–Franklin gateway sign, walk and crossing, and the north Onyx map station, entry apron, planter and five registered trees. Wayfinding adds 17 navigation edges. Small fixture and plant dimensions use estimates. [PLC review](docs/plc-east-court-review-2026-11-27.md#plinth-railing-and-rose-bed-refit) · [Wayfinding review](docs/northeast-campus-wayfinding-2026-11-27.md).
- Before deployment, desktop and phone production previews each matched the 610 exterior IDs to loaded geometry, with 608 individual models and two IDs backed by shared geometry. Each loaded 457 entrances and 388 tracked resources without errors or scene fallback. All 65 sampled files match the build by SHA-256. The three site exports reproduce byte for byte, and regenerated walking coverage matches the research coverage for the published sites. Build, formatting, 199 unit tests, five focused browser tests, 511 archive records and viewer hashes pass. The release targets GitHub Pages from `main`. Education Annex remains in the research worktree. [Pages workflow](https://github.com/williamQ96/open-campus-uo/actions/workflows/pages.yml).

## 2026-11-27 - Release East 18th Avenue, Rankin frontage and Southgate at L2

- Reconstruct 203.5 m of East 18th Avenue with both sidewalks, two Kincaid crossings, the Clinical Services south parking court, two planted beds and 62 pedestrian route edges. Connect the Rankin frontage to University Street and align the standing height with the visible sidewalk. [West approach](docs/east-18th-west-approach-2026-11-27.md) · [Rankin frontage](docs/rankin-frontage-2026-11-27.md).
- Register the two Southgate crossings, four curb ramps, two south sidewalk returns, bicycle guides, stop line and northwest signal pole with its University Street blade. The final Rankin graph has 65 edges. Grades and some fixture dimensions use estimates. [Southgate review](docs/southgate-junction-2026-11-27.md).
- Before deployment, desktop and phone production previews each matched all 610 exterior IDs to geometry, loaded 457 entrances and 386 tracked resources, and exercised six west approach and seven frontage routes. All 63 sampled files match the build by SHA-256. The three site bundles and the route coverage reproduce byte for byte. The build, formatting, all 199 unit tests, 509 archive records and viewer hashes pass. This release targets GitHub Pages from `main`. [Pages workflow](https://github.com/williamQ96/open-campus-uo/actions/workflows/pages.yml).

## 2026-11-27 - Pioneer Cemetery plots, HEDCO drop-off and Memorial Quad lamps

- Add 15 exposed curb traces, 40 anonymous markers, three grass strips and two shrubs to Pioneer Cemetery. Nine taller markers register collision. [Plot review](docs/pioneer-cemetery-inner-grid-2026-11-27.md).
- Model the HEDCO south drop-off, Lot 19, four planted islands and two marked crossings. Add 26 pedestrian edges from Kendall Plaza to the crossings and the Clinical Services north sidewalk. [Drop-off review](docs/clinical-dropoff-landscape-2026-11-27.md).
- Register six pedestrian lamps along Memorial Quad and the Knight Library apron, replacing four inferred fixtures. Fixture dimensions, small grade transitions and plant species use estimates. [Lamp review](docs/memorial-quad-lamps-2026-11-27.md).
- The GitHub Pages release keeps 610 active exterior IDs. Before deployment, fresh desktop and phone production previews each matched all 610 IDs to loaded geometry and recorded 382 successful resources. Fifty-nine served files match the build by SHA-256. Both landscape bundles, the parent cemetery mesh and descriptor, the pilot furnishings and the walking coverage reproduce byte for byte. Formatting, the production build, 199 unit tests, viewer pins and 505 asset archive records pass.

## 2026-11-27 - Align southwest fallback tests with the 610-model release

- The Southwest Campus Green, Kincaid and Kendall failure scenarios each keep 610 selectable exteriors in the release. Correct the three assertions that expected the research-only Annex to disappear. All 19 other focused browser cases passed on the published scene build, and the three corrected cases passed on rerun. This change updates test expectations.

## 2026-11-27 - Release Memorial Quadrangle paths, Bailey oaks, plaques and PLC east courtyard

- Refit the south crossing, the east walk and the X north of the ring. Join the straight walks to the Knight Library apron and constrain pin connections to the surveyed paving. Register the eight Bailey oaks and 26.45 m² of root openings. Crown and trunk details use estimates. [Paving review](docs/paving-corridors-l2-2026-11-26.md#memorial-quadrangle-south-walks-and-knight-library-apron) · [Bailey oak review](docs/memorial-quad-bailey-oaks-2026-11-27.md).
- Rebuild the PLC east courtyard with 497.51 m² of paving, four stair treads, three planting beds, two registered trees and a representative Vigil pedestal. Connect 14 route edges to the Quad and two entrances. Add the paired Gilbert inlays and the Kincaid Field pavement marker in Memorial Quad. The full sculpture and field measurements for the plaques remain pending. [Court review](docs/plc-east-court-review-2026-11-27.md) · [Plaque review](docs/memorial-quad-plaques-2026-11-27.md).
- Desktop and phone production previews match all 610 exterior IDs to geometry, including 608 individual meshes and two IDs backed by shared geometry. Each loads 378 resources and 457 entrances. All 54 sampled responses match the build. The build, formatting, 199 unit tests, 501 archived assets, viewer hashes, semantic activity, campus expansion, landcover and byte-for-byte route coverage rebuild pass. The release targets GitHub Pages. Education Annex and its approach remain in the research worktree. [Pages workflow](https://github.com/williamQ96/open-campus-uo/actions/workflows/pages.yml).

## 2026-11-27 - Release Knight Library forecourt and Kendall Plaza south lawn

- Publish the north forecourt, Bailey fountain, cast-stone seats and three planted terraces at Knight Library. Reconnect both existing stair approaches with 14 navigation edges around the basin. The current fountain operation, replacement cherry positions and new stair fixtures await field evidence. [Forecourt review](docs/knight-north-plaza-review-2026-11-27.md).
- Publish Kendall Plaza's south lawn, paths, edged gravel setting, three planting beds, seven registered trees, two lamps and 21 navigation edges. The artwork location has been surveyed and individual sculpture geometry awaits further evidence. [South lawn review](docs/kendall-plaza-landscape-review-2026-11-27.md#south-lawn-paths-and-gravel-setting).
- Both site exports and the route coverage reproduce byte for byte. The production build, formatting check, 198 unit tests, 497 archive checks, viewer hashes and semantic activity check pass. The desktop and phone production previews each match all 610 active exterior IDs to loaded geometry, with 457 entrances and 374 successful resource responses. All 48 sampled responses match the build. The release targets GitHub Pages. Education Annex and its west approach stay in the research worktree with the proposed additional exterior. [Pages workflow](https://github.com/williamQ96/open-campus-uo/actions/workflows/pages.yml).

## 2026-11-27 - Release southwest campus paths, courtyards and terraces

- Publish the cemetery and Southwest Campus Green endpoint routing corrections with the Kincaid Green and Lokey courtyard site, the Education South pavilion and stairs, and the Kendall Plaza terrace, planters, trees and walkways. [Landscape inventory](docs/landscape-l2-inventory.md).
- The release keeps the 610 active exterior IDs and 457 entrance records. Desktop and phone production previews each match geometry to all 610 IDs and load 372 tracked resources. Formatting, 198 unit tests, 495 asset archive checks and the viewer hashes pass. The release targets GitHub Pages from `main`. [Pages workflow](https://github.com/williamQ96/open-campus-uo/actions/workflows/pages.yml).

## 2026-11-27 - Kendall Plaza terraces and the Education South pavilion (local)

- Register the lower brick plaza, three east terrace levels and raised planting bed from dated orthophotos, ground returns and campus photographs. Add 25 registered trees, four benches, three lamps and 30 navigation edges across the plaza, promenade and east bypass. The Southwest Campus Green connector gains two edges and uses the lower court. [Kendall Plaza review](docs/kendall-plaza-landscape-review-2026-11-27.md).
- Restore the Lokey courtyard pavilion with four posts, a raised landing and two flights totaling 19 representative treads. The upper threshold and tread count use estimates. The university survey identifies the existing north–south covered route as the south covered walk. [Courtyard pavilion review](docs/kincaid-education-landscape-review-2026-11-27.md#south-pavilion-and-staircase).
- Desktop and phone production profiles verify all 610 exterior meshes, 372 resources and 27 Kendall waypoints. Four sample routes clear the east terrace within 0.13 m of the registered pavement. Repeat exports match, the build and formatting pass, and 198 unit tests, ten focused browser checks, 495 asset checks and viewer hashes pass. The work is local over Pages revision `c2020b7`.

## 2026-11-27 - Kincaid Green and Lokey Education courtyard (local)

- Rebuild the horseshoe walk and the brick courtyard. Add 841.57 m² of concrete, 408.76 m² of brick paving, 3,990.33 m² of lawn, seven planting beds and 52 registered trees, including the five historic Douglas-firs. Add four benches, three lamps and the 31.40 m covered Scholar's Walk. [Site review](docs/kincaid-education-landscape-review-2026-11-27.md).
- Add 45 route edges and verify 43 waypoints. The viewer registers the cemetery and Southwest Campus Green path packages in order before installing the linked landscape. Five walk and four collision probes pass in both production profiles. One sampled route strays up to 0.133 m from the paving at a bend.
- Two exports match byte for byte. Four paired views, 610 exterior meshes, 370 resources per device, 198 unit tests, ten focused browser checks, 493 asset checks and viewer hashes pass. The work is local over Pages revision `c2020b7`.

## 2026-11-27 - Keep cemetery and Southwest Campus Green access links on paving (local)

- Use the modeled paths, terrace, east stair and Rankin Lane sidewalk to constrain route endpoint links when a pin lies on the surveyed paving. Apply coverage for site packages whose geometry hash matches and whose paths loaded successfully. Off-pavement pins retain approximate access. The Lot 20 drive aisle is excluded from the pedestrian coverage. [Site review](docs/southwest-campus-green-review-2026-11-27.md#paved-route-access).
- Desktop and phone each verify all 610 exterior meshes and 368 resources. Five former shortcuts and the north Risdon control stay within 0.13 m of the modeled pavement, as do five offset pin pairs in both directions. The cemetery-to-lot sample increases from 116.91 m to 250.87 m. One waypoint route tracks the pavement edge for 1.025 m within the registration tolerance.
- Repeat exports match the two published site packages and the new coverage file byte for byte. The production build, formatting, 198 unit tests, nine focused browser tests, 491 archived assets and viewer hashes pass. The navigation changes are local over Pages revision `c2020b7`.

## 2026-11-27 - Release Southwest Campus Green and Spangler South Garden

- Model 5,490.41 m² of lawn, 1,293.48 m² of terrace and paths, 11 planting beds and 29 trees placed from the university inventory. Add three benches, four lamps and a representative Lot 20 board. Match the car park's two striped aisles, four accessible symbols and visible tree-island curbs. [Site review](docs/southwest-campus-green-review-2026-11-27.md).
- Add 40 navigation edges and verify 39 waypoints. The southwest path validator uses the pinned cemetery descriptor for the shared approach anchor. Across three browser route samples, the viewer's endpoint shortcuts still leave the modeled pavement. Register Wayne Chabre's *Trees of Knowledge* as a group in the site inventory. Individual supports and redistributable shapes remain pending.
- Two exports match byte for byte. Six paired renders and eight surface probes verify the terrace, lawn, parking and cemetery seam. Desktop and phone both load all 610 IDs with triangle geometry and 368 resources. Production build, formatting, 197 unit tests, 12 focused browser tests, 491 asset checks and viewer pins pass. These changes are part of the November 27 outdoor L2 release.

## 2026-11-27 - Release Pioneer Cemetery northwest and Knight Library approach

- Register 197.42 m² of pavement beside Knight Library, correct the exposed Conger Lane alignment and reconnect Dorris, Walton and Cherry avenues. Add a 30.75 m grass trace, two ivy patches, seven curb groups and 14 anonymous stone forms. Screened route widths and the smaller profiles remain approximate. [Cemetery northwest review](docs/pioneer-cemetery-landscape-review-2026-11-26.md#conger-lane-shelley-lane-and-the-library-approach).
- Add 50 navigation edges. Both profiles register all 48 waypoints and find the 244.03 m route from the library approach to north Risdon Lane on the modeled surface. Two other route queries use endpoint shortcuts across 31.35 m and 9.34 m of grass. The authored graph edges follow the modeled lanes.
- Six paired views and two matching exports verify the changes. The Square Track and University Street controls reproduce byte for byte. Desktop and phone production previews match all 610 exterior mesh IDs, load 366 resources per profile and clear seven northwest surface probes. The build, formatting, 197 unit tests, 11 focused browser tests and 489 archive checks pass. This refinement is part of the November 27 outdoor L2 release.

## 2026-11-27 - Release Pioneer Cemetery east and south perimeter

- Register the open grass bank beside University Street, the eastern Rankin Lane verge and the southeast retaining return. Add 1,839.82 m² of grass, four low shrubs, 16 exposed plot curb groups, 22 anonymous marker forms and a 13.05 m stepped wall. The aerials establish the visible traces. Wall dimensions, stone profiles and planting shapes use estimates. The short wall is visual geometry. [Cemetery perimeter review](docs/pioneer-cemetery-landscape-review-2026-11-26.md#university-street-and-rankin-lane-perimeter).
- Correct the Southgate west sidewalk and shift two University Street route points onto the revised paving. The cemetery keeps every previous triangle, and the University Street geometry and Hayward midblock and East 15th control exports reproduce byte for byte. The cemetery, Square Track and University Street revisions reproduce on repeat export. [Southgate review](docs/hayward-square-track-review-2026-11-27.md#southgate-west-approach-at-pioneer-cemetery).
- Desktop and phone production previews each match all 610 exterior IDs with geometry and load 366 tracked resources. The measured routes include 113.62 m to Memorial Square and 409.09 m from Southgate to Agate. Seven paired views, 15 wall-cap probes, the production build, formatting, 197 unit tests, 11 focused browser tests, 489 asset archive checks and viewer hashes pass. This revision is part of the November 27 outdoor L2 release.

## 2026-11-27 - Release Hayward midblock and East 15th landscape L2

- Publish the Hayward south passage, Turf Fields 1 and 2, the Jane Sanders flag walk and the SRC east walkway. Connect the latter to East 15th, rebuild field markings and fencing, and suppress ten inferred trees across the two fields and their frontages. The divider stair still needs a close view to confirm tread and rail dimensions. [Hayward review](docs/hayward-midblock-review-2026-11-27.md).
- Publish East 15th and Powell Plaza from University Street to Agate Street. The western crossings and eastern planted promenade connect the stadium entrances, SRC and Agate. The package adds 54 route edges, 62 recorded trees and representative plaza furniture, planting and gate details. [East 15th review](docs/east-fifteenth-hayward-review-2026-11-27.md).
- Both packages reproduced byte for byte. Desktop and phone production previews each matched geometry to all 610 exterior IDs and loaded 366 tracked resources. Both returned a 373.06 m University Street–Agate route. The build, formatting, 197 unit tests, 11 focused browser tests, 489 archive checks and viewer pins passed. Publication targets the Pages workflow on main. [Deployment history](https://github.com/williamQ96/open-campus-uo/actions/workflows/pages.yml).

## 2026-11-27 - East 15th and Powell Plaza (local)

- Connect University Street, Straub, Onyx, the SRC frontage and Agate. Restore the western asphalt and paired-line crossings, then the planted paver promenade east of Onyx. Use 62 campus-inventory trees, staggered planting beds, eight benches and nine lamps. [Site review](docs/east-fifteenth-hayward-review-2026-11-27.md).
- Register Powell Plaza's three tall flagpoles, curved stepped base, three information boards and 47.19 m of entrance fencing. The campus plan, dated aerials and photographs establish the arrangement. Material colors, flag fabric, furniture dimensions and plant shapes use estimates.
- Add 54 navigation edges across eight branches. The package is local on top of Pages revision `4945461`.

## 2026-11-27 - Turf Field 1 and the SRC east walkway (local)

- Extend the Hayward midblock package north. Add 5,515.37 m² of Field 1 turf, two goals, soccer and multi-use markings, 70.43 m of north fence, two benches, three lights and three planting strips. Remove three inferred trees from the open field. The event map identifies the divider's stadium-side stair. Its tread and railing dimensions remain unverified. [Site review](docs/hayward-midblock-review-2026-11-27.md#turf-field-1-and-the-student-recreation-center-approach).
- Extend the Field 2 west walkway to East 15th and tie it to the existing SRC east approach. Add 1,378.25 m² of paving and 18 navigation edges over the preceding local package. Production desktop and phone each match all 610 exterior IDs to loaded geometry and load 364 resources. Both sample profiles follow 362.60 m from East 15th to the East 18th sidewalk and 171.51 m from the SRC approach to the south passage.
- Two exports match byte for byte. Six matched views cover the field, divider, approaches and planting. Build, formatting, 197 unit tests, 11 focused browser tests, 487 asset archive checks and viewer pins pass. The package is local on top of Pages revision `4945461`.

## 2026-11-27 - Hayward south passage, Field 2 and the Jane Sanders flag walk (local)

- Register the east–west corridor from Howe Field plaza to the existing Agate crossing. Add 1,245.65 m² of paving, eight stair treads, two handrails, five planted strips, 70.95 m of fencing and 22 representative flagpoles along the Jane Sanders approach to East 18th. The dimensions, stair rise and flag fabric use estimates. The route documents normal campus circulation and event access follows venue rules. [Site review](docs/hayward-midblock-review-2026-11-27.md).
- Rebuild Field 2 with 5,894.19 m² of artificial turf, white and amber markings, the divider and the southern goal. Fit a plane to the archived ground heights and suppress seven inferred trees in the field or on its frontage.
- Two independent exports match byte for byte. Seven paired views show the corridor and field. Desktop and phone production previews each loaded all 610 exterior mesh IDs and 364 tracked resources. Both registered 56 waypoints and followed a 386.99 m route along the passage. Eight stair treads and four turf probes match the modeled elevations. Formatting, production build, 197 unit tests, 11 focused browser tests and all 487 asset archive checks and viewer pins pass. The package is local on top of Pages revision `4945461`.

## 2026-11-27 - Release Agate south, Hayward outdoor fields and University Street

- Publish four L2 packages from East 15th to East 18th. Agate Street gains both sidewalks and the Hayward and Knight Law approaches. Turf Field 4 and the throwing ground gain field markings, fences and a public frontage. The Hayward square track, Turf Field 3 and six tennis courts connect via the East 18th sidewalk and the Southgate brick crossing. [Agate Street review](docs/agate-fifteenth-eighteenth-review-2026-11-27.md) · [Practice fields review](docs/hayward-practice-fields-review-2026-11-27.md) · [Square track and Southgate review](docs/hayward-square-track-review-2026-11-27.md).
- Rebuild University Street through Southgate with both sidewalks, two paired-line crossings, eight fixtures, 24 inventoried trees and 76 route edges. The west sidewalk connects Dorris stair and Rankin Lane and the east sidewalk connects the Jane Sanders and Howe Field approach. Shift the west route around a lamp so it clears the browser's 0.5 m routing margin. Parking paint, tree crowns and small fixture dimensions use estimates. [University Street review](docs/university-south-axis-review-2026-11-27.md).
- The four packages add 217 navigation edges. The University Street export reproduces byte for byte. Desktop and phone production previews each match all 610 exterior IDs with geometry and load 362 app and scene resources. The west and east sidewalk routes measure 340.81 m and 341.01 m between the sampled endpoints. The build, formatting, 197 unit tests, 12 focused browser tests, 485 asset archive checks and viewer output hashes pass. This release targets GitHub Pages from main. [Deployment history](https://github.com/williamQ96/open-campus-uo/actions/workflows/pages.yml).

## 2026-11-27 - Hayward square track, Turf Field 3 and Southgate (local)

- Rebuild the four-lane loop, the two numbered eight-lane straights, Turf Field 3 and six outdoor tennis courts. Add two goals, six tennis nets, windscreens, tiered bench rows and field lights. Clear eight inferred trees from the sports surfaces. Grade, equipment dimensions and parts of the paint use estimates. [Square track and Southgate review](docs/hayward-square-track-review-2026-11-27.md).
- Extend the East 18th north sidewalk past Jane Sanders Stadium to University Street. Add the brick crossing, the two Southgate lamp columns and a short north sidewalk branch. Register 36 route edges. Desktop and phone loaded all 610 exterior IDs with geometry and 360 resources each. Both returned the same 409.09 m route through the two crossings and along the sidewalk.
- Two exports match byte for byte and the Turf Field 4 control reproduces. Seven before-and-after views, 1,386 mesh grade probes, eleven surface and five collision probes, 197 unit tests, ten focused browser cases, the build, formatting and 483 asset archive checks pass. The new package is local on top of Pages revision `e193eda`.

## 2026-11-27 - Turf Field 4 and Hayward Field practice frontage (local)

- Model the 5,126.94 m² synthetic field with soccer and multi-use lines, goals, the adjacent lawn and throwing pad, and its visible net cage. Add steel pickets, a closed braced gate, 24 exterior net uprights, low plantings and 69 representative flagpoles. Clear nine inferred background trees from the open ground and fence strips. Flag fabric, net height, detailed field equipment and grade use estimates. [Practice field review](docs/hayward-practice-fields-review-2026-11-27.md).
- Extend the East 18th public sidewalk west along the flags using 19 new route edges. Desktop and phone load all 610 exterior meshes and 358 app and scene resources. Both follow the 247.95 m route from the east side of Agate, clearing the closed gate by 2.59 m. Seven paving, five collision and 888 field mesh probes pass.
- Two independent exports and the preceding Agate control match byte for byte. Seven paired views check the turf, fences, gate and sidewalk. Build, formatting, 197 unit tests, 14 related browser cases, 481 archived asset checks and viewer pins pass. The practice package and the Agate south extension are local on top of Pages revision `e193eda`.

## 2026-11-27 - Agate Street from East 15th to East 18th (local)

- Rebuild the road, both sidewalks, the Knight Law and Hayward approaches, the two East 17th crosswalks and the north crosswalk at East 18th. Add 12 roadside fixtures, 37 representative flagpoles and 60 trees from the university inventory. Curb elevations, flag colors and planting dimensions use estimates. [Agate Street south review](docs/agate-fifteenth-eighteenth-review-2026-11-27.md).
- Add 86 navigation edges. Both production viewports loaded all 610 exterior IDs with triangle geometry and confirmed 83 waypoints. The same three crossing routes measure 27.25 m, 27.77 m and 25.95 m. Eight paving samples clear collision and four fixture probes are solid.
- Repeat exports match byte for byte. Seven paired views check the East 15th seam, stadium and law frontages, the flag walk and both southern junctions. The build, formatting, 197 unit tests, seven browser cases, 479 archive checks and viewer pins passed. The refinement is local on top of Pages revision `e193eda`.

## 2026-11-27 - Release Rankin Lane, Great Lawn and Agate Street landscape L2

- Extend the Pioneer Cemetery scene along Rankin Lane. Add 322.94 m² of sidewalk, six plot curb groups, ten anonymous stone forms, three broadleaf trees and 27 navigation edges. The fifth Charles Lawson rose uses an estimated position inside block 597. Five paired views cover the new frontage, and two independent exports match byte for byte. [Rankin Lane review](docs/pioneer-cemetery-landscape-review-2026-11-26.md#rankin-lane-southern-fringe-and-block-597).
- Include the Great Lawn black oak court and west paths and the Agate Street paving, staggered crossing, signs and refuge from East 13th to East 15th. The three sites together add 119 navigation edges. Plant sizes, small fixtures and some elevations use photo-based estimates. [Great Lawn review](docs/hamilton-great-lawn-duck-dunes-2026-11-26.md#great-lawn-black-oak-court-and-western-routes) · [Agate Street review](docs/agate-thirteenth-fifteenth-review-2026-11-27.md).
- Desktop and phone production previews each matched triangle geometry to all 610 L2 exterior IDs and loaded 354 scene and app resources. Both found the 304.87 m cemetery route to Rankin Lane and the same 25.21 m crossing at Agate Street. The build, formatting, 197 unit tests, seven related browser tests, 477 archive checks and viewer pins passed. The release targets the Pages workflow on main. [Deployment history](https://github.com/williamQ96/open-campus-uo/actions/workflows/pages.yml).

## 2026-11-27 - Agate Street from East 13th to East 15th (local)

- Register 3,255.50 m² of road, 1,975.80 m² of sidewalks, two offset midblock crossing segments, the median refuge and the Powell Plaza approach. Model four chain runs, four sign assemblies, bike-lane paint, 10 crossing line segments and eight inventory trees. Curb and sign dimensions and low planting use estimates. [Agate Street review](docs/agate-thirteenth-fifteenth-review-2026-11-27.md).
- Add seven path branches with 67 navigation edges. They connect the two sidewalks, the offset refuge and the existing Great Lawn approach. Both desktop and phone production sessions loaded all 610 exterior IDs with mesh geometry and returned the same 25.21 m midpoint crossing and 38.03 m west-side route to the oak court.
- Two Agate exports and the previous East 13th control match byte for byte. Six paired views, the production build, formatting, 197 unit tests, seven related browser cases, 477 archive checks and 420 viewer pins passed. The package is local alongside Great Lawn on top of Pages revision `0502056`.

## 2026-11-27 - Great Lawn black oak court and west paths (local)

- Reconstruct the photographed black oak, its paired stakes, the open concrete seat with tapered ends, the gravel court and the globe lamp. Add two mulched beds with grass tufts and low shrubs. The southwest placement, elevations and planting dimensions use photo-based estimates. [Great Lawn review](docs/hamilton-great-lawn-duck-dunes-2026-11-26.md#great-lawn-black-oak-court-and-western-routes).
- Connect Agate Street to the court opening, south promenade and western ring using 25 graph edges. The attached paths use the preceding Hamilton paving and add 6.56 m² at their joins. The original Hamilton GLB and descriptor reproduce byte for byte.
- Two Great Lawn exports match. Four paired production views show the seat, opening and approach. Desktop and phone both load all 610 exterior IDs with mesh geometry and find the same 21.75 m oak court route. Four paved samples are passable and four wall, lamp and trunk samples are solid. Build, formatting, 197 unit tests, seven related browser cases, 475 archive checks and 418 viewer pins passed. The overlay is local on top of Pages revision `0502056`.

## 2026-11-27 - Release East 13th Avenue landscape L2

- Publish the three East 13th Avenue segments from Kincaid to Columbia, with the west gateway, Lillis apron, Heart of Campus paving, EMU turnaround and bicycle shelters, Agate crossing markings and the Duck Dunes approaches. Together the three packages add 180 pedestrian graph edges. [West gateway](docs/east-thirteenth-west-gateway-review-2026-11-27.md) · [Central corridor](docs/east-thirteenth-central-review-2026-11-27.md) · [East corridor](docs/east-thirteenth-east-review-2026-11-27.md).
- Register the eastern road edge, ramps, eleven beds and eight trees against dated aerials and photographs. Draping the eastern surfaces over the existing Ford/Arena grade correction keeps the Columbia approach above terrain. Curb details, shelter dimensions and parts of the 2026 verge use estimates.
- Repeat east exports match byte for byte. Both production preview viewports loaded actual triangle geometry for every one of the 610 active exterior IDs. They checked 350 scene and app resources each and found the same 918.72 m Kincaid–Columbia route and 13.39 m Duck Dunes gate route. The build, format check, 197 unit tests, 473 asset archive entries and 416 viewer pins passed. GitHub Pages builds this release from main. [Deployment history](https://github.com/williamQ96/open-campus-uo/actions/workflows/pages.yml).

## 2026-11-27 - East 13th Avenue from Lillis to University Street (local)

- Register the central corridor with three Lane County aerials. Rebuild the asphalt, both sidewalks, Fenton and Allen crossings, curb openings and bicycle paint. Add the Heart of Campus paver grid, two covered bicycle structures, the north shelter and six bollards. The shelter profiles, curb elevations and rack count are estimates. [Central corridor review](docs/east-thirteenth-central-review-2026-11-27.md).
- Add seven planters and six registered trees and remove one procedural stem in the Lawrence approach. The six path branches add 43 edges. The north branch stops west of the Friendly frontage and the east–west branch follows the south sidewalk. Temporary construction fencing and trailer geometry remain pending exact registration. [Friendly Hall closure update](https://news.uoregon.edu/content/get-update-construction-activity-around-university-0).
- Independent exports match. Six paired views inspect the Lillis join, shelters, Fenton crossing, south sidewalk and plaza. Separate desktop and phone production sessions load meshes for all 610 exterior IDs and return the same 246.63 m south-side route. The production build, formatting, 197 unit tests, nine related browser cases, 471 archive checks and 414 viewer pins pass. Both 13th Avenue packages remain local on top of Pages revision `854a927`.

## 2026-11-27 - East 13th Avenue west gateway and Lillis Plaza (local)

- Register the Kincaid curb returns, asphalt, two striped crossings and one parallel-line crossing against three county aerials and summer 2024 street views. Add the two brick pylons, iron wings, eight bollards, information board and stop sign. The six walk branches add 40 route edges with a clear central gate opening. [West gateway and Lillis Plaza review](docs/east-thirteenth-west-gateway-review-2026-11-27.md).
- Add three planters and five registered trees along the corridor. Represent the installed Thinker Duck’s rounded pedestal, pad and plaque faces. Paving details, the gateway dimensions and tree crowns use estimates. The bronze sculpture awaits a reusable source. [Installation evidence](https://news.uoregon.edu/year-review-2024).
- Both independent exports reproduce. Five paired production views cover the crossings, signs and plaza. Both browser profiles loaded all 610 expected exterior mesh IDs and returned the same three gateway-to-plaza routes. The production build, format check, 197 unit tests, five focused browser tests, 469 archive checks and 412 viewer pins passed. The package remains local on top of Pages revision `854a927`.

## 2026-11-27 - Release Dads’ Gates, Normal Gate and Pioneer Cemetery details

- Publish the six open Dads’ Gates leaves and the grass, retaining edges, trees and approaches from East 11th Avenue through the southern axis to Lillis. Model the relocated Normal Gate arbor and green support from the UO site map and restoration photo. The north alignment is corrected against three post-renovation aerials, giving 65 route edges across the combined site. Ironwork details, arbor placement and planting dimensions are approximate. [Dads’ Gates review](docs/dads-gates-landscape-review-2026-11-27.md) · [Normal Gate and south axis review](docs/normal-gate-axis-landscape-review-2026-11-27.md).
- Include four representative Charles Lawson rose locations, one curb group and three aerially matched markers south of the GAR monument. The published plat reproduction crops the remaining rose block 597. [Cemetery review](docs/pioneer-cemetery-landscape-review-2026-11-26.md#charles-lawson-roses-and-the-plot-south-of-the-gar-monument).
- Independent exports matched. Desktop and phone production previews matched geometry for all 610 committed exterior IDs, and the southern route to Lillis measured 174.87 m. The build, formatting, 197 unit tests, eight browser cases, 467 archived asset checks and 410 viewer hash checks passed. This release uses the GitHub Pages workflow on main. [Deployment history](https://github.com/williamQ96/open-campus-uo/actions/workflows/pages.yml).

## 2026-11-27 - Dads’ Gates ironwork and North Campus approach (local)

- Model the six open wrought-iron leaves, curved fence wings, paired lantern pylons, bronze medallion forms and two pedestrian headers. Add the curved pullout, the theater approach, four planted areas and four registered trees. Suppress an approximate tree in the west walk. Outer fence span, iron ornament, medallion faces and plant dimensions are estimates. [Dads’ Gates review](docs/dads-gates-landscape-review-2026-11-27.md).
- The export includes 807.11 m² of asphalt, 304.96 m² of concrete and 32 navigation edges. Independent exports match. Six paired views, foliage and paving probes, and desktop and phone production previews cover all three openings with 610 exterior models simultaneously loaded. The build, formatting, 197 unit tests, 467 archived assets and 410 viewer pins passed. The package is local on top of Pages commit `bcb962f`.

## 2026-11-27 - Pioneer Cemetery Charles Lawson roses and south plot trace (local)

- Tie the historic numbered plat to the modern path grid and add representative spring-flowering Charles Lawson shrubs within blocks 267, 331, 467 and 507. Record block 597 for follow-up because the published plat reproduction trims the southern fringe. [Cemetery review](docs/pioneer-cemetery-landscape-review-2026-11-26.md#charles-lawson-roses-and-the-plot-south-of-the-gar-monument).
- Trace one open curb group south of the GAR monument and add three unnamed stone forms from repeat aerial features. The cemetery now has 16 curb groups and 26 matched stone forms. The model uses estimated planting positions and dimensions.
- Both independent exports match. Prior detail triangles and the five other cemetery meshes match the published package. Desktop and phone loaded the four new plant locations and all 610 inventory IDs and returned the 113.62 m cemetery route. Formatting, 197 unit tests, production build, 465 archived assets and 408 viewer hashes passed. Changes are local on top of Pages commit `bcb962f`.

## 2026-11-27 - Release the Heritage courtyard, Howe Field gate and historic site details

- Extend Hello Walk to the completed University Hall and Villard Hall courtyard with four path branches and 30 new navigation edges. Add hardscape, eight beds, four representative young trees, seating, lamps, the University Hall sign and the Villard south stair and ramp. Remove two approximate background-tree placements intersecting the new paving. The modeled grades, dimensions and plant species are estimates. [Heritage courtyard review](docs/heritage-courtyard-landscape-review-2026-11-27.md).
- Include the previously verified Howe Field memorial entrance, Fenton commemorative bubbler and fountain, southern segment of Hello Walk, and Pioneer Cemetery Smith Vault and adjacent plot curbs. The release scope follows the [landscape inventory](docs/landscape-l2-inventory.md).
- Both courtyard exports match byte for byte. Five fixed-camera comparisons and the desktop and phone production previews check the new path branches, sign, stair and rails. Each preview loads actual geometry for the same 610 exterior IDs in the inventory. Separately, formatting, 197 unit tests, production build, 465 archived asset checks and 408 viewer pins passed. The publication target is the GitHub Pages workflow on main. [Deployment history](https://github.com/williamQ96/open-campus-uo/actions/workflows/pages.yml).

## 2026-11-27 - Howe Field memorial entrance and Class of 1920 bubbler (local)

- Restored the three concrete wall portions, two fixed iron leaves, grilled ticket opening, shelf and bronze tablet at Howe Field. Added 731.96 m² of paving, 161.00 m² of asphalt, six planting pockets and the oval filtration planter. Wall thicknesses, plaques, planting and dimensions are estimates. [Howe Field landscape review](docs/howe-field-gates-landscape-review-2026-11-27.md).
- Modeled Fenton’s 1920 gift as a fluted pedestal with four curved arms, bowls and steel nozzles. The site plan and photographs guide the position, proportions and finish. The existing Fenton exterior and Hello Walk geometry match their earlier export. [Fenton bubbler review](docs/fenton-exterior-review-2026-11-24.md#class-of-1920-drinking-bubbler).
- Both independent exports match. Five paired views and nine browser checks cover the gate openings, pavement, filtration planter, bubbler, Fenton entrance behavior and damaged-bundle recovery. The plaza adds five graph edges. Desktop and phone production previews load all 610 modeled IDs and return the same 49.36 m University Street-to-plaza route. Formatting, build, 197 unit tests, 465 archived assets and 408 viewer hashes passed. The update is local on top of Pages commit `63263a9`.

## 2026-11-27 - Smith Vault, Class of 1913 Fountain and Hello Walk (local)

- Modeled the Cemetery Association’s Smith Vault with its hipped plaster cap and a plaque. Registered two visible plot curb groups near Cherry Avenue. The vault height and plaque face are estimates. The existing cemetery paving, stairs, canopy, support and kiosk geometry match the published assets. [Cemetery review](docs/pioneer-cemetery-landscape-review-2026-11-26.md#smith-vault-and-adjacent-plot-edges).
- Rebuilt the stepped fountain basin and four-footed bowl north of Fenton Hall. Added 242.80 m² of Hello Walk paving and 17 route edges from E 13th Avenue to the bend south of University Hall. The tree-screened links and fountain elevations are estimates. The original Fenton building geometry matches the published asset. [Fenton landscape review](docs/fenton-exterior-review-2026-11-24.md#class-of-1913-fountain-and-hello-walk).
- Both sets of independent exports matched. Three paired views, 10 browser cases, 197 unit tests, formatting, production build, 463 archive checks and 406 viewer hashes passed. Desktop and phone each loaded the 610 exterior IDs and their geometry, and returned the same 105.19 m Hello Walk route. This work remains local. Pages remains at `63263a9`.

## 2026-11-27 - Release expanded outdoor L2 landscapes

- Release the Pioneer Cemetery inner grounds and Memorial Square kiosk, Gerlinger Field Green, Women’s Memorial Quad, Gerlinger Entrance Green and Straub Hall Green as the default outdoor scene. The release retains the 610 active building and facility exterior IDs, 457 entrances and 139 corridor records. [Landscape coverage](docs/landscape-l2-inventory.md).
- Before pushing, formatting, 197 unit tests, the production build and 463 archived asset checks passed. Publication uses the GitHub Pages workflow on main. [Deployment history](https://github.com/williamQ96/open-campus-uo/actions/workflows/pages.yml).

## 2026-11-27 - Central campus greens and Memorial Square kiosk (local verification)

- Registered 26 paths, the Gerlinger horseshoe, the University Street crossing, terrace wall and stairs, seven benches, bicycle rack and art platform. Added 30 trees at registry anchors and removed 54 conflicting procedural trees and four shrubs. Stair and furnishing dimensions are estimated. The Straub sculpture site uses its surveyed platform and an interpretive plate. [Central campus greens review](docs/central-campus-greens-review-2026-11-27.md).
- Added the photographed timber kiosk and adjacent green sign at Pioneer Cemetery. The board layout and dimensions are estimated. Collision checks confirm both board footprints and the open approach. [Memorial Square kiosk](docs/pioneer-cemetery-landscape-review-2026-11-26.md#memorial-square-kiosk-and-sign).
- The two exports match. The new paths add 63 edges and reduce the tested Quad-to-Straub route from 310.76 m to 248.58 m. The production desktop and phone checks each load geometry for all 610 model IDs and retain 457 entrances and 139 corridor records. The build, 197 unit tests, 15 related browser cases, 463 archive checks and 406 viewer pin checks passed. The new geometry is local on top of Pages commit `bb23e9b`. [Landscape coverage](docs/landscape-l2-inventory.md).

## 2026-11-27 - Gerlinger Field Green and Pioneer Cemetery inner grounds (local)

- Rebuilt the open Gerlinger lawn, six walks, the Annex apron and concrete stair, about 39 m of low walls, parking sign and three planting areas. Registered ten edge trees and removed 42 procedural pilot trees and 12 shrubs that conflicted with the open field and paths. The stair has 15 estimated treads. [Gerlinger Field Green review](docs/gerlinger-field-green-review-2026-11-26.md).
- Registered four visible grass alleys, 13 plot curb groups, a maintenance building and an open-sided roof shelter within Pioneer Cemetery. Removed one procedural tree intersecting the shelter. The existing route to Memorial Square remains 113.61 m. [Pioneer Cemetery review](docs/pioneer-cemetery-landscape-review-2026-11-26.md#november-27-inner-plots-and-support-structures).
- Both packages reproduce byte for byte. Six paired views and 19 related browser cases passed, including retained planting and corrupt-package fallbacks. The local desktop and phone previews each rendered actual geometry for all 610 active IDs and kept 457 entrances. The build, 197 unit tests, 461 archive checks and 404 viewer hash checks passed. Changes remain local on top of the Pages release `bb23e9b`. [Landscape coverage](docs/landscape-l2-inventory.md).

## 2026-11-26 - Publish the first Pioneer Cemetery landscape package

- Registered eight gravel ways, the eleven-step University Street entry, East 18th retaining walls, the cemetery sign, the GAR monument, 23 representative stone markers, six heritage rose clusters and 121 estimated tree crowns. Fifteen conflicting procedural trees are suppressed in the default scene. [Site and source review](docs/pioneer-cemetery-landscape-review-2026-11-26.md).
- Both exports are byte-identical. Five paired views, a 113.61 m route and the desktop and phone standing-height and collision checks passed. Failed asset verification restores the previous site and tree ranges. The production build, 197 unit tests, eight related browser cases and 459 archive checks passed. Both device inventories contain the same 610 selectable exteriors.
- Release through the GitHub Pages workflow on main. The site audit records the remaining cemetery details and other landscapes by feature. [Deployment history](https://github.com/williamQ96/open-campus-uo/actions/workflows/pages.yml) · [Landscape coverage](docs/landscape-l2-inventory.md).

## 2026-11-26 - Publish the completed outdoor L2 scene

- Package the completed outdoor scene for the default GitHub Pages explorer. The release includes 610 active L2 building and freestanding-facility exteriors, 15 L2 outdoor asset groups, and 54 historical mappings. [Exterior inventory](docs/asset-refinement-inventory.md).
- Before publication, the desktop and phone production builds each matched all 610 active IDs to the inventory. The production build, 197 unit tests, 11 related browser tests and 457 archived asset checks passed.
- Publication uses the GitHub Pages workflow on main. The public checkpoint at preparation was c3dc42c. [Deployment history](https://github.com/williamQ96/open-campus-uo/actions/workflows/pages.yml).

## 2026-11-26 - Final neighborhood exteriors and Patterson YMCA grounds (local)

- Rebuilt Alpha Omega House, Fire Station 13, 2200–2210 Birch Lane, 1615 Fairmount Boulevard and 2288 Birch Lane. The 634–640 East 16th Alley model gained a photographed upper gallery and stair. The demolished Patterson YMCA range now exposes the traced open ground and surviving pavement. Roof edges, stair sizes and screened openings are estimates. [Final exterior review](docs/neighborhood-exterior-closeout-2026-11-26.md).
- Thirteen paired views, 3,542 roof coverage rays, 1,930 ground probes, 3,037 paired height cells and a 7,710-edge route graph support the review. Five source ranges totalling 1,974 triangles were removed, with 127 other ranges retained in the four inspected batches. The production build, formatting, 197 unit tests, 11 existing browser cases, three injected fallback cases and 457 archive file checks pass. The 26-point route reaches Alpha Omega House.
- The desktop and phone builds each expose the exact 610 active L2 exterior IDs. All 15 outdoor asset groups remain verified at L2. The ledger has zero active L1 exteriors and 54 historical map entries. The complete local work is pending publication. The public checkpoint remains c3dc42c.

## 2026-11-26 - Franklin Boulevard and riverfront parking (local)

- Refined 959 Franklin, Hayward Inn’s Franklin building and two Best Western New Oregon exteriors. The tower keeps separate pool and spa surfaces, the hotel keeps partly open parking, and the motel keeps a courtyard and covered drive. Retired two exposed parking areas from the building inventory and modeled their paving. Roof elevations, facade bays and markings are estimates. [Site review](docs/franklin-riverfront-closeout-2026-11-26.md).
- Ten paired views, 44 preserved batch peers and exact removal of 2,276 source triangles passed. Desktop and phone confirmed four solid probes and five clear areas. Both entrance routes and both failure rollbacks passed. The production build, formatting, 197 unit tests, seven browser cases, repeatable exports and 455 asset archive checks passed.
- The local ledger has 604 L2 exteriors, six active L1 exteriors, 53 historical mappings and 15 L2 outdoor groups. The viewer has 610 selectable sites and 461 entrance records. The public checkpoint remains c3dc42c.

## 2026-11-26 - West Alder, Kincaid and East 16th–18th exteriors (local)

- Twenty exteriors replace eleven source ranges. Grace Lutheran Church keeps its west porch and L-shaped interior court. The western groups include four independent Alder roofs, Camelot's northern opening and long slot, the Talisman court and two roof wells at The Arcade. Both fragments at 616 East 16th stay inside the study boundary. [Western review](docs/west-alder-kincaid-exterior-review-2026-11-26.md).
- All 17,588 inboard roof rays hit. 35 of 40 median errors decrease across 11,912 paired cells. Twenty-six paired cameras and exact index comparisons preserve 96 neighboring ranges. The 7,710-edge screen finds 3.309 m minimum separation. Desktop and phone each verify 20 selections, seven additional searches, 34 collision probes and 36 clear approach samples. All nine authored entries route from Knight Library. Both injected asset and source-anchor failures restore the eleven original ranges.
- Production build, formatting, 197 unit tests, seven browser cases, byte-identical exports, 451 archived assets and 394 viewer pins pass. The viewer has 615 selectable sites and 468 entrances. The inventory has 599 L2 exteriors, 16 active L1 exteriors, 46 historical mappings and 15 L2 outdoor groups. The public release remains c3dc42c.

## 2026-11-26 - Riverfront Parkway, thermal tank and Knight Library lawn (local)

- Rebuilt the 1996 Riverfront Parkway railroad crossing as four spans over three piers, with framed railings, continuously draped road and sidewalks, and the original low route beneath. Added the independent sage-green thermal storage tank and retired three legacy ranges. The hillside lawn west of Knight Library exposes its existing surface and path again. [Infrastructure review](docs/riverfront-plant-infrastructure-exterior-review-2026-11-26.md).
- The two exports are byte identical. Exact range comparisons remove 966 source triangles and preserve 1 neighboring batch members. The exporter checks 7,710 graph edges and finds 2.154 m minimum horizontal clearance to the new solid footprints. Six road and three pier collision probes, a 3-point pin-to-pin route through the underpass, and six paired views pass. Desktop and phone can select the tank. A corrupt GLB and shifted final source anchor both restore the three prior records.
- Build, formatting, 197 unit cases, seven focused browser cases, 449 archived assets and 392 viewer hashes pass. The local scene has 606 selectable sites and 470 entrance records. The ledger has 579 L2 exteriors, 27 active L1 exteriors, 44 historical mappings and 15 L2 outdoor groups. The public checkpoint remains c3dc42c.

## 2026-11-26 - Villard, Orchard and Walnut exteriors (local)

- Rebuilt seven old building ranges as ten addressable exteriors. Courtside and Skybox each keep two open courts. Ground-level space remains open in the Courtside parking bay, the 1530 Orchard Alley carport and the 1365 Villard canopy. Removed two false building ranges over the arena forecourt and Walnut parking and modeled the area as paving within ENV-05. [East neighborhood review](docs/villard-orchard-walnut-exterior-review-2026-11-26.md).
- All 9,454 eligible roof rays hit. In the 4,100 paired samples, 16 of 20 dataset medians improve. The four increases relate to the simple roof profiles at 1545 Villard and 1576 Walnut. Twenty-two paired views and index checks confirm 57 neighboring source ranges are retained. All 7,710 route edges pass. Desktop and phone verify ten selections, eight address lookups, 22 collision probes and 40 approach probes each. All ten entries route from Knight Library. A damaged GLB or shifted source anchor restores nine original ranges.
- Formatting, 197 unit cases, seven focused browser cases, repeat export, production build, 447 archived assets and 390 viewer hashes pass. The local viewer shows 608 selectable buildings and 473 entrances. The ledger has 578 L2 building exteriors, 30 active L1 exteriors, 41 historical mappings and 15 L2 outdoor groups. The public checkpoint remains c3dc42c.

## 2026-11-26 - South University and East 20th–21st exteriors (local)

- Rebuilt eight source ranges as thirteen addressable buildings. The completed crosswalk has fourteen City records and thirteen distinct outlines, including the duplicate 2090 Hilyard roof. Five sites gained independent IDs and their gaps remain open. The Kincaid cottage keeps its covered recess and two posts. [South neighborhood review](docs/south-university-east-twentieth-exterior-review-2026-11-26.md).
- The roof checks hit all 3,478 eligible rays. Across 2,860 paired observations, 24 of 26 errors decrease. Eighteen paired cameras and index checks preserve 47 neighbors, and 7,710 route edges pass. Desktop and phone verify thirteen selections, four address lookups, 21 collision probes and 48 approach probes each. All twelve gates route from Knight Library. Corrupt GLB and shifted source-anchor cases restore the eight original ranges.
- Formatting, 197 unit tests, seven focused browser cases, repeat export, production build, ledger validation, 445 archived assets and 388 viewer hashes pass. The local viewer has 607 selectable buildings and 472 entrance records. The ledger has 568 L2 building exteriors, 39 active L1 exteriors, 39 historical mappings, and 15 L2 outdoor groups. This checkpoint stays local. The public deployment remains c3dc42c.

## 2026-11-26 - Patterson, Hilyard and East 11th exteriors (local)

- Rebuilt seven exteriors, retaining six source IDs. The new Sigma Phi Epsilon house at 967 Patterson uses a separate ID, a recessed west entry and an open roof terrace. Retained the old 967 range as evidence of the demolished buildings. The new envelope follows the chapter’s GMA concept at the confirmed address. Final materials and dimensions still need survey. [Exterior review](docs/patterson-hilyard-exterior-review-2026-11-26.md).
- Two grids provide 5,300 roof hits and 3,264 paired samples, with six of 12 median errors decreasing. Fifteen camera pairs preserve 31 neighboring source ranges. All 7,710 existing route edges clear the exterior footprints. Desktop and phone verify seven selections, five address variants, ten collision probes and twenty clear approach probes per device. Four gates route from campus. The 1009 Patterson approach connects locally to an alley that is disconnected from the wider network. Bad mesh data or a moved range anchor restores all seven original source ranges.
- Formatting, 197 unit tests, seven focused browser cases, production build, repeat export, inventory, 443 archived assets and 386 viewer hashes pass. The local ledger has 555 L2 building exteriors, 47 active L1 exteriors, 39 historical mappings and 15 L2 outdoor groups. This package is local and uncommitted. The published checkpoint remains c3dc42c.

## 2026-11-26 - Northeast residences and Walnut Path bridge (local)

- Rebuilt 18 Bardell, Buckingham, Chevy Chase and Merewether residences under their existing scene IDs. Joined 3370 Bardell’s roof wings and retained the open rear yard. Kept 592 Merewether’s wing beyond the eastern terrain limit. Its estimated east-facing gate is outside the walking boundary. [Residential and bridge review](docs/bardell-buckingham-and-walnut-path-review-2026-11-26.md).
- Replaced the obsolete Canoe Canal building mesh with the Walnut Path bridge, railings and approach ramps. The City shared-use path contributes 48 new route edges. All 48 pass current collision checks, and the router covers about 235.57 m across the bridge in both directions. Sixteen rail probes block movement, and twelve deck or ramp probes stand above the terrain. Bridge dimensions and ramp transitions remain estimates.
- Both builds reproduce their exported bytes. Across 22 matched house views, seven source neighbors are preserved. All 10,522 eligible roof rays hit, and 26 of 36 median errors decrease across 7,362 paired samples. Desktop and phone verify 18 named selections and 28 clear approach probes each. Damaged house or bridge meshes and a displaced bridge path anchor restore each relevant prior site. Formatting, 197 unit tests, seven focused browser cases, production build, inventory checks, 441 archive receipts and 384 viewer hashes pass.
- The local inventory has 548 L2 exteriors, 54 active L1 exteriors, 38 historical mappings and 15 L2 outdoor groups. The viewer has 602 selectable buildings and 470 entrance records. Both packages are local and uncommitted. The deployed checkpoint remains c3dc42c.

## 2026-11-26 - Fourteen Alder and East 12th–14th exteriors (local)

- Rebuilt five source ranges as fourteen exteriors. Preserved five Alder storefronts, Patterson’s open court and low south terrace, independent Chapter at Eugene and Ellis towers, and three physically separate 751 East 14th roofs. The Ellis represents the permitted exterior during construction. Its court, rooftop elements and final finishes remain approximate. [Exterior review](docs/east-thirteenth-blocks-review-2026-11-26.md).
- All 3,219 eligible rays hit across twelve exteriors with usable lidar. Eleven of twelve medians fall across 1,738 pairs. The 751 street cottage median rises from 0.8193 to 0.8880 m. Nineteen matched views preserve 72 mesh neighbors and 7,710 route edges clear. Desktop and phone verify fourteen selections, seven aliases, nineteen collision samples, twelve approach probes and directions to three gates. Invalid GLB, anchor and missing neighbor cases restore the relevant original ranges.
- The local ledger has 530 L2 exteriors, 73 active L1 exteriors, 37 historical mappings and 15 outdoor groups at L2. The viewer has 603 selectable buildings and 481 approaches. Formatting, 197 unit tests, seven focused browser cases, repeat export, build, inventory, 437 archive files and 380 viewer hashes pass. The new package is local and uncommitted. The deployed checkpoint remains c3dc42c.

## 2026-11-26 - Twenty-four East 12th–15th exteriors (local)

- Rebuilt sixteen source ranges as 24 selectable exteriors. Preserved the Campus Court slots, the independent 766 East 15th through-drive, the 1360 Alder gap and the 640 and 745 East 15th and 812 East 14th courts. Retired the secondary Campus Court source as a historical ID. [Exterior review](docs/northwest-blocks-review-2026-11-26.md).
- All 11,010 in-footprint rays hit. Twenty-two medians fall across 9,212 paired DOGAMI cells. The 670 East 15th and 812 East 14th medians rise slightly. Thirty paired views preserve 53 neighboring batch members and 7,710 route edges pass. Desktop and phone select 24 buildings, resolve six aliases, pass 32 collision and four approach probes, and reach the 821 East 15th gate. Both invalid inputs restore sixteen older meshes and entrances.
- The local ledger has 516 L2 exteriors, 78 active L1 exteriors, 37 historical mappings and 15 outdoor groups at L2. The viewer has 594 selectable buildings and 483 approaches. Formatting, 197 unit tests, seven focused browser cases, repeat export, production build, inventory, 435 archive assets and 378 viewer hashes pass. The package is uncommitted. The deployed checkpoint remains c3dc42c.

## 2026-11-26 - Twenty-nine South Alder, Harris and Kincaid exteriors (local)

- Rebuilt seventeen sources as 29 selectable exteriors. Preserved the 1860 light court, the linked 1884 wings with an open stair slot and parking, the continuous 1875 Alder complex and the separate 960 and 980 East 19th buildings. [Exterior review](docs/southwest-exterior-review-2026-11-26.md).
- All 17,436 in-footprint rays hit. Fifty-seven of 58 paired medians improve across 14,670 cells. The 1944 Alder comparison increases on the 2013–15 raster. Thirty-seven matched views preserve 38 neighbors and 7,710 route edges pass. Desktop and phone select all 29, resolve five alternate addresses, pass 38 collision and twelve approach probes, and reach three estimated gates. Both invalid asset cases restore seventeen previous meshes and approaches.
- The local ledger has 492 L2 exteriors, 94 active L1 exteriors, 36 historical mappings and 15 outdoor groups at L2. The viewer has 586 selectable buildings and 498 approaches. Formatting, 197 unit tests, seven focused browser cases, repeat export, production build, inventory, 433 archived assets and 376 viewer hashes pass. The package is uncommitted. The deployed checkpoint remains c3dc42c.

## 2026-11-26 - Twenty-eight Hilyard and Alder exteriors (local)

- Rebuilt sixteen source ranges as 28 selectable exteriors. Preserved the Campus Quads galleries and covered drive, the Delta Gamma four-column portico and the 648 East 17th court and parking bay. Two East 15th Alley redevelopment roofs follow the 2025 orthophoto and current three-story facade evidence. [Exterior review](docs/hilyard-blocks-review-2026-11-26.md).
- All 15,290 in-footprint rays hit. Fifty-three of 56 paired medians fall across 12,204 cells. The older 768 / 770 profiles and the 2013–15 median at 715 East 16th account for the three increases. Thirty-five views preserve 91 neighbors, and 7,710 route edges pass. Desktop and phone select all 28, find four alternate addresses, pass 38 collision and twelve approach probes, and reach three gates. Both invalid asset cases restore sixteen source meshes and approaches.
- The local ledger has 463 L2 exteriors, 111 active L1 exteriors, 36 historical mappings and 15 L2 outdoor groups. The preview has 574 selectable buildings and 512 approaches. Formatting, 197 unit tests, seven focused browser cases, repeat export, production build, inventory, 431 archived assets and 374 viewer hashes pass. The package is uncommitted. The deployed checkpoint remains c3dc42c.

## 2026-11-26 - Fifteen Garden, Franklin and Millrace exteriors (local)

- Rebuilt fifteen exteriors from fifteen old candidates, with four separately selectable splits and four historical IDs. Preserved the 2125 Franklin courtyard and parking deck, the independent 2117 hotel, three Franklin storefronts, two motel drive covers and the 1900 Millrace shelter. The 1769 Franklin vacancy and track-side roof shadow at 2125 now clear in the default scene. [Exterior review](docs/garden-franklin-review-2026-11-26.md).
- All 22,374 in-footprint rays hit. Forty-three of 45 paired median errors fall across 17,043 pairs. At 2125 the 2017 median falls to 0.2250 m, and the two older surface sets remain outliers. Twenty-four matched views preserve 63 neighbors, and 7,710 route edges pass. Desktop and phone pass 23 collision probes, eight approach probes and directions to two gates. Both invalid asset cases restore the fifteen earlier meshes and approaches.
- The local ledger has 435 L2 exteriors, 127 active L1 exteriors, 36 historical mappings and 15 L2 outdoor groups. The viewer has 562 selectable buildings and 525 approaches. Formatting, 197 unit tests, seven focused browser cases, repeat export, production build, inventory, 429 archived assets and 372 viewer hashes pass. The package is uncommitted. The deployed checkpoint remains c3dc42c.

## 2026-11-26 - Eighteen Villard, Orchard and Millrace exteriors (local)

- Rebuilt twelve candidates as seventeen exteriors. Independently added the East 18th garden shelter and retired the previous alley-shaped source. Preserved five roof gaps, the waterway under 1907 Garden, the 2041 East 17th gambrel and the open carport at 1845 Villard. [Exterior review](docs/villard-orchard-garden-review-2026-11-26.md).
- All 6,654 survey rays hit and 48 of 51 paired medians improve over 4,959 cells. Twenty-one views preserve 140 neighbors and 7,710 route edges pass. Desktop and phone select eighteen models, find the two alternate addresses, verify 27 collision and 16 approach probes, and route to four estimated gates. Both invalid resource cases restore the original thirteen meshes and approaches.
- The local ledger has 420 L2 exteriors, 142 active L1 buildings, 32 historical mappings and 15 L2 outdoor groups. The preview has 562 selectable buildings and 538 approaches. Formatting, 197 unit tests, seven focused browser cases, repeat export, build, inventory, 427 archived assets and 370 viewer hashes pass. The package is uncommitted.

## 2026-11-26 - Thirteen hillside exteriors (local)

- Rebuilt twelve old candidates as thirteen exteriors. Kept 1667 Fairmount tied to its own parcel, opened the 30 Sunset carport, preserved the circular Parkside court and split the unnumbered small Walnut roof from 1820. Both Rose addresses share one model. [Exterior review](docs/fairmount-sunset-hillside-review-2026-11-26.md).
- All 8,469 roof rays hit and 38 of 39 paired medians improve over 5,712 cells. Four points track the 1760 Walnut approach, 19 collision probes cover the new footprints and gaps, and 7,710 route edges pass. Desktop and phone select thirteen models, search the alternate Rose address and reach the modeled Walnut approach. Both invalid-asset cases restore the twelve old meshes and approaches. Eighteen views preserve 88 peers.
- The local ledger has 402 L2 exteriors, 155 active L1 exteriors, 31 historical mappings and 15 L2 outdoor groups. The default preview has 557 selectable buildings. Formatting, 197 unit tests, seven focused browser cases, deterministic export, production build, inventory, 425 archive files and 368 viewer hashes passed. The package is uncommitted.

## 2026-11-26 - Two independent Sunset Drive exteriors (local)

- The combined 360 and 362 Sunset source became two L2 buildings with a measured 6.166 m roof gap. The 360 model keeps the original scene ID, green awnings and raised terrace. The 362 model has a new scene ID, two balconies and twin garage doors. Both entrance lists are empty because locations lack adequate evidence. [Sunset Drive review](docs/sunset-drive-pair-review-2026-11-26.md).
- All 1,068 survey rays hit and all six paired medians improve. Four matched views preserve 56 source peers, and all 7,710 route edges pass. Desktop and phone select both addresses and verify the open gap. Both invalid-asset cases restore the old mesh, collision and approach. The local inventory now includes 389 L2 buildings, 167 active L1 buildings, 31 historical mappings and 15 L2 outdoor groups. The local scene has 556 selectable buildings. Formatting, 197 unit tests, seven focused browser cases, production build, inventory, 423 archived assets and 366 viewer hashes pass. This package is uncommitted.

## 2026-11-26 - GitHub Pages publication verified

- Commit `c3dc42c` was pushed to `main` and published by GitHub Pages with 387 L2 building exteriors and 15 L2 outdoor groups. Anonymous desktop and phone runs see 555 selectable buildings and 559 approaches, select all thirteen Fairmount-area models and reach both estimated gates. The live index, presentation, paving descriptor and both new site assets match the local release bytes. [Commit](https://github.com/williamQ96/open-campus-uo/commit/c3dc42cdf3cab2d1f3001a804c01d5af29d64416) · [Pages workflow](https://github.com/williamQ96/open-campus-uo/actions/runs/45899054131) · [Live explorer](https://williamq96.github.io/open-campus-uo/).
- The separate reference-media job passed. The complete downstream browser job is in progress at this check. [Downstream checks](https://github.com/williamQ96/open-campus-uo/actions/runs/45899054278).

## 2026-11-26 - Outdoor L2 release checkpoint

- This checkpoint brings 387 building exteriors and all 15 outdoor asset groups to L2. The ledger retains 168 active L1 exteriors and 31 historical mappings. The default scene has 555 selectable buildings and 559 approaches. [Asset inventory](docs/asset-refinement-inventory.md).
- Local production build, formatting, 197 unit tests, seven targeted browser cases, 421 archive files, 364 viewer hashes, and the inventory, geography, source-media and landcover checks passed. The 421 archive files and 364 viewer hashes also match the Git index. Git retains the exact bytes of the paving descriptor across platforms. The entire downstream browser suite runs separately in GitHub Actions. The Pages workflow verifies and publishes the release commit after push.

## 2026-11-26 - Thirteen Fairmount, Summit, Hamble and Hubbard exteriors

- Rebuilt thirteen hillside buildings under their original scene IDs. Added the dual dormers, chimney and raised porch at 2081 Fairmount, the double garage at 2095, and the updated roof, recessed entry and curved brick terraces at 2105. Four models lack clear street views, and eleven have no verified approach. [Hillside exterior review](docs/fairmount-summit-hamble-review-2026-11-26.md).
- All 8,774 survey rays hit. Thirty-two of 35 paired medians improve over 6,743 samples. Eighteen paired views preserve 79 peers, and 7,710 route edges pass. Desktop and phone select all thirteen models, pass 32 collision checks and route to both estimated approaches. Invalid model bytes and an invalid final anchor both restore the earlier meshes and approaches. The staged, repeat, installed, built and served assets match.

## 2026-11-26 - Sixteen Orchard, Villard and Fairmount exteriors (local)

- Rebuilt ten old shapes as sixteen exteriors. Preserved six measured separations, the open parking bay at 1978 East 19th and two solar arrays at 1994 Orchard. Registered the unnumbered 1996 Villard outbuilding as independent geometry under its City ID. [Orchard and Villard review](docs/orchard-villard-hillside-review-2026-11-26.md).
- All 7,178 roof survey rays hit, and 42 of 44 paired medians decrease over 4,806 cells. The DOGAMI medians rise at 1964 Villard and City outbuilding 171184. Twenty matched views preserve 82 peers and 7,710 graph edges pass. Desktop and phone select sixteen models, find four alternate addresses and route to two estimated approaches. Both invalid resource cases restore the ten prior meshes and approaches.
- The ledger has 374 L2 exteriors, 181 active L1 exteriors, 31 historical records and 15 L2 outdoor groups. Formatting, 197 unit tests, seven focused browser cases, repeat export, production build, inventory, 419 archived assets and 362 viewer hashes pass. This batch is local and uncommitted.

## 2026-11-26 - Eleven Fairmount, Moss and McMorran exteriors (local)

- Rebuilt nine legacy shapes and added the previously missing 1836 East 19th and 2241 Fairmount buildings. Preserved the open McMorran connector, the 1911 Moss porch and the two pool-side decks at 2415 Fairmount. Both addresses for the 1911 Moss roof resolve to one building. [Hillside exterior review](docs/fairmount-moss-slope-review-2026-11-26.md).
- The models hit all 5,245 usable survey cells. Nineteen of twenty paired medians decrease across 3,427 samples. The older 2323 Fairmount median rises to 0.9369 m and a single 2309 Fairmount 2017 sample is anomalously high. Seventeen matched views preserve 26 peers and all 7,710 graph edges pass. Desktop and phone select all eleven buildings, route to two estimated approaches and pass 30 collision probes and eight approach probes. Both invalid inputs restore the earlier entrances and collision.
- The ledger has 358 L2 exteriors, 191 active L1 exteriors, 31 historical mappings and 15 L2 outdoor groups. Formatting, 197 unit tests, seven focused browser cases, deterministic export, production build, inventory, 417 archive assets and 360 viewer hashes passed. This batch is local and uncommitted.

## 2026-11-26 - Fourteen Columbia, Moss and Agate exteriors (local)

- Rebuilt nine legacy shapes as fourteen building exteriors. Two cafés, the East 18th alley building and three independent apartment roofs are separately selectable. Both Agate shops retain recessed frontages under a shared canopy. Added independent 2003 Columbia and used the 2021 agent photo to model the balcony, dormers and double garage at 1980 Columbia. [Fourteen-exterior review](docs/columbia-moss-frontages-review-2026-11-26.md).
- The revised roofs intersect all 8,583 survey samples. All 29 paired median errors decrease across 6,751 pairs, with three pairs per survey for 2003 Columbia. Twenty matched views preserve 83 batch peers, and 7,710 route edges pass. Desktop and phone select fourteen buildings and pass 27 collision and 20 approach probes. Directions reach four building destinations. Two invalid resource cases restore the nine legacy roofs and entrances.
- The ledger has 347 L2 exteriors, 200 active L1 exteriors, 31 historical records and 15 L2 outdoor asset groups. Formatting, 197 unit tests, seven focused browser cases, repeat export, production build, inventory structure, 415 archived assets and 358 viewer hashes passed. The package remains local and uncommitted.

## 2026-11-26 - Eight Agate and Emerald-area exteriors (local)

- Rebuilt The Studies at 19th from two partial meshes, preserving both open roof courts, the west parking bays and the north approach. Modeled the 2024 Tom's Market canopy and storefront, split 1460/1470 East 20th and rebuilt four additional exteriors. [Eight-exterior review](docs/agate-emerald-frontages-review-2026-11-26.md).
- Both useful surfaces supplied 5,194 hits, improving all 16 median comparisons across 2,150 paired cells. Sixteen matched views preserve 84 batch peers. Checked 7,710 route edges, the two roof openings, three parking bays and 31 stair elevations. Desktop and phone select eight buildings and route to five estimated approaches. Both invalid-asset cases restore all eight earlier meshes and entrances.
- The ledger has 333 L2 and 209 active L1 building exteriors, 31 historical mappings and 15 L2 outdoor groups. Formatting, 197 unit tests, seven focused browser cases, repeat export, production build, inventory structure, 413 archived files and 356 viewer hashes passed. The package is local and uncommitted.

## 2026-11-26 - Eleven Emerald and Onyx-area exteriors (local)

- Rebuilt eleven exteriors from seven candidate meshes. Separated the two 1959 Onyx buildings and their Emerald Alley neighbor, added the largely missing 1940 Emerald Alley, and registered two distinct East 20th houses. Rebuilt the alley stair and three garage doors at 1959 Onyx and the raised porch at 1361 East 21st. [Eleven-exterior review](docs/emerald-onyx-frontages-review-2026-11-26.md).
- All 2,768 surveyed rays on the two useful grids hit. Twenty-one of 22 paired medians improve. At 1940 Emerald Alley, the DOGAMI comparison uses two earlier overlap points and increases. Eighteen matched views, 50 retained batch peers and 7,710 route edges pass. Desktop and phone select all eleven buildings, route to four estimated approaches and pass 26 collision probes. Both invalid asset cases restore all seven source meshes.
- The ledger has 325 L2 and 217 active L1 building exteriors, 30 historical mappings and 15 L2 outdoor groups. Formatting, 197 unit tests, seven focused browser tests, repeat export, production build, inventory structure, 411 archived files and 354 viewer hashes passed. The package is local and uncommitted.

## 2026-11-26 - Trinity House and seven Onyx-area exteriors (local)

- Rebuilt eight buildings from six source shapes. Registered 1256 East 20th and 1262 East 19th as separate selectable models. Restored the Trinity House brick facade and name panel, the East 19th stacked arches and the open parking level at 1931 Onyx Alley. [Eight-exterior review](docs/onyx-university-frontages-review-2026-11-26.md).
- All 2,866 useful elevation rays hit. All 16 paired medians improve across 2,016 paired cells. Compared 16 matched views, preserved all 51 source peers and checked 7,710 route edges. Desktop and phone select eight buildings, route to both estimated approaches and pass 20 collision probes. Damaged bytes and an invalid source anchor each restore the six originals.
- The ledger has 314 L2 and 224 active L1 building exteriors, 30 historical mappings and 15 L2 outdoor groups. Formatting, 197 unit tests, seven focused browser tests, deterministic export, production build, inventory structure, 409 archived files and 352 viewer hashes passed. The package is local and uncommitted.

## 2026-11-26 - Eight southern boundary exteriors (local)

- Rebuilt 2039 and 2061 Harris as separate houses. Added the independently registered rear roof at 2028 University, preserved the covered link at 2000 University and rebuilt the East 21st porch, Potter gate, retaining walls and approach stairs. [Eight-exterior review](docs/southern-boundary-exterior-review-2026-11-26.md).
- Two height grids supplied 3,462 hits and all 16 paired median errors improve. Fourteen paired views and exact source checks preserve 106 peers. The production viewers select all eight models, keep both gaps open and route to six estimated approaches. Both invalid asset cases restore the six old source meshes and approaches.
- The ledger has 306 L2 and 230 active L1 building exteriors, 30 historical mappings and 15 L2 outdoor groups. Formatting, 197 unit tests, seven focused browser tests, build, inventory structure, 407 archive files and 350 viewer hashes passed. This revision is local and uncommitted.

## 2026-11-26 - Ten Harris, Potter and East 20th exteriors (local)

- Replaced six merged or incomplete source shapes with ten independently registered exteriors. Preserved four openings between houses and the shared 1992 and 1994 Potter footprint. Rebuilt the panel bays and covered approach at 1925 Harris, the broad dormer and stair at 1959 Harris, and the stepped roofs and fence at 1045 East 20th. [Ten-exterior review](docs/harris-potter-exterior-review-2026-11-26.md).
- Both useful surfaces supplied 3,196 roof hits. All 20 paired medians improve. The audit compares 16 cameras and preserves 106 peers across two source batches, and checks 7,710 route edges. Desktop and phone select all ten buildings and reach eight estimated approaches. Both bad model bytes and an invalid last source anchor restore the six old models.
- The ledger has 298 L2 building exteriors, 236 active L1 building exteriors, 30 historical mappings and 15 L2 outdoor groups. Formatting, 197 unit tests, seven focused browser cases, production build, repeat export, inventory structure, 405 archived files and 348 viewer hashes passed. This revision is local and uncommitted.

## 2026-11-26 - Central Lutheran Church and seven nearby exteriors (local)

- Rebuilt Central Lutheran Church as one connected complex, including the open court, west sanctuary face and east covered approach. Restored 1081–1083, 1085–1089 and 1136 East 19th, and split the former 1910 University shape into four buildings with their own municipal addresses. [Eight-exterior review](docs/potter-university-exterior-review-2026-11-26.md).
- All 6,751 rays in the two useful elevation grids hit, and all 16 paired medians improve. Checked 15 matched views, 51 source peers and 7,710 route edges. Desktop and phone select and route to all eight addresses. Nine approaches and the open courtyard and gaps pass collision checks. Both bad model bytes and an invalid source anchor restore all six earlier shapes.
- The ledger has 288 L2 and 242 active L1 building exteriors, 30 historical mappings and 15 L2 outdoor groups. Formatting, 197 unit tests, seven focused browser cases, production build, repeat export, inventory structure, 403 archive files and 346 viewer hashes passed. This revision is local and uncommitted.

## 2026-11-26 - Six South University street exteriors (local)

- Rebuilt Theta Chi, Delta Tau Delta, 1860 Potter, 1930 and 1976 Onyx and 1941 University under their original scene IDs. Theta Chi gains the full registered footprint, its roof dormers and the south steps. Rebuilt the Delta Tau Delta arch, Potter's two recessed doors and the alley garage at 1941 University. The Campbell nomination identifies a property on Aspen Drive, so 1860 Potter uses its street address. [Exterior review](docs/south-campus-frontages-review-2026-11-26.md).
- All 3,472 rays on the two useful elevation grids hit the revised roofs. All 12 paired medians improve. Checked 12 paired views, 51 untouched batch peers and 7,710 route edges. Desktop and phone production find all six buildings and route to their estimated approaches. Invalid bytes and a bad source anchor each restore all six previous models.
- The ledger has 280 L2 and 248 active L1 building exteriors, 29 historical mappings and 15 L2 outdoor groups. Formatting, 197 unit tests, seven browser tests, deterministic export, production build, inventory structure, 401 archive files and 344 viewer hashes passed. This revision is local and uncommitted.

## 2026-11-26 - Six Onyx and University-area exteriors from three source candidates (local)

- Replaced the three old merged ranges with six L2 exteriors. Independently registered 1870 Onyx, the 1208 East 19th rear garage and 1840 Onyx Alley. Restored the west stair, fenced front porch, garage doors and 1825 porch and balcony. Parts of the 1840 elevations remain screened and use approximate finishes and openings. [Six-exterior review](docs/onyx-university-split-exterior-review-2026-11-26.md).
- Compared 1,296 paired height cells and ten matched views. All twelve paired medians improved and 54 peer geometries were preserved. Desktop and phone pass fourteen collision probes, all three model gaps and four routes. Invalid model bytes and an invalid source anchor independently restore the original three candidates and approaches.
- The local ledger has 274 L2 and 254 active L1 building exteriors, 29 historical mappings and 15 L2 outdoor groups. Formatting, 197 unit tests, seven related browser cases, production build, inventory structure, 399 archived files and 342 viewer hashes passed. This revision is local and uncommitted.

## 2026-11-26 - Sigma Nu, 1306 East 18th and 1874 Emerald (local)

- Raised all three building exteriors to L2 under their existing IDs. Restored Sigma Nu's four-column west portico, the open canopy and rear stair at 1306, and the hip roof and blue front at 1874. All three street approaches are estimated. The 1306 label uses its street address. [Exterior review](docs/south-university-exterior-review-2026-11-26.md).
- All 2,239 rays in both usable height grids hit the model and all six matched medians improved across 2,043 paired cells. The sole 2017 cell has a 43.90 m residual. Ten view pairs and exact geometry checks preserve 54 peers. Desktop and phone pass 13 collision probes, three routes and two package fallbacks.
- The local ledger has 268 L2 building exteriors, 257 active L1 building exteriors, 29 historical mappings and 15 L2 outdoor groups. Formatting, 197 unit tests, seven related browser cases, build, inventory structure, 397 archived files and 340 viewer pins passed. This revision is local and uncommitted.

## 2026-11-26 - Onyx House exterior (local)

- Raised Onyx House to L2 under its existing ID. The municipal 1850 and 1852 address points share one building. Rebuilt the intersecting shallow roof, lower yard wing, rear open bays and east porch with offset stairs. Screened windows, recess depths and stair dimensions remain approximate. [Exterior review](docs/onyx-house-exterior-review-2026-11-26.md).
- Checked 1,562 roof rays, five view pairs, 56 preserved batch neighbors and 7,710 route edges. Both production sizes pass ten collision probes and complete the 170-point route from Knight Library. A damaged GLB and invalid source anchor independently restore the old model and approach. Stage, repeat, installed, built and served bytes match.
- The local ledger has 265 L2 and 260 active L1 building exteriors, 29 historical mappings and 15 L2 outdoor groups. Formatting, 197 unit tests, seven related browser cases, production build, inventory structure, 395 archived files and 338 viewer pins passed. This revision is local and uncommitted.

## 2026-11-26 - 1340 East 19th Avenue courtyard apartments (local)

- Raised 1340 East 19th Avenue to L2 under its previous ID. Rebuilt the intersecting gables, blue siding, two connected gallery wings, open stair and raised lawn. The estimated north street approach serves the modeled steps. Opening sizes, steps and landscape elevations use approximate dimensions. [Model review](docs/east-nineteenth-court-exterior-review-2026-11-26.md).
- The roof hits all 782 available rays. Over 361 paired points per surface, median error drops from 1.0634 to 0.2904 m and 1.1953 to 0.2949 m. Reviewed four matched views and exact geometry checks for 56 retained peers. Desktop and phone pass six collision probes and the 193-point route from Knight Library. Invalid model bytes and an invalid anchor each restore the previous exterior and entrance.
- The ledger has 264 L2 and 261 active L1 building exteriors, 29 historical mappings and 15 L2 outdoor groups. Formatting, 197 unit tests, seven related browser cases, production build, inventory structure, 393 archived files and 336 viewer pins passed. This revision is local and uncommitted.

## 2026-11-26 - Alton Baker shelters and the Franklin hotel wing (local)

- Raised Alton Baker Park shelters 1 and 2 and the Best Western New Oregon Franklin wing to L2. The open shelters have green roofs, timber framing and twelve stationary picnic tables each. Shelter 1 gains a new scene ID. The Franklin wing and Shelter 2 keep their original IDs. Screened facade details, post spacing and table placement use approximate dimensions. [Exterior review](docs/alton-franklin-exterior-review-2026-11-26.md).
- Retired the former Millrace and Villard Alley models, their collisions and generic approaches from the default scene. County aerials show both buildings in 2017 and both sites open by the 2021 capture. Their former geometry and IDs remain available for fallback and historical comparison.
- Compared 1,623 paired roof cells. The 2013–15 median error at Shelter 2 rose from 1.1504 to 1.1958 m. Five other paired medians improved. Reviewed ten matched views, exact source trim with 47 retained peers, 7,710 route edges and thirteen collision probes on desktop and phone. The two invalid asset cases restore all four original candidates and their approaches.
- Formatting, 197 unit tests, nine related browser cases, production build, inventory structure, 391 archive files and 334 viewer hashes passed. The local ledger has 263 L2 and 262 active L1 building exteriors, 29 historical mappings and 15 outdoor groups at L2. This revision is local and uncommitted.

## 2026-11-26 - West study boundary exteriors and alley split (local)

- Split the old East 17th model into 625–627 East 17th and the 630–632 and 634–640 East 16th Alley buildings. The houses and 631 East 19th east building now restore the photographed roof, porches, flat roof, masonry, clerestory and tower. The 634–640 model remains L1 while its facade evidence is screened. [West boundary review](docs/west-boundary-exterior-review-2026-11-26.md).
- Compared 1,534 paired roof samples and reviewed nine matched views. The 631 east edge excludes 52 samples per reference where the two height surfaces differ. Exact source checks retain 105 neighboring records. Desktop and phone pass nine collision probes, a 93-point route to the 625–627 porch, and both whole-package fallbacks. The preceding Hilyard package reproduces byte for byte.
- The local ledger has 260 L2 and 266 active L1 building exteriors, 27 historical mappings and 15 outdoor groups at L2. Formatting, 197 unit tests, production build, inventory structure, 389 archived files and 332 viewer pins passed. Thirteen related browser cases passed on the first run. The isolated Lawrence case now asserts the one-building change in its fixture and passed on rerun. This revision is local and uncommitted.

## 2026-11-26 - Parkside Place and three south neighborhood exteriors at L2 (local)

- Rebuilt Parkside Place at 1448 Hilyard, 1131 East 20th and 1039 and 1145 East 21st under their original IDs. The exteriors restore the connected Parkside roofs, balconies and recessed garage, the 1131 stepped roof masses and lower entry, and both East 21st frontages and bay windows. Two estimated approaches are available. Garage depth and screened openings remain approximate. [Exterior review](docs/hilyard-south-exterior-review-2026-11-26.md).
- All 2,829 roof rays hit and 2,659 samples have paired observations. The 2013–15 Parkside median error moves from 0.83 m to 0.88 m, while its DOGAMI median improves to 0.12 m. Ten camera pairs and exact index and attribute checks retain 160 batch peers. Both production previews pass ten collision probes and reach Parkside and 1145 East 21st in 58 and 194 route points. Invalid model bytes and an invalid anchor independently restore the four source exteriors.
- Formatting, 197 unit tests, seven related browser cases, production build, inventory structure, 387 archive files and 330 viewer pins passed. The local ledger has 257 L2 and 267 active L1 building exteriors, 27 historical mappings and 15 outdoor groups at L2. This revision is local and uncommitted.

## 2026-11-26 - Six Alder and Harris area exteriors at L2 (local)

- Rebuilt Lorax Manner, Campbell Club, Woodside Manor, 1065–1079 and 746 East 19th, and 750 East 18th under their original IDs. The new geometry includes the Lorax turret, Campbell porch, four Woodside openings and visible apartment roof, facade and stair details. Screened walls and opening dimensions remain approximate. [Exterior review](docs/alder-harris-exterior-review-2026-11-26.md).
- Compared 5,084 paired roof samples and reviewed 12 matched camera pairs. All six DOGAMI median errors improved. The 2013–15 median error at 1065–1079 rose from 0.71 m to 1.15 m, where that surface places the ridge farther east. Checked all 158 retained batch peers, eleven collision probes and a 47-point route to Campbell Club on desktop and phone. Corrupt bytes and a bad source anchor independently restore the old meshes and approaches.
- Formatting, 197 unit tests, seven related browser cases, production build, inventory structure, 385 archive files and viewer hashes passed. The local ledger has 253 L2 building exteriors, 271 active L1 building exteriors, 27 historical mappings and 15 outdoor groups at L2. This revision is local and uncommitted.

## 2026-11-26 - Three East 19th Avenue exteriors at L2 (local)

- Rebuilt Sigma Chi, the shared 1456 and 1458 exterior, and the apartments at 1355 East 19th Avenue under their original IDs. Restored the chapter house courtyard walk and east canopy, the shared porch, and the open parking bay and stepped apartment balcony. Screened opening, eave and entrance dimensions remain approximate. [East 19th exterior review](docs/east-nineteenth-exterior-review-2026-11-26.md).
- The new roofs intercepted 2,824 height rays. The six comparisons across 2,716 paired cells all improved. Nine camera pairs and source batch checks preserve 89 peer records. Desktop and phone each select three buildings via four queries and follow the 221-point route from Knight Library to Sigma Chi. Invalid GLB bytes restore all three original candidates and approaches.
- Formatting, 197 unit tests, seven related browser cases, production build, inventory structure, 383 archive files and 326 viewer pins passed. The local ledger has 247 L2 building exteriors, 277 active L1 building exteriors, 27 historical mappings and 15 outdoor groups at L2. This revision is local and uncommitted.

## 2026-11-26 - 2300 Parkside Lane exterior at L2 (local)

- Restored the hillside house's shallow roof, raised clerestory, open carport, closed timber gate and three levels of downhill glazing and decking under its original ID. The deck dimensions and floor elevations are approximate. The closed gate has no scene entry marker. [Parkside exterior review](docs/parkside-exterior-review-2026-11-26.md).
- All 438 historical height rays hit the new mesh. The three paired median errors fell from 1.33–1.82 m to 0.04–0.20 m. Five render pairs cover the exterior, and all 56 peers in the source batch retained their geometry. Desktop and phone production verified search, the open carport and driveway, solid wall and post collisions, and the pinned export bytes. A damaged GLB restored the original building and generic approach.
- Formatting, 197 unit tests, seven related browser cases, production build, inventory structure, 381 archive files and 324 viewer pins passed. The local ledger has 244 L2 building exteriors, 280 active L1 building exteriors, 27 historical mappings and 15 outdoor groups at L2. This revision is local and uncommitted.

## 2026-11-26 - Millrace research building exterior at L2 (local)

- Rebuilt 1800 and 1850 Millrace Drive as one selectable building under its existing ID. Restored the shallow ridges, low wings, grouped rooftop equipment, dark window bands and the north approach. Screened openings and equipment dimensions remain approximate. [Millrace exterior review](docs/millrace-research-exterior-review-2026-11-26.md).
- The new mesh intercepted all 9,936 historical height rays. The three paired median errors fell from 1.20–1.31 m to 0.02–0.06 m. Four browser camera pairs and exact index and attribute checks preserved eight batch neighbors. Desktop and phone production matched the staged bytes, accepted both addresses and navigated 26 route points to the north approach. Damaged bytes restored the original selectable building.
- Formatting, 197 unit tests, four related browser cases, production build, inventory structure, 379 archive files and 322 viewer pins passed. The local ledger has 243 L2 building exteriors, 281 active L1 building exteriors, 27 historical mappings and 15 outdoor groups at L2. This change is local and uncommitted.

## 2026-11-26 - Four western campus and riverfront exteriors at L2 (local)

- Rebuilt the Phi Kappa Psi Chapter House, 642 E 8th, the shared 1414 Alder / 790 E 14th exterior and the Eugene Steam Plant under their existing scene IDs. The new models include the south arcade, recessed timber corner, open parking and exterior stair, and the plant's gridded windows and stepped roof. [Exterior review](docs/northwest-infill-exterior-review-2026-11-26.md).
- All 8,625 roof samples hit the intended replacement meshes. The 7,710 shared samples show a lower median error for every building on all three surfaces. Seven camera pairs and the exact triangle and attribute checks preserve 92 peer records in the isolated test. The scene has 524 selectable buildings and 605 approaches. Both production sizes matched the staged bytes and followed a 68-point route to the south arcade approach.
- Formatting, 197 unit tests, seven related browser cases, production build, inventory structure, 377 archive files and 320 viewer pins passed. The local ledger now has 242 L2 and 282 active L1 building exteriors, plus all 15 outdoor groups at L2. The package is local and uncommitted.

## 2026-11-26 - Fixed outdoor figure at L2 (local)

- Raised PERSON:dan-carrere to L2 with an original stylized head, curved brim, tapered beard, woven shirt, collar and placket. The 12 m outdoor path uses distance-driven foot placement at 0.7 m/s. The role, scripted dialogue and profile interaction retain their original design. [Fixed person review](docs/fixed-person-dan-carrere.md#l2-appearance-and-walking-review).
- All 97 path collision samples passed in the active scene. Mean stance slip on the flat walk fell from 0.694–0.708 m/s to 0.0006–0.0042 m/s across the two shoes. Three model views used seven draws per figure. Both GLB exports match the archive and retain seven meshes, the Idle clip and the generated cloth texture. Desktop and phone production verified card bounds, walking pauses and the university link.
- Formatting, 197 unit tests, ten related browser cases, production build, inventory structure, 375 archive files and 318 viewer pins passed. All 15 outdoor asset groups and 238 building exteriors are now local L2. Another 286 active building exteriors remain L1. This revision is local and uncommitted.

## 2026-11-26 - Campus activity at L2 (local)

- Raised LIFE-01 to L2. Ordinary walking students plant their shoes according to travel distance. The new squirrel uses nine joints for its four paws, tail, body and head and has bounding, perching and climbing poses. Refit the western Memorial Quad path and eight lawn paths against the active surfaces. [Campus activity review](docs/campus-life-l2-2026-11-26.md).
- Sampled 1,075 positions on the actual paving and lawn meshes. All rays hit the intended surface. At 1.4 m/s, average stance slip fell from 1.31–1.39 m/s to 0.001–0.027 m/s across two student body widths. The squirrel has one mesh and matching repeated, installed, built and served GLBs. Desktop and phone previews verified the activity and density counts. Invalid assets restored the prior squirrel or the prior habitat paths.
- Formatting, 197 unit tests, seven targeted browser cases, the production build, inventory structure, 374 archive files and 317 viewer pins passed. Two existing desktop draw-budget assertions still fail at 211 draws with activity off. The result is the same with either squirrel model. The local ledger has 238 L2 buildings, 286 active L1 buildings, 14 L2 outdoor groups and one L1 outdoor group. This checkpoint is local and uncommitted.

## 2026-11-26 - Campus paving and corridors at L2 (local)

- Raised ENV-05 to L2. Fitted the X and O walks and lawns at Memorial Quadrangle from the university survey and 2024 aerial. Added six tree pits around the existing stems and replaced the straight route across the lawn. Rebuilt the two batches for 139 active corridor features, with City pavement width and material matches on 96 features. [Surface and route review](docs/paving-corridors-l2-2026-11-26.md).
- The two GLB footprints move from 0.7271 to 0.8091 IoU against City pavement in the examined matched strips. Seven matched frames keep the same draw counts. Desktop and phone production use byte-identical staged and built assets and route from Condon Hall to Knight Library in 32 points. Bad surface assets keep the preceding meshes and route graph.
- Formatting, 197 unit tests, ten related browser cases, the production build, inventory structure, 373 archive files and 313 viewer pins passed. The local ledger has 238 L2 buildings, 286 active L1 buildings, 13 L2 outdoor groups and two L1 outdoor groups. The package is local and uncommitted.

## 2026-11-26 - Terrain and land cover at L2 (local)

- Raised ENV-04 to L2 across the 2 km square. The ground combines 2023 and 2014–2015 bare-earth references with existing site grade ties and an updated NAIP-informed palette. Nine USGS water areas set the water colors. The foundation uses lighter haze so the river remains visible. [Ground review](docs/landcover-l2-2026-11-26.md).
- Updated 62,339 vertices. On 2023-sampled vertices eligible for change, the median absolute difference from that survey fell from 0.4181 m to 0.0662 m. All 112,524 samples along 7,705 route edges and 608 entrance approaches had zero grade change. Seven matched render pairs kept the same draw and triangle counts. Desktop and phone production used the same bytes as both exports. The prior field and foundation remain the damaged-file fallback.
- Formatting, 197 unit tests, nine related browser cases, the production build, inventory structure, 371 archive files and 310 viewer pins passed. The local ledger has 238 L2 buildings, 286 active L1 buildings, 12 L2 outdoor groups and three L1 outdoor groups. The package is local and uncommitted.

## 2026-11-26 - Shrubs, understory and planted beds at L2 (local)

- Raised ENV-03 to L2. Replaced the old Knight Library band and Johnson Hall ring with three aerial-informed beds and kept the central walks clear. The default scene draws 75 rebuilt shrubs, five rebuilt fern clusters and three retained detailed fern clusters. Beds and their shrubs use the existing ground, lawn and paving grades. [Understory review](docs/understory-l2-2026-11-26.md).
- Checked 12,000 bed surface samples, 235 nearby surface triangles, 13 relocated shrub centers, 7,705 route edges and 608 entrance approaches. The new plant triangles clear the sampled surfaces. Six matched render pairs kept their draw counts. Desktop and phone production loaded the same staged and installed bytes. The existing vegetation returns when the replacement fails validation.
- Formatting, 197 unit tests, nine related browser cases, the production build, inventory structure, 370 archive files and 307 viewer pins passed. The ledger has 238 L2 buildings, 286 active L1 buildings, 11 L2 outdoor groups and four L1 outdoor groups. The package is local and uncommitted.

## 2026-11-26 - Background trees at L2 (local)

- Raised ENV-02 to L2. Rebuilt the 269 displayed background trees in one batch with four crown forms and forked stems. The active site masks, four existing foundation height offsets and 12 registered site trees carry over. Narrowed four crowns near buildings and removed the old Flock13 roof tree through its site descriptor. [Background tree review](docs/context-trees-l2-2026-11-26.md).
- Compared the actual scene triangles and resolved four preceding surface contacts. Six matched views kept their draw counts. The visible background batch increased from 21,520 to 38,736 triangles. Desktop and phone production loaded the verified package. Damaged replacement assets leave site masking and the prior tree geometry in use.
- Formatting, 197 unit tests, nine focused browser cases, the production build, inventory structure, 368 archive files and 304 viewer pins passed. The local ledger records 238 L2 buildings, 286 active L1 buildings, ten L2 outdoor groups and five L1 outdoor groups. The update is local and uncommitted.

## 2026-11-26 - Pilot tree layer at L2 (local)

- Raised ENV-01 to L2. Rebuilt 273 pilot tree stems, branches and crowns with six modeled forms and the ground anchors from the current scene. The 11 registered pilot stems retain their authored positions. Seven branch and crown envelopes taper away from buildings, and one inferred stem moves two metres north at Gerlinger Annex. [Pilot tree review](docs/pilot-trees-l2-2026-11-26.md).
- The runtime surface screen compared all 273 trees with 18 active building mesh parts near the modeled crowns. Seven prior tree/building contacts fell to zero. Six matched images each use two fewer draw calls. Desktop and phone production both load the two verified batches and match the staged file hashes. Corruption of a placement recipe or the replacement GLB activates the preceding tree layer.
- Formatting, 197 unit tests, six focused browser cases, the production build, the inventory structure, 366 archived files and 301 viewer pins passed. The ledger has 238 L2 buildings, 286 active L1 buildings, nine L2 outdoor groups and six L1 outdoor groups. The update is local and uncommitted.

## 2026-11-26 - Six southeast Fairmount hillside exteriors at L2 (local)

- Rebuilt 281, 365 and 366 Sunset, 2275 and 2281 Rose, and 2293 Birch under their original IDs. The houses now have individual roof planes, three estimated approaches and features such as the glazed gable at 281 Sunset, the rooftop solar array at 365 Sunset, the west balcony at 366 Sunset and the three dormers at 2281 Rose. [Exterior review](docs/southeast-fairmount-exterior-review-2026-11-26.md).
- Checked eight matched views, 4,083 historical roof samples, 94 surviving batch peers and 7,710 route edges. Median absolute roof residuals fell for all six houses across all three surveys. Desktop and phone production previews passed six address searches, nine collision probes and the 365-point route from 968 Alder to 2281 Rose. A displaced source anchor restores all six prior shapes.
- Formatting, 197 unit tests, six focused browser cases, production build, inventory structure, 364 archive hashes and 298 viewer pins passed. The local scene has 524 selectable buildings and 288 batch members. The ledger has 238 L2 building exteriors, 286 active L1 building exteriors, 27 historical records, eight L2 outdoor groups and seven L1 outdoor groups. The package is local and uncommitted.

## 2026-11-26 - Pilot stairs, terraces and raised planter at L2 (local)

- Raised ENV-06 to L2. Rebuilt the Johnson and Knight Library north stairs with six rails and added the separate EMU northwest amphitheater and revised Oregon Hall south planter. The model fits its levels to the current scene and retains the representative EMU furniture. [Pilot hardscape review](docs/pilot-hardscape-l2-2026-11-26.md).
- Compared five matched views and verified 576 targeted triangle removals with all surviving source attributes and indices retained. Tested 37 support samples, six rail collisions, west stair traversal, side-entry blocking and recovery when the final source anchor fails. All six rail boxes clear the 7,705 edges in the pinned source graph.
- Formatting, 197 unit tests, 13 focused hardscape and neighboring-site browser cases, the production build, inventory structure, 362 archive hashes and 296 viewer pins passed. Both Knight entrance interaction heights follow their landings. West pointer entry and east keyboard entry passed. The desktop and phone previews load identical assets. The local inventory has 232 L2 building exteriors and eight L2 outdoor groups, with 292 active L1 building exteriors and seven L1 groups. The package remains local and uncommitted.

## 2026-11-26 - Six Fairmount and two Kincaid-area exteriors at L2 (local)

- Rebuilt 1517, 1671 and 1680 Walnut, 1879 and 1931 Moss, 1991 E 19th, and the Pi Beta Phi and Alpha Chi Omega chapter houses under their existing IDs. Restored individual roof forms, principal facades and six estimated approaches. The two houses with screened doors have empty entrance lists. [Exterior review](docs/fairmount-kincaid-exterior-review-2026-11-26.md).
- Verified nine matched views, 5,396 roof intersections, 7,710 route edges and 140 surviving batch peers. The oldest shared-cell median at 1931 Moss rises by 0.045 m while its two newer medians fall. Desktop and phone production passed eight searches, 14 collision probes and the 159-point route to Pi Beta Phi. A damaged source anchor restores all eight source candidates.
- Formatting, 197 unit tests, six focused browser tests, production build, 360 archive hashes and 293 viewer pins passed. The local ledger has 232 L2 buildings, 292 active L1 buildings and 27 historical records. The local scene has 524 selectable buildings and 294 batch members. The package remains local and uncommitted.

## 2026-11-26 - Great Lawn and Duck Dunes at former Hamilton Hall (local)

- Replaced five demolished Hamilton Hall ranges with three level sand courts, the scoreboard, Great Lawn and its loop paths. Added the registered support-building exterior at 1680 East 13th Avenue. The ground plane, threshold elevations and secondary details are estimates. [Site review](docs/hamilton-great-lawn-duck-dunes-2026-11-26.md).
- Six paired camera positions and 160 surface rays pass. The source batch retains 17 peers after the five ranges totaling 2,920 triangles are removed. The 163-point route reaches the west approach along existing and new paving. Desktop, phone and both rollback cases pass, including the court surface and obstacle checks. The production build, 197 unit tests, seven related browser cases, reproducible exports and 453 asset archive checks pass.
- The local inventory has 600 L2 exteriors, 11 active L1 exteriors, 51 historic mappings and 15 L2 outdoor groups. The production viewer has 611 selectable places, 12 batch members, two context roof treatments and 464 entrance records. The public checkpoint remains c3dc42c.

## 2026-11-26 - Alder and East 13th exteriors and construction site at L2 (local)

- Replaced the old combined Alder and East 13th footprint with four independent exteriors. Flock13 retains the old ID. The retained corner shops, Gopuran Building and The Duck Store have new IDs. Replaced the former 1261 Alder house with the Chapter Alder site as shown in the municipal September update. Framing, fence and approach dimensions are approximate. [Block and construction review](docs/alder-thirteenth-exterior-review-2026-11-26.md).
- Verified five matched views, the surviving attributes and indices for 40 batch peers, the registered construction enclosure and 7,710 route edges. Desktop and phone production passed four searches, four walkable estimated approaches, 11 collision probes and the 108-point route to Flock13. An invalid source anchor restores the baseline.
- Formatting, 197 unit tests, nine focused browser tests, the production build, 358 archived files and 291 viewer pins passed. The local ledger has 224 L2 buildings, 300 active L1 buildings and 27 historical records, with seven L2 and eight L1 outdoor groups. The default scene has 524 selectable buildings and 302 batch members. This change is local and uncommitted.

## 2026-11-26 - The Rive Eugene exterior at L2 (local)

- Rebuilt 700 E Broadway as the current 12-storey apartment building under its existing scene ID. Registered the 2,540 m² footprint to the city permit parcels and dated aerial imagery. Modeled the street podium, recessed Hilyard entry, terrace and rooftop pool. Roof heights, screened elevations and the approach include estimates. [Exterior review](docs/rive-eugene-exterior-review-2026-11-26.md).
- Verified five matched render pairs, all surviving geometry for 37 batch peers and clearance against 7,710 route edges. Desktop and phone production passed search, eight collision probes and the route to the modeled Hilyard approach. An invalid anchor restores the old Broadway candidate. A repeat export reproduces both installed assets byte for byte.
- Formatting, 197 unit tests, six focused browser tests, production build, 356 archive files and 289 viewer pins passed. The local ledger has 220 L2 buildings, 302 active L1 buildings and 26 historical records. The scene has 522 selectable buildings, 304 batch members and two separate roof refinements. This package is local and uncommitted.

## 2026-11-26 - Millrace, Fairmount and Walnut Alley exteriors at L2 (local)

- Rebuilt the Alpha Tau Omega chapter house at 1000 Alder, 1956 E 15th, 1871 E 19th and the Walnut Alley garage building with separate roof forms, source-backed facade details and three estimated approaches. The garage uses a descriptive name and an empty entrance list. The chapter's southeast wing replaces a false dead-end on the TIGER-derived route. [Exterior review](docs/millrace-fairmount-exterior-review-2026-11-26.md).
- Verified seven matched render pairs, 3,705 roof intersections, 7,709 retained route edges and surviving geometry for 112 batch neighbors. Desktop and phone production previews passed four searches, 11 collision probes and the 33-point route from 968 Alder to the chapter approach. The bungalow's DOGAMI median residual increased from 0.419 to 0.523 m while both NOAA medians fell. Source-anchor failure restores the preceding four exteriors.
- Formatting, 197 unit tests, eight focused browser tests, production build, 354 archive checks and 287 viewer pins passed. The local inventory has 219 L2 buildings, 303 active L1 buildings and 26 historical records. The default scene has 522 buildings and 305 batch members. The batch remains local and uncommitted.

## 2026-11-26 - Pilot furnishings at L2 (local)

- Rebuilt nine 1.524 m slatted benches and eleven dark-green fluted lights with acorn globes. Adopted an original three-hoop rack on modeled paving at southwest Tykeson. Moved eleven older anchors away from steep ground, building footprints or travel lanes. Placements remain representative and unsurveyed. [Pilot furnishings review](docs/pilot-furnishings-l2-2026-11-26.md).
- Checked 97 support samples, 7,710 navigation edges and four matched WebGL views. The three material batches preserved draw calls at all four views. Desktop and phone production builds mounted all 21 collision envelopes. Invalid replacement bytes restored the four baseline patches and removed the replacement envelopes.
- Formatting, 197 unit tests, six focused browser checks, production build, 352 archive hashes and 285 viewer pins passed. The older clean-map test requires fewer than 180 draws. The same spawn camera measured 203 draws with either furniture version. PROP-01 brings the local ledger to six L2 outdoor groups and eight L1 groups alongside 215 L2 buildings and 307 active L1 buildings. Publication status is local and uncommitted.

## 2026-11-26 - Marlatt Apartments and the riverfront utility exterior at L2 (local)

- Rebuilt the three Marlatt Apartment exteriors around their shared courtyard, including the two single-storey wings, rear building, exterior stairs and paved walks. Rebuilt the riverfront utility exterior at 777 Annie Mims Lane with masonry walls, a metal roof and a closed roll-up door. The utility building is searchable and has an explicitly empty scene entrance list.
- Verified six visual pairs, 2,235 roof intersections, 7,710 route edges and continuity for 54 source batch peers. The oldest-grid common-cell medians are higher on all four meshes, and all four DOGAMI medians are lower. The available 2017 volume has no Marlatt coverage. Desktop and phone passed four searches, three modeled walkable approaches, nine collision probes and the utility marker exclusion. A damaged last source anchor restores four old models and two roof treatments.
- Formatting, 197 unit tests, seven focused browser tests, production build, 351 archive hashes and 284 viewer pins passed. The local ledger has 215 L2 exteriors, 307 active L1 exteriors and 26 historical mappings. Five outdoor groups are L2 and nine remain L1. The default scene has 522 selectable buildings, 309 batched members and two context roof treatments. This batch is local and uncommitted. [Marlatt and riverfront review](docs/western-exterior-review-2026-11-26.md).

## 2026-11-26 - Three UO East Station exteriors at L2 (local)

- Registered the main East Station building and two annexes as UO inventory entries B0187L–B0189L with their existing scene IDs. Rebuilt the standing-seam hip and south lobby cover, Annex A's horizontal south windows, and Annex B's angled gable and vents. Screened openings and the annex approach locations include estimates.
- Verified five visual pairs, 3,525 historical roof hits, 7,710 route edges and the preserved indices and attributes of 40 source batch peers. The main roof median improved in the 2017 and DOGAMI grids and rose by 0.094 m in the oldest grid. Desktop and phone production verified three searches, three walkable modeled approaches and eight collision probes. A damaged last source anchor restores all three preceding meshes.
- Formatting, 197 unit tests, four focused browser tests, production build, 349 archived asset hashes and 282 viewer pins passed. The local ledger now contains 211 L2 buildings, 311 active L1 buildings, 26 historical mappings, five L2 outdoor groups and nine L1 groups. The viewer has 522 selectable buildings and 313 batched members. This batch is local and uncommitted. [East Station review](docs/east-station-exterior-review-2026-11-26.md).

## 2026-11-26 - Bushnell East Quad exteriors at L2 (local)

- Rebuilt the connected Kellenberger Library, Lottie Price Music Building and Ross Evans Chapel with their distinct roofs, brick and stucco wings, and shared west clock portal. Rebuilt Burke-Griffeth Hall with the attached west dining wing and stepped dormitory roof. Both keep their existing scene IDs. Screened openings and exact thresholds include estimates.
- Verified five paired renders, 8,514 roof hits, 7,710 route edges and the surviving indices and attributes across two source batches. Desktop and phone production verified four searches, two modeled walkable approaches and ten collision probes. An invalid second source anchor restores both original volumes. Formatting, 197 unit tests, four focused browser tests, production build, 347 open archive hashes and 280 viewer pins passed.
- The local ledger now contains 208 L2 buildings, 314 active L1 buildings, 26 historical mappings, five L2 outdoor groups and nine L1 outdoor groups. The default preview has 522 selectable buildings, 316 batch members and four context roof treatments. This batch is local and uncommitted. [Bushnell East Quad review](docs/bushnell-east-exterior-review-2026-11-26.md).

## 2026-11-26 - Goodrich Hall and two Alder Street exteriors at L2 (local)

- Rebuilt Goodrich Hall with its historic stone facade and 2025 four-bell tower under the existing scene ID. Added the omitted Bushnell Facilities & Maintenance building at 1125 Alder and restored the brick facade and chimney at 1145 Alder under its existing ID. Tower dimensions, screened elevations and the modeled south access at 1145 include estimates.
- Verified five paired render views, 2,331 roof intersections, 7,710 route edges and the preserved attributes of 36 source batch peers. Desktop and phone production verified three searches, three walkable estimated approaches and eight collision probes. A damaged second source anchor restores the two former candidates and removes the new one. Formatting, 197 unit tests, six focused browser checks, production build, 345 archive hashes and 278 viewer pins passed.
- The local ledger has 206 L2 buildings, 316 active L1 buildings and 26 historical mappings. Five outdoor groups are L2 and nine remain L1. The default viewer has 522 selectable buildings, 318 batch members and four separate context roof treatments. This batch is local and uncommitted. [Exterior review](docs/goodrich-quad-exterior-review-2026-11-26.md).

## 2026-11-26 - Alder Suites and two Bushnell exteriors at L2 (local)

- Added the previously missing Alder Suites at 950 Alder as a separate scene building. Its stone frontage, balcony stack, hip and open ground-floor parking follow the dated exterior references. Replaced the existing Morse Center and Pomajevich Hall volumes under their previous IDs with registered roofs and detailed street entries. Concealed elevations and thresholds include estimates.
- Checked six render pairs, 10,441 roof intersections, 7,710 route edges and every surviving index and attribute in the source batch. Desktop and phone production verified all searches, three estimated walkable approaches and eight collision probes. A bad second source anchor restores the old candidates and drops the new selection. Formatting, 197 unit tests, six focused browser checks, production build, 343 archive hashes and 276 viewer pins passed.
- The local ledger has 203 L2 buildings, 318 active L1 buildings, 26 historical mappings, five L2 outdoor groups and nine L1 outdoor groups. The viewer has 521 selectable buildings, 320 batch members and four separate context roof treatments. This batch is local and uncommitted. [Exterior review](docs/alder-bushnell-exterior-review-2026-11-26.md).

## 2026-11-26 - Eugene daytime sky and clouds at L2 (local)

- Rebuilt ENV-07 as a directional sky dome with 12 lower cumulus banks and six thinner banks at a higher level. Preserved camera tracking and made drift resume without jumping after reduced motion. Exported both visible meshes and their colors in one standalone GLB.
- Three matched cameras preserve the draw counts and render 264 fewer triangles each. The default overview stays at 202 draws with either sky, above the existing 180-call threshold. Desktop and phone production previews verified toon and PBR. Formatting, 197 unit tests, four other focused browser checks, production build, byte-identical sky export, 341 open asset hashes and 274 viewer pins passed.
- The local ledger has 200 L2 buildings, 320 active L1 buildings, five L2 outdoor groups and nine L1 outdoor groups. Cloud shape and colors are authored for a fair-weather daytime setting. This batch is local and uncommitted. [Sky review](docs/eugene-sky-l2-2026-11-26.md).

## 2026-11-26 - Generic entrance portal set at L2 (local)

- Rebuilt PROP-04 as paired green leaves in a gold frame, with recessed glazing, transom, threshold and separate front pulls and rear bars. Two instanced meshes serve the 323 generic approach markers. All 611 entrance records match the previous viewer, and building-authored gates keep their own visible doors.
- The front and rear geometry, GLB equivalence, center-seam picking, wall occlusion and desktop and phone entry and return passed. The matched first-person view remained at 49 draws with 73,644 added triangles. Formatting, 195 unit tests, six focused browser tests, production build, 340 archive hashes and 272 viewer pins passed.
- The local ledger contains 200 L2 buildings and 320 active L1 buildings. Four outdoor groups are now L2 and 10 remain L1. The marker represents a generic approach. Physical door and accessibility surveys remain open. This batch is local and uncommitted. [Portal review](docs/entrance-portal-l2-2026-11-26.md).

## 2026-11-26 - Walnut, Alder and Broadway exteriors at L2 (local)

- Registered Transportation Services at 1401 Walnut, the 968 Alder apartments and the July 2024 former Motel 66 entrance at 755 E Broadway. Rebuilt the Walnut hip and gridded windows, the Alder brick and boarded alley elevation and the Broadway canopy around a clear drive-through. Alder's screened elevations and the post-2024 condition of the motel site remain open.
- Checked four render pairs, 2,655 revised roof hits, 7,710 route edges and all surviving geometry in three source batches. Historical roof differences dropped in all nine common-cell comparisons. Desktop and phone production passed three searches, three walkable estimated approaches and eight collision probes. A damaged third source anchor restores all three prior exteriors. Formatting, 195 unit tests, seven focused browser tests, production build, 339 archive hashes and 272 viewer pins passed.
- The local ledger has 200 L2 buildings, 320 active L1 buildings and 26 historical mappings. Outdoor groups include three L2 and 11 L1. The default viewer has 520 selectable buildings, 322 batched members and four independent context roof treatments. This batch is local and uncommitted. [Exterior review](docs/walnut-alder-broadway-exterior-review-2026-11-26.md).

## 2026-11-26 - E 15th street and alley apartment exteriors at L2 (local)

- Refined the north street building and added the previously missing alley building as a separate exterior. The street model has inward-rising roofs, a slatted stair bay and recessed parking. The alley model has twin gables and open timber stairs. Location-based names preserve the two identities while the visible 750 sign and municipal unit data disagree on the address assignment. Roof and stair details and thresholds include estimates.
- Checked four render pairs, 1,019 roof samples, 7,710 route edges and preservation of 51 batch peers. Desktop and phone verified both searches, two estimated walkable approaches and nine collision probes. The old street model returns if the source anchor is invalid. Formatting, 195 unit tests, six focused browser tests, production build, 337 archive hashes and 270 viewer pins passed.
- The current ledger has 197 L2 buildings, 323 active L1 buildings and 26 historical mappings. Three outdoor groups are L2 and 11 remain L1. The default viewer has 520 selectable buildings, 325 batched members and six independent context roof treatments. This batch is local and uncommitted. [Exterior review](docs/e-fifteenth-pair-exterior-review-2026-11-26.md).

## 2026-11-26 - Three separate 957, 971 and 975 Hilyard exteriors at L2 (local)

- Replaced the merged 957/971 mesh and the old 975 volume with three city-registered exteriors. 957 retains its ID and gains two green exterior galleries. 971 gains an independent ID, brick elevations and a compact hip. 975 retains its ID and gains a tan facade, upper gallery and its own north approach. Gallery dimensions, some openings and thresholds are approximate.
- All 1,783 usable roof samples intersect the revised roofs. The 975 median difference rises from 0.13 to 0.29 m in the oldest grid and drops in the two other grids. Four render pairs, 7,710 route edges, 195 unit tests, six focused browser tests, production build, 335 archive hashes and 268 viewer pins passed. Desktop and phone production verified search, three walkable approaches and the clear courtyard probes. A damaged second source anchor restores both old candidates, including the earlier 975 roof treatment.
- The ledger now has 195 L2 buildings, 324 active L1 buildings, 26 historical mappings, three L2 outdoor groups and 11 L1 outdoor groups. The viewer has 519 selectable buildings, 326 batched members and six independent context roof treatments. This batch is local and uncommitted. [Exterior review](docs/hilyard-central-exterior-review-2026-11-26.md).

## 2026-11-26 - Separated three Hilyard and E 15th exteriors at L2 (local)

- Split the merged candidate at 1515 Hilyard into three municipal outlines. Retained the existing ID for 1515 and added independent registrations for Treetop Apartments at 740 E 15th and the 1547–1549 Hilyard duplex. Registered street views support the separate flat and hip roofs, dark apartment eaves, Treetop's open parking recesses and the duplex's west doors, balcony and wood siding. Some dimensions and thresholds are estimated.
- Verified five render pairs, both historical surfaces over 1,543 roof cells, 7,710 route edges and the surviving 51 members of the source batch. Desktop and phone production verified all three searches, four walkable estimated approaches and seven collision probes. A damaged anchor restores the merged source. Formatting, 195 unit tests, eight focused browser tests, production build, 333 archive hashes and 266 viewer pins passed.
- The ledger now has 192 L2 buildings, 326 active L1 buildings and 26 historical records. Three outdoor groups are L2 and 11 remain L1. The 518 selectable buildings include 328 batched members and seven separate context roof treatments. This update is local and uncommitted. [Exterior review](docs/hilyard-fifteenth-exterior-review-2026-11-26.md).

## 2026-11-26 - Zebrafish International Resource Center exterior at L2 (local)

- Registered B0101 under the existing scene ID. Rebuilt the completed west expansion with separate masonry and metal volumes, a paved walk and retained east cross-gables. The three historical surfaces agree more closely with the revised retained roofs. The height of the newer west roof, some openings and the south canopy and threshold are estimates.
- Four paired renders, 7,710 route edges, 195 unit tests, six focused browser tests, the production build, 331 archived files and 264 viewer hashes passed. Desktop and phone production verified search, three blocked volumes, two clear exterior points and the estimated walkable south approach. A damaged source anchor restores the old batch member.
- The ledger has 189 L2 building exteriors, 327 active L1 exteriors, three L2 outdoor groups, 11 L1 outdoor groups and 26 historical mappings. The local preview has 516 selectable buildings, 329 batched buildings and seven independent context roof treatments. This model is local and uncommitted. [Exterior review](docs/zirc-exterior-review-2026-11-26.md).

## 2026-11-26 - Standalone 973 Hilyard exterior at L2 (local)

- Added the previously omitted 973 Hilyard Apartments building, with a brick facade, blue west canopy and sloped roof over the lower wings. City outline 170822 and five address points place it separately from 975 and the merged 957/971 source candidate. The 2017 roof comparison has 163 cells and a median absolute difference of 0.138 m. Exact entry dimensions, window layout on partially observed sides and thresholds remain approximate.
- Verified the separate search and collision footprint, an invalid-ID fallback and the 40-point route from Bushnell to the authored west approach on desktop and phone. The existing route graph has a disconnected component near 978. The production census is 516 buildings with 330 batched and seven roof treatments. The current ledger has 188 L2 buildings and 328 active L1 buildings, with three L2 outdoor groups and 11 L1 outdoor groups.
- Formatting, 195 unit tests, four final focused browser tests, the production build, 329 archive hashes and 262 viewer pins passed. Three paired renders and the 7,710-edge graph scan verified local integration. This batch is local and uncommitted. [Hilyard Apartments review](docs/hilyard-apartments-exterior-review-2026-11-26.md).

## 2026-11-26 - Bicycle, kick scooter and riders at L2 (local)

- Reviewed and raised PROP-03 to L2. Rebuilt the original commuter bicycle and electric kick scooter with representative dimensions, grounded tires, smaller frame elements, working visual contact at the handlebars and fixed pedals or deck. Runtime capsules use the refined envelopes and rider height. The rider and vehicle pairs each remain a single mesh.
- Eight paired render views, 195 JavaScript unit tests, four focused browser tests, the production build, desktop and phone activity checks, the ledger and viewer hashes passed. All six exported meshes match runtime positions, normals and colors. The four road-vehicle attribute arrays match the prior export. The ledger has 187 L2 buildings, 328 active L1 buildings, three L2 outdoor groups and 11 L1 outdoor groups. Poses are static and terrain contact follows authored path heights. This update is local and uncommitted. [Cycle prop review](docs/cycle-props-l2-2026-11-26.md).

## 2026-11-26 - Former Sacred Heart hospital site and dated construction model (local)

- Replaced the demolished hospital and four source candidates on lawn, parking or paths with the dated The Mark Eugene Phase 1 construction site. The north lot uses an inferred interim surface. The south lot has original wood framing, temporary site fencing, a crane and a protected sidewalk. The construction site is L2 as ENV-08. The model follows the October 17 ground observation and uses the November 23–27 city advisory for road-side closures.
- The 2024 registered roof overlaps one source footprint by 3,977.13 m². The five historical IDs remain in the ledger. The review omitted 5,474 batch triangles and preserved the arrays of 33 neighbors. Four closure boxes keep the early work area out of player movement and navigation. An invalid descriptor restores the earlier geometry and walking area.
- Desktop and mobile production verified 515 selectable buildings, three nearby approaches, nine collision samples and a 51-point route around the closure. The 7,710 graph edges avoid the 0.5 m buffered closure boxes. Formatting, 195 unit tests, six focused browser tests, production build, 327 archive hashes and 259 viewer pins passed. The current ledger has 187 L2 buildings, 328 active L1 buildings, 26 historical records, two L2 outdoor groups and 12 L1 groups. This batch is local and uncommitted. [Site model and evidence](docs/former-hospital-site-review-2026-11-26.md).

## 2026-11-26 - University District clinic, South Garage and North Building at L2 (local)

- Replaced two joined source candidates with three selectable exterior models. The clinic retains its blue window bands, pale piers and recessed entrance. The split garage has its low open decks, roof markings and clinic connector. The North Building has its own stepped massing, window ribbons and roof equipment.
- Compared the three roofs on shared cells from three historical surfaces. The 2017 median for the South Garage fell from 12.170 to 0.046 m across 2,910 paired cells. The garage west apron and connector dimensions remain approximate. Checked 7,710 route edges and exact preservation of the surviving raw batch geometry after omitting 2,226 source triangles.
- Desktop and mobile production each verified three searchable names, three walkable approaches, four clear samples and six blocking samples. Bad source anchors restore the two earlier candidates. Formatting, 195 JavaScript tests, 12 targeted browser checks, the production build, 325 archive hashes and 257 viewer pins passed. The local ledger has 187 L2 buildings, 333 active L1 buildings, one L2 outdoor group and 12 L1 groups. No commit, push or deployment. [Clinic, garage and office review](docs/university-district-clinic-review-2026-11-26.md).

## 2026-11-25 - Three University District exteriors at L2 (local)

- Adopted Bushnell University at 770 E 11th and the garages at 633 E 12th and 666 E 13th. Restored the retained bridge to 722 E 11th, the open east-wing recess, the west roof of 633 and the open parking bays with street retail at 666. All three source IDs remain searchable. The 633 extension beyond the source terrain uses an extrapolated apron and deck elevation.
- Median roof errors fell at all three buildings on the shared samples from three historic surfaces. Checked 7,710 route edges, 1,506 replaced batch triangles and the exact retained arrays for 83 neighbors. Desktop and mobile production each verified four searchable names, four approaches, four open samples and seven solid samples. A failed district or prerequisite mesh restores the relevant source members.
- Formatting, 195 JavaScript tests, 11 targeted browser checks, the production build and the audit of 323 archive files and 255 viewer pins passed. The local ledger has 184 L2 buildings, 335 active L1 buildings, one L2 outdoor group and 12 L1 groups. No commit, push or deployment. [University District review](docs/university-district-exterior-review-2026-11-25.md).

## 2026-11-25 - Campus loading progress and L2 road vehicles

- Added an accessible campus startup progress bar. It advances with metadata, site packs and scene setup, then clears after the first WebGL frame. The retry panel handles startup failures. Desktop and phone share the same indicator.
- Reviewed and promoted PROP-02 to L2. The four generic bodies have sourced proportions, separate silhouettes, ground-plane tire contacts, matching scaled collision capsules and a regenerated six-kind GLB. All 20 authored parking envelopes passed the fit check. The ledger has 181 L2 buildings, 338 active L1 buildings, one L2 outdoor group, 12 L1 outdoor groups and 21 historical mappings. [Vehicle review](docs/vehicle-l2-2026-11-25.md).
- Formatting, 195 JavaScript tests, production build, asset checks, vehicle export comparison and the mobile loading and error paths passed locally. The clean-map performance test reported 199 draw calls against its old 180 limit. The previous GitHub Pages release also measured 199 draw calls with zero activity colliders. This update is intended for the public GitHub Pages deployment. [Deployment history](https://github.com/williamQ96/open-campus-uo/actions/workflows/pages.yml).

## 2026-11-25 - Outdoor L2 publication checkpoint

- Prepared the current outdoor viewer and evidence for GitHub Pages. The ledger records 181 L2 exteriors, 338 active L1 buildings, 13 L1 outdoor asset groups and 21 historical mappings. The default scene has 519 selectable buildings. [Outdoor ledger](docs/asset-refinement-inventory.md).
- The production build, formatting, 195 JavaScript tests, 26 environment-layer tests, source-media and geography checks, 321 archive files and 251 viewer files passed local verification. The archive and viewer hashes also match the Git index. [GitHub Pages workflow](https://github.com/williamQ96/open-campus-uo/actions/workflows/pages.yml).

## 2026-11-24 - Four Hilyard and West University exteriors at L2 (local)

- Registered Catherine Cornwall Townhouses, Hilyard House, Campus Studios and Bushnell University at 722 E 11th under their existing scene IDs. Rebuilt the Hilyard House courtyard and four-column portico, the townhouses’ raised gallery and western stair, and Campus Studios’ covered parking entry. Several support and opening dimensions are approximate. The 722 skybridge remains a paired review with the neighboring 770 E 11th asset. [Exterior review](docs/hilyard-west-exterior-review-2026-11-24.md).

- Compared eleven paired views and 3,179 common roof cells. The four median roof errors decreased on all three historic grids. All 116 courtyard samples intersect the court surface. Two batches omit 1,803 source triangles and preserve the original vertex data and surviving indices for 86 other members. Checked 7,710 route edges. The ledger has 181 L2 buildings, 338 active L1 buildings, 13 outdoor groups at L1 and 21 historical mappings. [Outdoor ledger](docs/asset-refinement-inventory.md).

- The production build, 195 JavaScript tests, 26 layer tests, 321 archived asset files and 251 viewer hashes passed. Desktop and mobile each verified four searchable names, four walkable approaches, five open samples and 22 blocking support samples. Separate anchor, terrain and GLB failure checks restored all four source shapes. The current and preceding assets re-exported byte for byte. The first 46-case Playwright run passed 44 cases. After importing the shared census constant and correcting the stair-marker offset assertion, all four cases in the two affected files passed. No commit, push or publication.

## 2026-11-24 - Six street-verified exteriors at L2 (local)

- Rebuilt 1951 Onyx Alley, 1772 Hilyard, Spencer Apartments, Eugene Institute of Religion, 1010–1020 E 18th and 1010 E 20th under their existing scene IDs. The E 18th brick building has independent east and west entrances. Three parking areas remain open below the modeled roofs and upper floors. Some concealed openings, support dimensions and thresholds are approximate. [Exterior review](docs/treated-roof-exterior-review-2026-11-24.md).

- Compared 14 paired views and 1,862 common roof cells. Lane County median error decreased on all six roofs. The 2013–15 archive median increased on five. Three batches omit 1,238 source triangles and preserve the original vertex data and indices for 158 other members. Checked 7,710 route edges. The local ledger has 177 L2 buildings, 342 active L1 buildings, 13 L1 outdoor groups and 21 historical mappings. [Outdoor ledger](docs/asset-refinement-inventory.md).

- Built production and passed 195 JavaScript tests, 26 layer tests, 319 archive checks, 249 viewer pins and 44 selected Playwright tests. Desktop and mobile each verified seven walkable entrances, three open parking samples and 12 solid support samples. Source anchor, terrain and GLB failures separately restored the earlier exterior and roof ranges. Staged and adopted GLB and descriptor bytes match. No commit, push or publication.

## 2026-11-24 - Seven additional Fairmount Boulevard exteriors at L2 (local)

- Registered 1705, 1799, 1834, 1892, 1925, 2055 and 2094 Fairmount under their existing scene IDs. Rebuilt the 1799 butterfly roof, solar array and clear overhang, the 1892 alley balcony and street entrance cover, and the 1925 stepped roof and clerestory. The 1667 frontage is still screened and remains L1. Some dimensions and openings on the seven adopted houses are approximate. [Exterior review](docs/fairmount-residential-exterior-review-2026-11-24.md).
- Compared 15 paired views and 885 shared roof cells. The median error decreased at all seven roofs against both historical surfaces. At 2055, the 13 newly covered 2017 samples retain high tree returns. The source batch omits 1,686 triangles and preserves exact vertex data and indices for 50 other members. Checked 7,710 route edges. The scene has 519 selectable buildings, 350 source-batch members and 13 independent context roof treatments. The ledger has 171 L2 buildings, 348 active L1 buildings, 13 L1 outdoor groups and 21 historical mappings. [Outdoor ledger](docs/asset-refinement-inventory.md).
- The production build, 195 JavaScript tests, 26 layer tests, 317 archive checks and 247 viewer hashes passed. Desktop and mobile production confirmed seven searchable entrances, clear covered space and solid supports. Independent anchor, terrain and GLB failures restore the seven source ranges. The earlier Fairmount export remains byte-identical. The 36-case Playwright run passed 34 cases. Two older fallback tests still expected the previous batch counts. After correcting them, both files passed all four tests on rerun. No commit, push or publication.

## 2026-11-24 - Nine East Broadway and Orchard exteriors at L2 (local)

- Rebuilt 652, 659, 686 and 782 E Broadway, 1432, 1505, 1838 and 2059 Orchard Street, and 1468–1476 Orchard Alley under their existing scene IDs. The 1432 side gallery, Orchard Alley parking bays and 1505 courtyard retain clear ground-level approaches. Door, stair, equipment and planting dimensions are approximate where the imagery does not resolve them. [Exterior review](docs/broadway-orchard-exterior-review-2026-11-24.md).
- Compared 19 paired views and 2,882 shared roof cells. All nine median roof errors decreased against both dated surfaces. Four batches omit 1,948 source triangles and retain exact vertex data and indices for 135 neighbors. Checked 7,710 route edges. The viewer has 519 selections, 357 source-batch members and 13 context roof treatments. The ledger has 164 L2 buildings, 355 active L1 buildings, 13 L1 outdoor groups and 21 historical mappings. [Outdoor ledger](docs/asset-refinement-inventory.md).
- The production build, 195 JavaScript tests, 26 layer tests, 315 archive checks, 245 viewer hashes and 34 selected Playwright cases passed. Desktop and mobile production checks verified address search, nine entries, open passages and support collision. Three independent source-anchor, terrain and mesh failure checks restored all nine source ranges. Franklin Complex and Villard–Garden re-exports remain byte-identical. No commit, push or publication.

## 2026-11-24 - Womack Hall and the connected Franklin storefronts at L2 (local)

- Rebuilt Womack Hall at 850 Franklin with four facade levels, paired openings, low northern wings and an open drive canopy. Rebuilt 1920–1960 Franklin with linked roof decks, raised market and pharmacy fronts, and four walkable shop entrances under the existing single scene ID. Some openings, plaza-side details and canopy dimensions are approximate. [Exterior review](docs/franklin-complex-exterior-review-2026-11-24.md).
- Compared five render pairs, 4,181 common 2017 cells and 4,180 common 2013–15 cells. Both buildings moved closer to both dated surfaces at the median. The two affected batches omit 1,372 source triangles and preserve 79 neighboring members. Checked 7,710 route edges. The local viewer retains 519 selections, 366 source-batch members and 13 context roof treatments. The ledger has 155 L2 buildings, 364 active L1 buildings, 13 L1 outdoor groups and 21 historical mappings. [Outdoor ledger](docs/asset-refinement-inventory.md).
- The shared entrance builder accepts additional named approaches and opt-in glazed double doors. Previous Franklin and Bardell re-exports match their adopted files byte for byte. Desktop and mobile production verified five separate approaches, thresholds, name search, portico column collision and the clear path between columns. Source-anchor, terrain and mesh fallbacks restored both original buildings. The production build, 195 JavaScript tests, 26 layer tests, 313 archive checks, 243 viewer hashes and 31 selected Playwright cases passed. No commit, push or publication.

## 2026-11-24 - Six Franklin Boulevard commercial exteriors at L2 (local)

- Registered 1675, 1809, 1895, 1917, 1933 and 2091 Franklin Boulevard under their existing scene IDs and municipal addresses. Rebuilt 1809's green fascia and striped covers, 1895's 2024 frontage, 1917's tilted solar array, 1933's recessed roof well and the open fuel canopy at 2091. Some openings, support dimensions and thresholds are approximate. [Exterior review](docs/franklin-boulevard-exterior-review-2026-11-24.md).
- Compared 12 pairs of street and roof views and 1,555 common roof cells. All six median roof errors decreased against both dated surfaces. The four affected batches omit 1,422 triangles and preserve the source vertex data and indices for 72 neighbors. Checked 7,710 route edges. The scene retains 519 selectable buildings, with 368 source-batch members and 13 separate context roof treatments. The outdoor ledger now has 153 L2 buildings, 366 independent L1 buildings, 13 L1 outdoor groups and 21 historical mappings. [Outdoor ledger](docs/asset-refinement-inventory.md).
- The production build, 195 JavaScript tests, 26 layer tests, 311 archive checks, 241 viewer hashes and 29 selected Playwright tests passed. The three Franklin tests also passed in a focused rerun. Desktop and mobile production checks verified search, entrance thresholds and approaches, both canopy passages, column collision and the three source-anchor, terrain and mesh fallbacks. Stage and adopted GLB and descriptor bytes match. No commit, push or publication.

## 2026-11-24 - Six Bardell Avenue exteriors at L2 (local)

- Registered 3324, 3330, 3336, 3344, 3345 and 3355 Bardell Avenue under their existing scene IDs. Rebuilt 3324's raised gabled entry and two garage bays, 3330's paired doors, 3336's light west roof, 3344's pale garage gable, 3345's three garage bays and 3355's arched entry transom. Some opening dimensions, obscured roof seams and thresholds are approximate. [Exterior review](docs/bardell-avenue-exterior-review-2026-11-24.md).
- Compared 12 paired views and 1,608 common roof cells. Median errors decreased for every house against both dated surfaces. Newly covered edges at 3324 include canopy returns. Verified removal of 2,438 source triangles from one batch, preserved source vertex data and indices for 19 neighbors, and checked 7,710 route edges. The preview has 519 selectable buildings, 374 source-batch members and 13 separate roof treatments. The outdoor ledger has 147 L2 buildings, 372 independent L1 buildings, 13 L1 outdoor groups and 21 historical mappings. [Outdoor ledger](docs/asset-refinement-inventory.md).
- The production build, 195 JavaScript tests, 26 layer tests, 309 archive checks, 239 viewer hashes and all 26 selected Playwright tests passed. The browser run included both Bardell cases and took 4.2 minutes with a 120-second timeout per test. Stage and adopted asset bytes match. Desktop and mobile production checks verified six search names, entrance thresholds and approach points, facade snapping and porch-pier collision. Fallback checks passed for a shifted source anchor, a mismatched heightfield hash and an invalid GLB with a valid hash. The changes remain local pending publication.

## 2026-11-24 - Six Villard Street exteriors at L2 (local)

- Registered 1401, 1599, 1637, 1801, 1969 and 1979 Villard Street under their existing scene IDs. Rebuilt the 1401 metal screen and parapet, the 1599 alley-side double garage, the 1637 picture window and entry, the 1801 crossing ridges, the open 1969 full-width porch and the 1979 overlapping gables and bright rear roof. Some openings, concealed finishes and thresholds are approximate. [Exterior review](docs/villard-street-exterior-review-2026-11-24.md).
- Compared 15 paired views and 946 shared roof cells against two dated surfaces. All six median errors improved for both periods. The older upper-tail error at 1979 increased slightly, and newly covered 1599 edges retain tree returns. In the isolated replacement, 1,576 triangles across two batches are removed while all 94 neighbors retain their source vertex data and indices. Checked 7,710 route edges, six entrances and the 1969 porch collision. The scene has 519 selectable buildings, 380 source-batch members and 13 separate roof treatments. The ledger counts 141 L2, 391 independent L1 and 21 historical mappings. [Outdoor ledger](docs/asset-refinement-inventory.md).
- Stage and adopted descriptors match. Shared roof zones now accept individual finish colors. Re-exported the Fairmount Boulevard, Garden Avenue, Villard–Garden and East Campus housing packages with byte-identical descriptors and GLBs. The production build, 195 JavaScript tests, 26 layer tests, 307 archive checks and 237 viewer hashes passed. Of 24 selected browser tests, 23 passed in the parallel run. The campus-frontage fallback test exceeded its 60-second timeout there and passed on an isolated rerun in 24.5 seconds. Desktop and mobile production checks also passed, including all three fallback conditions. No commit, push or publication.

## 2026-11-24 - Five Garden Avenue exteriors at L2 (local)

- Registered 1848, 1901 and 1976 Garden Avenue plus the north and south buildings at Millrace Gardens under their original scene IDs. Millrace Gardens uses one municipal address and two searchable buildings with independent entries. Rebuilt the three front gables at 1848, the west stair and approach at 1901, and two groups totaling 140 modeled solar modules at 1976. The facade behind trees, most entrance dimensions and the individual panel sizes remain approximate. The rear office at 1907 still needs a usable elevation reference and stays L1. [Exterior review](docs/garden-avenue-exterior-review-2026-11-24.md).
- Compared eleven paired model viewpoints and two elevation dates at 1,855 shared roof cells. All five median errors improved against both dated surfaces. The two source batches replace 1,186 triangles. The isolated check preserves 19 neighboring members and exact surviving vertex data. Checked 7,710 route edges, five walkable entries and the open passage between buildings. The scene has 519 selections, 386 source-batch members and 13 separate roof treatments. The outdoor ledger has 135 L2 entries, 397 independent L1 entries and 21 historical mappings. [Outdoor ledger](docs/asset-refinement-inventory.md).
- Stage and adopted hashes match. The fixed-precision roof clipping handles mixed geometry collections. Villard–Garden, East Campus housing and Fairmount Boulevard re-exported with byte-identical GLBs. The production build, 195 JavaScript tests, 26 layer tests, 22 targeted browser tests, 305 archive checks and 235 viewer hashes passed. Desktop and mobile production smoke checks confirmed selection and collision. All three fallback conditions passed. No commit, push or publication.

## 2026-11-24 - Seven Fairmount Boulevard exteriors at L2 (local)

- Registered 1610, 1720, 1740, 1780, 1800, 1820 and 1956 Fairmount Boulevard under their existing scene IDs. Rebuilt the individual roof intersections, the 1780 open garage and the 1820 recessed porch. The 1956 build uses the two shallow roof heights seen in 2020 street imagery and the 2024 aerial. Several openings, thresholds and garage dimensions remain approximate. [Exterior review](docs/fairmount-boulevard-exterior-review-2026-11-24.md).
- Compared 14 paired views and two elevation dates at 970 shared roof cells. All seven roof error medians improved against the 2017 grid. The 1820 upper-tail error is larger against the older returns. The two source batches omit 1,089 triangles, preserving 93 neighboring members. Checked 7,710 route edges and the open garage footprint. The local scene has 519 selections and 391 source-batch members. The outdoor ledger has 130 L2 entries, 402 independent L1 entries and 21 historical mappings. [Outdoor ledger](docs/asset-refinement-inventory.md).
- Stage and adopted hashes match. The precision change for rotated roofs was verified by byte-for-byte re-exports of the Villard–Garden and East Campus housing packages. The production build, 195 JavaScript tests, 26 layer tests, 20 targeted browser tests, 303 archive checks and 233 viewer hashes passed. Desktop and mobile production checks verified the seven entries and all three fallback conditions. No commit, push or publication.

## 2026-11-24 - Six East Campus housing exteriors at L2 (local)

- Registered 1841 E 15th, 1602 and 1778 Villard, 1795 and 1848 Moss, and 1800 Columbia under their existing scene IDs and university building numbers. The models recover distinct gables, porch structures, the 1778 dormer and garage, and the 1848 chimney and porch trim. The modeled entrances have estimated dimensions, and 1848's porch uses a historical view where the 2024 image is obstructed. The temporary fence at 1778 remains outside the building geometry. [Exterior review](docs/east-campus-housing-exterior-review-2026-11-24.md).
- Checked 12 paired views, two elevation dates across 583 common roof cells, and 7,710 route edges. The six 2017 roof error medians improved, and the garage has separate collision. The three source batches omit 1,178 triangles while retaining 54 neighboring members. The scene has 519 selections, 398 source-batch members and 13 separate roof treatments. The ledger has 123 L2 entries, 409 independent L1 entries and 21 historic mappings. [Exterior ledger](docs/asset-refinement-inventory.md).
- Verified desktop and mobile production search and entrances, three production fallbacks, identical stage and adopted hashes, and an unchanged repeat export of the prior Alder–Millrace GLB. The production build, 195 JavaScript tests, 26 layer tests, 24 targeted browser tests, 301 archived asset checks and 231 viewer hashes passed. No commit, push or publication.

## 2026-11-24 - Alder and Millrace apartment exteriors at L2 (local)

- Rebuilt 1915 Alder Street, Hess Apartments and Millrace Apartments under their original scene IDs. Registered the walls to state outlines and municipal addresses, then modeled the brick entry, Hess parking opening and balcony levels, and the Millrace galleries and patio screens from dated street references. The three roof forms retain the fitted eave and ridge elevations. Rear openings, thresholds and smaller dimensions are approximate. [Exterior review](docs/alder-millrace-exterior-review-2026-11-24.md).
- Checked six paired views, 7,710 route edges, three street approaches and the reopened Hess bay. Removed 484 pinned triangles and verified the surviving attributes, indices and IDs of all 113 neighboring batch members. The viewer has 519 selections, 404 source-batch members, 14 separate roof treatments and 139 roads. The outdoor ledger has 117 L2 entries, 415 independent L1 entries and 21 historic mappings. [Outdoor ledger](docs/asset-refinement-inventory.md).
- The production desktop and mobile checks found the three buildings by name and verified all three fallbacks for source anchors, terrain and mesh bytes. Repeat exports matched both hashes. The production build, 195 JavaScript tests, 26 layer tests, 299 archived asset checks and 229 viewer hashes passed. All 22 targeted browser cases passed across two runs after the search assertion was changed to use the viewer's supported name query. No commit, push or publication.

## 2026-11-24 - Registered outdoor planting at four campus sites (local)

- Added eleven original inventory-positioned trees at Knight Campus, Kalapuya Ilihi and Oregon Hall. Updated the Gerlinger Japanese maple and Katsura and the EMU elm to the recorded stems and dimensions. Removed six conflicting context trees and one unsupported pilot tree on the Gerlinger lawn. Unknown species at Knight Campus use generic deciduous crowns, and the modeled spreads and heights remain approximate. [Outdoor planting review](docs/outdoor-tree-registration-2026-11-24.md).
- Checked 23 aerial windows and 17 confirmed surface-contact cases. This batch resolves seven of those cases. The eleven new trees clear their adjacent building meshes and the 7,710 active route edges. The runtime census has 273 pilot and 270 context source trees, plus eleven newly authored site trees and the existing Moss Street oak. Building and paving surfaces were reconciled across the three changed exports. Twelve coplanar Jaqua triangles have new diagonals with identical surface coverage.
- Verified five paired views, 519 selectable buildings and all matching entrance records, desktop and mobile production, three fallbacks, repeat exports and 227 viewer pins. Production build, 195 JavaScript tests, 26 layer tests and 297 asset checks passed. All 19 browser cases passed across two runs after the Oregon/Jaqua tree-count assertion was updated for the second omitted source tree. The vegetation groups remain L1, and the outdoor ledger has 114 L2 entries. No commit, push or publication.

## 2026-11-24 - Six Villard and Garden residential exteriors at L2 (local)

- Split three shared source masses into six separately registered buildings. Four houses on Villard Street gain their own roof sections, doors and garages. The two Garden Avenue apartments retain distinct forms with an exterior stair at 1923 and projecting gables and river balconies at Treetops. Obscured details, thresholds and some opening dimensions are approximate. [Exterior review](docs/villard-garden-exterior-review-2026-11-24.md).
- Replaced 1,800 pinned triangles across three batches and verified the retained attributes, indices and 104 batch neighbors. The scene has 519 selections, 407 source-batch members, 139 roads, 550 procedural trees and 17 separate roof treatments. The outdoor ledger has 114 L2 entries, 418 independent L1 entries and 21 historic mappings. The vegetation census now records 274 pilot trees and 276 context trees. [Outdoor ledger](docs/asset-refinement-inventory.md).
- Checked seven paired views, 2,749 historical roof rays, 7,710 route edges, six approachable gates and three reopened collision points. Desktop, mobile and three production fallback cases passed. Repeat export, production build, 195 JavaScript tests, 26 layer tests, 297 archived assets and 25 targeted browser cases passed. No commit, push or publication.

## 2026-11-24 - Chi Omega and Delta Delta Delta exteriors at L2 (local)

- Split the combined roof candidate into two address-registered exteriors using state outlines, tax lots, the 2024 aerial and dated street views. Delta Delta Delta retains `roof-c85e8e54`. Chi Omega has its own `state-1841241` selection. The models include the Delta Delta Delta south porch and lower back wing and Chi Omega's crossing gables, terrace, stone entry and bay windows. Minor opening dimensions, obscured details and thresholds are approximate. [Exterior review](docs/chapter-house-exterior-review-2026-11-24.md).
- The viewer installs both buildings together after validating the split and removes 880 pinned source triangles. Retained batch indices and attributes match. The scene has 516 selections, 410 source-batch members, 139 roads, 550 trees and 17 separate roof treatments. The outdoor ledger has 108 L2 entries, 421 independent L1 entries and 21 historical mappings. [Outdoor ledger](docs/asset-refinement-inventory.md).
- Checked six paired views, 1,824 roof samples, 7,710 route edges, both approaches and two reopened passage probes. Tested desktop and mobile selection, three production fallbacks and the invalid split description fallback. Repeat export, production build, 195 JavaScript tests, 26 layer tests, 295 archived asset checks and 225 viewer hashes passed. All 61 targeted browser cases passed across two runs. The Lawrence comparison test passed on rerun after its expected selection count was updated for the new split. No commit, push or publication.

## 2026-11-24 - Seven campus-neighbor exteriors at L2 (local)

- Adopted Coho Townhouses South, Pi Kappa Alpha House, Christus House, St. Thomas More Newman Center, Hayward House, Aldersgate and The 1840 under their original IDs. The models reconstruct the Newman mansard and four street-facing hoods, the Coho end gable, gallery stairs and parking recesses, and the stepped courtyard wings. Dimensions of minor openings, rear elevations and thresholds remain approximate. [Exterior review](docs/campus-neighbor-exterior-review-2026-11-24.md).
- Replaced 1,656 pinned triangles across four context batches. Preserved remaining attributes, indices and all 515 selections. The default scene has 411 source-batch members, 139 roads, 550 trees and 17 separate roof treatments. The outdoor ledger has 106 L2 entries, 422 independent L1 entries and 21 historical mappings. [Outdoor ledger](docs/asset-refinement-inventory.md).
- Passed 14 paired view checks, 11,779 roof rays, 7,710 route checks, seven approach checks, a Hayward exterior-interior round trip and three production fallbacks. Repeat export, production build, 195 JavaScript tests, 26 layer tests, 293 archive hashes, 223 viewer hashes and 18 targeted browser tests passed. No commit, push or publication.

## 2026-11-24 - Five residential exteriors at L2 (local)

- Adopted The Lewis, The Clark, Student Manor Apartments, Royal Terrace and the north row of Coho Townhouses. The viewer uses their municipal addresses and original selection IDs. The models add window bands, entry canopies, balconies and metal bay cladding. Royal Terrace has a covered connection, open court, stair and fountain. Clark shares property photography with Lewis, so several side elevations and opening positions are approximate. [Residential review](docs/residential-exterior-review-2026-11-24.md).
- Replaced 1,256 pinned triangles across two context batches. Kept all five fitted roofs and the surviving source attributes and indices. The default scene shows 515 selectable buildings, 418 source-batch members, 139 roads, 550 trees and 24 separate context roof treatments. The ledger has 99 L2 entries, 429 independent L1 entries and 21 historical mappings. [Outdoor ledger](docs/asset-refinement-inventory.md).
- Verified nine paired views, 10,102 roof rays, 7,710 route edges, seven modeled approaches and three production fallbacks. The production build, 195 JavaScript tests, 26 layer checks, 291 archive checks, 221 viewer pins, 15 targeted browser tests and repeat export passed. No commit, push or publication.

## 2026-11-24 - Annex, Rainier and office exteriors at L2 (local)

- Rebuilt UO Annex, Rainier Building, 1311 Franklin, University Business Operations Center and 1715 Franklin while keeping their selection IDs. The replacements include the Annex hip roof, Rainier's raised roof volume, the operations center arch and storefront, and the two Franklin properties' distinct roof forms. Openings, unphotographed materials and some roof transitions are approximate. [Exterior review](docs/office-exterior-review-2026-11-24.md).
- Removed 2,882 pinned triangles across five context batches. The loader records appended facade triangles when translating retained source ranges, supporting the earlier Alder facade and the office package together. The 1311 Franklin roof recipe returns if the office package fails. The runtime has 29 earlier roof records, 515 selectable buildings, 423 source batch members, 139 road segments and 550 trees. The ledger has 94 L2 entries, 434 independent L1 entries and 21 historical mappings. [Outdoor ledger](docs/asset-refinement-inventory.md).
- Checked 12 paired views, 7,348 roof probes, two arch rays, 7,710 route edges, six modeled approaches, twelve collision probes and three production fallbacks. The production build, 195 JavaScript tests, 26 layer checks, 289 archived asset checks, 17 targeted browser tests and repeat export hashes passed. No commit, push or publication.

## 2026-11-24 - Four facilities and the Romania exterior at L2 (local)

- Rebuilt CPFM Warehouse and Shops, both Facilities Services Quonsets, CPFM Administration and the Romania Warehouse and Showroom. All five retain their selection IDs with registered names. The models distinguish the shallow ridge, three Quonset arches and Romania's upturned showroom roof, boarded lower glazing and warehouse bays. Doors, minor roof junctions and changes from current construction remain approximate. [Exterior review](docs/facilities-exterior-review-2026-11-24.md).
- Replaced five pinned spans totaling 2,070 triangles across three source batches. Full exterior packages now install before the separate roof recipe. The other 30 roof records remain available, and the earlier Recycling Quonset roof returns if the new package is rejected. The default scene has 515 selectable buildings, 428 source-batch members, 139 road segments and 550 trees. The ledger now has 89 L2 entries, 439 independent L1 entries and 21 historical mappings. [Outdoor ledger](docs/asset-refinement-inventory.md).
- Checked 13 paired views, 13,700 historical roof probes, 7,710 route edges, six modeled approaches, fourteen collision points and three production fallbacks. Desktop and mobile search, retained source indices and vertex arrays, repeated exports and production asset hashes passed. The production build, 195 JavaScript tests, 26 layer checks, 287 archived asset checks and 21 targeted browser tests passed. No commit, push or publication.

## 2026-11-24 - Health Services, Power Station, Riley, Tennis and Alder exteriors at L2 (local)

- Rebuilt five exteriors and kept all five selection IDs. Registered four university building names. Health Services has its brick addition and two open courts, Central Power Station its roof tiers and north annex, Riley its sunken court, the tennis center two roof ridges and Alder an open six-column porch. The new health wing height, power facade orientation, exact entry dimensions and some facade details are estimated. Part of Riley extends beyond the walkable area. [Exterior review](docs/campus-frontage-exterior-review-2026-11-24.md).
- Replaced 2,262 pinned batch triangles and checked the surviving vertex arrays and indices. A late source mismatch keeps the preceding campus loaded and retains the old Alder facade as a separate mesh if it cannot merge after the roof update. The default scene has 515 selectable buildings, 433 source-batch members, 139 road segments and 550 trees. The outdoor ledger contains 84 L2 entries, 444 independent L1 entries and 21 historical mappings. [Outdoor ledger](docs/asset-refinement-inventory.md).
- Reviewed 30 before-and-after view pairs, 7,768 historic roof probes, 7,710 route edges, six modeled approaches and twelve collision points. Production desktop and mobile checks and three rollback cases passed. Repeated exports and production asset hashes match. The production build, 195 JavaScript tests, 26 layer checks, 285 archived asset checks and 14 targeted browser tests passed across runs. The historical Alder test loads its comparison scenes sequentially. No commit, push or publication.

## 2026-11-24 - Hayward Field and Canterbury Court exteriors at L2 (local)

- Rebuilt Hayward as the open stadium with a U-shaped canopy, 76 timber ribs, stepped stands, field, nine-lane track and a 57.51 m tower. Retained the stadium ID, moved two overlapping source meshes into its history and kept Columbia Hall selectable under its registered ID. Height details except the tower anchor remain estimated. [Exterior review](docs/hayward-canterbury-exterior-review-2026-11-24.md).
- The stadium removes 600 pinned east-stand triangles and twenty generated trees only on successful adoption. Other batch attributes, retained indices and tree indices match. Canterbury gains stucco, two window rows, entry panels and a railed ramp. It retains the open courtyard and existing estimated approach. The other thirty context-roof records compare exactly. The ledger has 79 L2 entries, 449 independent L1 entries and 21 historical mappings. The default scene has 515 selectable buildings, 437 batch members, 139 road segments and 550 trees. [Outdoor ledger](docs/asset-refinement-inventory.md).
- Reviewed nine paired views, 7,710 route edges, canopy and tower rays, two stadium approaches and eight collision points. Desktop and mobile production checks and four stadium fallbacks passed. Repeated exports match, as do the production build and archived model pins. The production build, 195 JavaScript tests, 26 layer checks, 283 archived file checks and 57 browser tests passed across targeted and regression runs. The affected tests use the updated selection and tree counts. No commit, push or publication.

## 2026-11-24 - Clinical Services, natural history museum, Outdoor Barn and Agate Hall exteriors at L2 (local)

- Rebuilt four exteriors under their existing IDs. Clinical Services has a high central roof and sloping east wings. The museum has pitched timber fronts and an open entry porch. The Barn has its rotated roof and modeled solar footprint. Agate Hall is now named and has its long hipped roof, six skylights, south annex and arched west entrance. Exact doors, opening spacing, panel division and site details remain approximate. [Exterior review](docs/public-building-exterior-review-2026-11-24.md).
- Replaced 962 pinned Agate triangles, preserving the surviving batch indices and original vertex arrays. Older illustrative layers remain available during fallback and the provisional Agate view keeps its former test baseline. The local scene has 517 selectable buildings, 438 source-batch members and 139 road segments. The ledger has 77 L2 entries, 453 independent L1 entries and 19 historical mappings. [Outdoor ledger](docs/asset-refinement-inventory.md).
- Checked 22 views, 5,933 historical roof samples, six skylight rays, 7,710 route edges, six walkable modeled approaches and ten collision points. The desktop and mobile production runs and three rollback cases passed. Draft, repeated and production exports match byte for byte. Production build, 195 JavaScript tests, 26 layer checks, 281 archived asset checks and nine targeted browser tests passed. No commit, push or publication.

## 2026-11-24 - Northsite studios and 1600 Millrace exteriors at L2 (local)

- Rebuilt the three Fine Arts Studios and 1600 Millrace Drive under their existing selection IDs. The studios use shallow roof planes, four glazed monitors per roof, two courts and two covered passages. The Ceramics asset includes the open Kiln shelter with its own roof and posts. The Millrace office uses the curved glazed entry, brick bands and main roof tiers. Exact window spacing, some rooftop equipment and minor ground details remain approximate. [Exterior review](docs/northsite-millrace-exterior-review-2026-11-24.md).
- Replaced four pinned source ranges totaling 1,444 triangles and preserved the remaining vertex attributes and index order. The scene keeps 517 selectable buildings, including 439 source-batch members, and 139 road segments. The ledger now has 73 L2 entries, 457 independent L1 entries and 19 historical mappings. [Outdoor ledger](docs/asset-refinement-inventory.md).
- Reviewed 22 paired views, 2,736 paired hits among 2,960 eligible roof samples, three skylight rays, 7,710 route edges, six walkable approaches and nine collision probes. Desktop and mobile selection, three complete production fallbacks and three byte-identical rebuilds passed. The production build, 195 JavaScript tests, 26 layer checks, 279 archived asset checks and eight targeted browser tests passed across runs. The draw-call regression now waits for focus to return from the settings dialog and confirms the two-draw reduction. No commit, push or publication.

## 2026-11-24 - Knight Campus Buildings 1 and 2 exteriors at L2 (local)

- Rebuilt both buildings under the existing selection IDs. Building 1 uses two wings, folded glass panels, a millrace court and the tied-arch crossing. Building 2 uses completed photos for the metal shades, offset west terraces, penthouse and glazed millrace crossing. The roof of Building 1, detailed bridge levels and water-bank geometry remain approximate. Lewis remains a separate coverage gap at the south end of the Franklin bridge. [Exterior review](docs/knight-campus-exterior-review-2026-11-24.md).
- Retired the redundant southeast roof of Building 1 and its 222 pinned source triangles. The outdoor ledger has 69 L2 entries, 461 independent L1 entries and 19 historical mappings. The local default scene has 517 selectable buildings, including 443 in source batches, and 139 road segments. [Exterior ledger](docs/asset-refinement-inventory.md).
- Reviewed 23 paired views, 7,710 route edges, 6 walkable approaches, 8 collision probes and 4 soffit rays. Desktop and mobile selection, three production fallbacks, and three byte-identical re-exports passed. Production build, 195 JavaScript tests, 26 layer checks, 277 archived file checks and 57 browser tests passed across the targeted and regression runs. Made the shared clipping helper accept point and line intersections and verified corner, edge and area cases. No commit, push or publication.

## 2026-11-24 - Northeast science complex exteriors at L2 (local)

- Rebuilt Onyx Bridge, Cascade Annex East, Klamath, Huestis, Deschutes, Streisinger and Willamette. The Onyx selection includes the low Cascade Annex West, and the east annex uses its original scene ID with campus record B0028B. The graded paths use disjoint ground envelopes and supports below the bridge. Huestis follows the post-renovation exterior, with an estimated roof equipment height. [Exterior review](docs/northeast-science-exterior-review-2026-11-24.md).
- Removed three pinned spans containing 1,656 triangles from a shared batch and retired three redundant shapes. The old Pacific alias stays available if the corrected Pacific has not loaded. The ledger now has 67 L2 entries, 464 independent L1 entries and 18 historical mappings. Production has 518 selectable buildings, including 444 source-batch members, and 139 road segments. [Exterior inventory](docs/asset-refinement-inventory.md).
- Reviewed 25 paired views, 7,447 matched roof samples, 7,710 route edges, 15 walkable approaches and 14 collision probes. Desktop and mobile selection and four production rollback cases passed. The final export matched across six consecutive rebuilds. The production build, 195 JavaScript tests, 26 layer checks, 275 archived asset pins and nine targeted browser tests passed across runs. Changes remain local with no commit, push or publication.

## 2026-11-24 - PLC, Lokey Education and Tykeson exteriors at L2 (local)

- Rebuilt UO 008, 007, 041 and 103 under their existing scene IDs. PLC has three roof heights, an elevated east court and a lower south court. Lokey has separate A/B and C records with pitched wings, the lower connection and the C porch. Tykeson has the brick, terra-cotta and glass volumes, a stepped top and the west terrace. Its high roof datum is estimated from the section and completed views. [Exterior review](docs/plc-lokey-tykeson-exterior-review-2026-11-24.md).
- Registered Lokey C and removed four anchored spans totaling 2,274 triangles from an existing batch. PLC and Lokey A/B absorb three old meshes with their history retained. The outdoor ledger has 60 L2 entries, 474 independent L1 entries and 15 historical mappings. The default has 521 selectable buildings, including 447 source-batch members. [Outdoor ledger](docs/asset-refinement-inventory.md).
- Reviewed 24 before-and-after render pairs, 3,765 paired roof samples, 7,710 route edges, 13 modeled entrances and 14 collision probes. Checked desktop and mobile selection, three atomic rollback scenarios and byte-identical re-export. Production build, 195 JavaScript tests, 26 environment checks, 273 archived file checks and 56 browser checks passed across the targeted suite and campus regressions. Earlier façade experiments use their corresponding baseline and keep test captures outside the historical gallery. No commit, push or publication.

## 2026-11-24 - Friendly, Collier and McKenzie exteriors at L2 (local)

- Registered UO 009, 081 and 030 to the 2024 aerial and historical surface under their existing IDs. Friendly represents its pre-renovation exterior with two west porticoes and a layered roof. Collier has an open east porch, bays, bracketed eaves and lower additions. McKenzie's south arcade, stepped roof and east court follow the surveyed building and graded site. Fine façade, landscape and threshold dimensions remain approximate. [Exterior review](docs/friendly-collier-mckenzie-exterior-review-2026-11-24.md).
- Reviewed twenty paired views and 3,159 common roof hits against the design raster. Verified 7,710 route edges, eight modeled approaches, twelve collision probes, desktop and mobile selection, two atomic rollback cases and byte-identical re-export. The production build, 195 JavaScript tests, 26 environment checks, 271 archived asset checks and eleven targeted browser checks passed across runs. Updated older porch studies to use the preceding model and registered new Collier collision probes.
- The outdoor ledger has 56 L2 entries, 481 independent L1 entries and 12 historical mappings. The scene has 524 selectable buildings, including 451 source-batch members. The next registration screen identifies split legacy meshes at PLC and Lokey A/B, a separate candidate for Lokey C and a Tykeson placeholder. Changes remain local with no commit, push or publication. [Outdoor inventory](docs/asset-refinement-inventory.md).

## 2026-11-24 - Lillis complex and Computing Center exteriors at L2 (local)

- Rebuilt UO 002, 003, 022, 034 and 039. Restored the historic court entrances and raised roof wings, the Chiles arched south projection, Lillis's curved rotunda and solar glazing, and the Computing Center front recess. The courtyard includes planters, two lamps and three campus-inventory trees. Thresholds, glass and roof details remain approximate. [Exterior review](docs/lillis-complex-exterior-review-2026-11-24.md).
- Kept the five named scene IDs. Registered Chiles at UO 002 and divided the former shared Peterson mesh where the complex plans distinguish the buildings. Retained Computing Center as one exterior and retired the 302 pinned triangles of the former Lillis east-wing mesh. The outdoor ledger now has 53 L2 entries, 484 independent L1 entries and 12 historical mappings. The default viewer has 524 selectable buildings, including 451 source-batch members. [Exterior inventory](docs/asset-refinement-inventory.md).
- Reviewed 19 paired views, 5,233 eligible roof rays and a 2,498-ray matched subset against the historical modeling raster. Checked 7,710 route edges, nine modeled entries, thirteen collision points, desktop and mobile selection, three atomic fallback cases and byte-identical re-export. The production build, 195 JavaScript tests, 26 environment checks, 269 asset pins and 54 targeted browser checks passed across runs. Updated the scene-count fixtures and the Anstett court test. Changes remain local with no commit, push or publication.
- Screened the Friendly, Collier and McKenzie outlines and dated reference elevations for subsequent exterior work. Friendly's current construction is documented separately from the surveyed pre-work envelope. [Exterior refinement plan](docs/exterior-refinement-plan.md).

## 2026-11-24 - Oregon Hall and Jaqua exteriors at L2 (local)

- Rebuilt UO 042 and 067 under their existing IDs from campus maps, 2024 aerial imagery, the historical surface and architectural photos. Oregon Hall has a recessed entry arcade, balcony, north terrace and raised planter. Jaqua has a registered glazed perimeter, braced upper frame, two approaches and a modeled reflecting pool. Removed one pinned procedural tree rooted within the Jaqua walls. Thresholds, glazing, roof fittings and landscape dimensions remain approximate. [Exterior review](docs/oregon-jaqua-exterior-review-2026-11-24.md).
- Inspected nineteen paired views and 2,043 common roof sample hits. Median differences from the modeling raster changed from 0.101 to 0.028 m on the Oregon deck subset and from 1.422 to 0.218 m on the Jaqua roof subset. Verified 7,710 route edges, eleven collision probes, five walkable gates, desktop and mobile selection, three group fallbacks, retained batch attributes and byte-identical exports. The production build, 195 JavaScript tests, 26 layer checks, 267 archived asset pins and fifteen targeted browser checks passed across runs. The planting census fixtures reflect the one omitted tree, and the sports-package fallback now compares against its own same-scene baseline.
- The local outdoor ledger has 48 L2 entries, 490 independent L1 entries and 11 historical mappings. The scene has 525 selectable buildings, including 452 in source batches. The next registration screen finds that the old Peterson mesh spans three Lillis complex outlines and the old Chiles mesh primarily follows the Computing Center. Changes remain local with no commit, push or publication. [Exterior refinement plan](docs/exterior-refinement-plan.md).

## 2026-11-24 - Carson Hall and Living-Learning Center exteriors at L2 (local)

- Rebuilt UO 076, 065 and 064 under their existing IDs. Restored Carson's high pinwheel block, low northern roof, grouped casements and east portico. Rebuilt the two LLC shallow pitched roofs, raised clerestories, North solar panels, glazed stair towers, South terrace and shared quad. Geometry follows the 2024 aerial, university plans, historical surface and dated photos. Window spacing, roof equipment, some setbacks, paving edges and thresholds remain approximate. [Exterior review](docs/carson-llc-exterior-review-2026-11-24.md).
- Inspected 16 paired views and 4,125 common roof sample hits. Median differences against the source raster fell from 1.879 to 0.082 m, 0.910 to 0.083 m, and 0.732 to 0.110 m. Verified unchanged neighboring batch attributes, 7,710 route edges, ten walkable approaches, eight collision probes, mobile and desktop selection, two group fallbacks and byte-identical re-export. The production build, 195 JavaScript tests, 26 layer checks, 21 targeted browser tests and 265 archived asset pins passed.
- The local ledger has 46 L2 entries, 492 independent L1 entries and 11 historical mappings. The scene has 525 selectable buildings, including 452 in source batches. The next registration screen covers Oregon Hall and Jaqua. It also flags the Chiles and Peterson scene assignments for a separate comparison with the Lillis complex plans. Changes remain local. [Exterior refinement plan](docs/exterior-refinement-plan.md).

## 2026-11-24 - Cedar and Yasui Hall exteriors at L2 (local)

- Rebuilt UO 205 and 206 under their existing scene IDs using the campus outlines, 2024 aerial and completed-building photographs. Restored the grouped wings, brick and metal façades, shared lawns, courtyard pavilion and Yasui's open walk below the glazed lounge bridge. Placed 23 campus trees and six modeled approaches. Roof elevations, some window and entry dimensions, and pavilion walls remain approximate. [Cedar and Yasui review](docs/cedar-yasui-exterior-review-2026-11-24.md).
- Applied separate ground outlines below the Yasui bridge. Omitted three pinned Walton triangle ranges from the default scene and retained their historical records and fallback. Checked 17 paired views, both context batches' surviving attributes, 7,710 route edges, and 40 collision points along the opening. Desktop and mobile selection, the three rollback cases, byte-identical export, 195 JavaScript tests, 26 layer checks, 263 asset pins, and 67 targeted browser checks passed across runs. Updated existing test expectations for the revised scene census and replaced expired fixed gate lists with a same-scene baseline comparison.
- The local ledger has 43 L2 entries, 495 independent L1 entries and 11 historical mappings. The default scene has 525 selectable buildings and 452 source-batch members. Registered the map outlines, 2024 aerial, roof profiles and visible entry markers for Carson and both Living-Learning Center exteriors. Changes remain local, with no commit, push or publication. [Exterior refinement plan](docs/exterior-refinement-plan.md).

## 2026-11-24 - Bean and Unthank Hall exteriors at L2 (local)

- Rebuilt UO 068 and 207 under their original scene IDs. Bean has two open courtyard rings, its 2018–19 additions, dark panel bays and north and south approaches. Unthank has three seven-story wings, a lower skylit podium, brick and metal cladding, glazed entrances and two canopies. The registered wall-to-wall gap is 9.743 m. The newer Bean roof levels, Unthank's heights, several window and door dimensions, and thresholds are estimates. [Paired exterior review](docs/bean-unthank-exterior-review-2026-11-24.md).
- Inspected 17 paired views. On 3,676 matched cells from the historical Bean roof regions, the median absolute height difference fell from 0.770 m to 0.112 m. Verified 7,710 route edges, all six entrances, both open courts, the reopened passage, retained context batch geometry, both atomic fallbacks, desktop and mobile production selection and byte-identical export. The 19 targeted browser checks, 194 JavaScript tests, 26 layer checks and 261 asset pins passed.
- The local outdoor inventory has 41 L2 entries, 500 independent L1 entries and eight historical mappings. The scene has 528 selectable buildings, including 455 source-batch members. Prepared a 2018/2024 comparison showing which three old scene shapes trace the demolished Walton roofs on the Cedar and Yasui site. Changes remain local, with no commit, push or publication. [Exterior refinement plan](docs/exterior-refinement-plan.md).

## 2026-11-24 - Knight Law Center exterior at L2 (local)

- Rebuilt UO 050 under its original scene ID with nine registered roof regions, the west arch and gables, curved skylight, lower glazed courtyard gallery, and three walkable approaches. Used the campus map, 2024 aerial, 2017 surface, and photographs from the university archive and architect. Window spacing, roof fittings, thresholds and paving edges remain approximate. [Knight Law Center exterior review](docs/knight-law-exterior-review-2026-11-24.md).
- Compared 12 paired renders and 2,834 paired roof heights. The median absolute difference fell from 2.104 m to 0.488 m against the historical surface used to inform the roof geometry. Verified all 7,710 route edges, retained context batch attributes, desktop and mobile selection, invalid-model and source-anchor fallbacks, and byte-identical re-export. The 14 targeted browser checks, 194 JavaScript tests, 26 layer checks and 259 asset pins passed. Vite reported its existing chunk-size warning.
- The local default scene still has 528 selectable buildings, including 455 in source batches. The outdoor ledger now has 39 L2 entries, 502 independent L1 entries and eight historical mappings. Screened Bean's two courtyards, 2018–19 additions and the overlap with the provisional Unthank outline. Changes remain local and uncommitted, with no push or publication. [Exterior refinement plan](docs/exterior-refinement-plan.md).

## 2026-11-24 - East Campus Graduate Village exteriors at L2 (local)

- Registered West as UO 145 and East as UO 146 under their existing scene IDs. Rebuilt the paired L-shaped buildings with separate three- and two-story wings, hipped roofs, projecting eaves, green cladding, white trim and modeled approaches. Shortened the East entry approach to fit the gap to the southern neighbor, whose inferred entrance now uses a newly clear edge. Window, eave and doorstep dimensions remain approximate. [Graduate Village exterior review](docs/graduate-village-exterior-review-2026-11-24.md).
- Compared 12 paired views and 779 matched roof cells. The median absolute height difference fell from 1.426 m to 0.232 m at West and from 1.259 m to 0.031 m at East. All 7,710 active route edges clear both footprints. Shared-batch attributes, two atomic fallbacks, desktop and mobile production smoke, byte-identical exports, 16 targeted browser checks, 194 JavaScript tests, 26 layer checks and 257 asset pins passed.
- The local default scene has 528 selectable buildings, 455 of them in source batches. The outdoor ledger has 38 L2 entries, 503 independent L1 entries and eight historical mappings. Traced nine roof regions at Knight Law against the 2024 aerial and locked 2017 surface. Changes remain local with no commit, push or publication. [Exterior refinement plan](docs/exterior-refinement-plan.md).

## 2026-11-24 - Both Vivian Olum exteriors at L2 (local)

- Registered the main building as UO 165 and annex as UO 164 under their existing scene IDs. Rebuilt the main body's stepped gables, vertical siding and narrow west walk, and the annex's pale roof and timber canopy. Both buildings retain dedicated exterior approaches and separate selection. Some door, window and porch dimensions remain approximate. [Vivian Olum exterior review](docs/vivian-olum-exterior-review-2026-11-24.md).
- Compared 12 paired renders and 406 matched roof heights. The median absolute difference dropped from 0.903 m to 0.146 m on the main building and from 0.675 m to 0.032 m on the annex. All 7,710 active route edges clear both models and their supports. Checked retained shared-batch attributes, model and anchor fallbacks, desktop and mobile production selection and byte-identical exports. All 18 targeted browser checks passed across runs after correcting the search test to select by keyboard. The 194 JavaScript tests, 26 layer checks and 255 asset pins passed.
- The outdoor ledger has 36 L2 entries, 505 independent L1 entries and eight historical mappings. The default scene still has 528 selectable buildings, of which 457 remain in source batches. Registered preliminary footprints and 2024 aerial crops for Knight Law, Bean, the two East Campus Graduate Village buildings and the Black Cultural Center. Changes remain local with no commit, push or publication. [Exterior refinement plan](docs/exterior-refinement-plan.md).

## 2026-11-24 - Moss Street Children’s Center exterior at L2 (local)

- Registered UO 168 as one selectable exterior, retaining the north candidate's ID and mapping the south candidate in the ledger. Rebuilt five volumes, six pitched roof plates, clerestories, timber shelters, the open courtyard and the street approach. Placed the water oak at UO tree 5299 and sized the crown from historic elevation and aerial evidence. Exact porch, threshold, glazing and branch dimensions remain approximate. [Moss Street exterior review](docs/moss-street-exterior-review-2026-11-24.md).
- Compared 12 paired renders and 403 paired roof elevations. The median absolute difference fell from 0.566 m to 0.018 m against the source raster. All 7,710 active routes clear the outline, posts and oak stem. Both failed replacement paths preserve the two old models, and retained triangles in the shared batch preserve their positions, normals and colors. All 17 targeted browser tests, mobile and desktop production smoke, repeated export checks for Moss Street, Global Scholars and Gerlinger, 194 JavaScript tests, 26 layer checks and 253 asset pins passed.
- The default scene now has 528 selectable buildings, including 459 original batch members. The outdoor ledger has 34 L2 entries, 507 independent L1 entries and eight historical mappings. Matched Vivian Olum UO 164 and 165 against distinct scene footprints for follow-up. Changes remain local with no commit, push or publication. [Exterior refinement plan](docs/exterior-refinement-plan.md).

## 2026-11-24 - Global Scholars Hall exterior at L2 (local)

- Replaced the rectangular envelope with three registered UO 158 towers and two open courts, retaining the established scene ID. Added steep roofs with dormers, glazed and brick façades, low planted roofs, courtyard shelters and four modeled approaches. Ground alignment, portions of the window rhythm and exact canopy and threshold dimensions remain approximate. [Global Scholars Hall exterior review](docs/global-scholars-exterior-review-2026-11-24.md).
- Compared ten paired render views and 1,116 paired roof heights, reducing the median absolute difference from 4.173 m to 0.236 m. All 7,710 active route edges clear the new footprint and supports. Verified both open courts, north and courtyard entrance round trips, directions to Kalapuya Ilihi, damaged-model fallback, 13 targeted browser tests, desktop and mobile production smoke, repeatable exports, 194 JavaScript tests, 26 layer checks and 251 asset pins. Indexed geometry retains triangle attributes while reducing expanded vertices from 191,784 to 127,313.
- The outdoor ledger now has 33 L2 entries, 509 independent L1 entries and seven historical mappings. Traced Moss Street Children's Center roof plates against the registered aerial and checked the courtyard timber canopies in the architect's photographs. The changes remain local with no commit, push or publication. [Exterior refinement plan](docs/exterior-refinement-plan.md).

## 2026-11-24 - Many Nations Longhouse exterior at L2 (local)

- Registered UO 167 under its existing scene ID and rebuilt the north-falling living roof, south window, timber elevations and east entrance. Used the University map, 2024 aerial and architectural references. The footprint, weathered materials and several door and roof dimensions remain approximate. The old batch facade stays available as a fallback. [Longhouse exterior review](docs/longhouse-exterior-review-2026-11-24.md).
- In eight paired views and 123 paired roof hits from 124 held-out 2017 cells, the median absolute height difference fell from 1.520 m to 0.151 m. All 7,710 active route edges cleared the new outline. Verified triangle-for-triangle retention in the shared batch, including beside the Kalapuya replacement. Twelve targeted browser regressions passed, including the east entry round trip and both fallback cases. Desktop and mobile production smoke, byte-identical exports, 194 JavaScript tests, 26 layer checks and 249 asset pins passed. The default scene has 529 selectable buildings, 461 in source batches.
- The outdoor ledger now has 32 L2 entries, 510 independent L1 entries and seven historical mappings. Cross-checked Global Scholars Hall's three roof volumes and the five-volume arrangement of Moss Street Children's Center around its shared courtyard. Both remain L1 pending geometry and visual review. Changes are local with no commit, push or publication. [Exterior refinement plan](docs/exterior-refinement-plan.md).

## 2026-11-24 - Kalapuya Ilihi Hall exterior at L2 (local)

- Registered the full exterior to UO 159, kept the original scene ID and added the stepped roof, brick and glazed façades, open west court and three modeled approaches. Replaced the old corridor through the site with paths to East 17th Avenue, retaining the shared pavement at East 17th and Moss Alley. The earlier scene and graph stay available if either the model or graph pin fails. Canopy, doorstep and rear façade dimensions remain approximate. [Kalapuya review](docs/kalapuya-exterior-review-2026-11-24.md).
- Checked nine paired views and 2,545 eligible roof cells, of which 334 hit both versions. The matched median height difference fell from 8.882 m to 0.148 m. All 7,710 active route edges passed the local clearance screen. Directions from Global Scholars Hall, three entrance round trips, 13 browser regressions including the nearby Longhouse checks, production desktop and mobile smoke, both fallback cases, surviving road and building buffers, byte-identical exports, 194 JavaScript tests, 26 layer tests and 247 asset pins passed.
- Registered draft footprints for Global Scholars Hall, Many Nations Longhouse and Moss Street Children's Center. All three draft comparisons found zero new route conflicts. Work remains local with no commit, push or publication. [East campus follow-up](docs/exterior-refinement-plan.md).

## 2026-11-24 - Straub and Earl Hall exteriors at L2 (local)

- Rebuilt the two exteriors at their campus-map locations while retaining both building IDs. Straub gains the west gable and three-arch portal, glazed north approach, south approach and the registered classroom expansion. Earl gains five distinguishable wings, open courts and upper window bands. The two former Earl fragments are kept as historical mappings. Door, trim and recent reroofing details remain approximate. [Straub and Earl exterior review](docs/straub-earl-exterior-review-2026-11-24.md).
- Compared 3,729 paired roof cells with the source-locked 2017 DOGAMI raster and inspected 11 paired views. Median height differences fell to 0.078 m for Straub and 0.072 m for Earl. All 7,705 route edges pass the no-new-conflict check. Seventeen targeted browser regressions passed, including four entrance round trips. Verified desktop and mobile production selection, damaged-package fallback, exact surviving batch buffers, byte-identical export, 194 JavaScript tests, 26 preservation tests and 245 asset hashes. Toggling the context roof layer preserves the neighboring site packages after the cumulative batch range fix. Work remains local with no commit, push or publication.
- Indexed the 2017 surface for the whole scene. The locked export covers at least 90% of the interiors of 344 original candidate footprints. Of 319 remaining L1 candidates with enough paired heights, nine have median changes of at least 2 m. The Kalapuya Ilihi registration screen isolates seven historical road conflicts for the next geometry and route revision. [2017 surface evidence](docs/campus-surface-2017-2026-11-24.md).

## 2026-11-24 - Lawrence, Pacific and Columbia Hall exteriors at L2 (local)

- Separated the three exteriors at their campus-map locations and rebuilt roof steps, main façade bays and five entrances. The Lawrence courtyard and the passage below the Pacific–Columbia link are open. Lawrence retains its ID and absorbs the earlier east-wing roof. Pacific and Columbia get new IDs, and the two former name holders remain as unnamed geometries. The prior site is restored when the replacement fails verification.
- Compared 7,418 paired historical lidar samples and 12 paired render views. The three roof medians fell to 0.254, 0.357 and 0.108 m respectively. All 7,705 route edges cleared the no-new-conflict check. Three entrance round trips, 16 targeted browser tests including the Columbia building card, desktop and mobile production preview and damaged-site fallback, byte-identical scene regeneration, 194 JavaScript tests, 26 preservation tests and 243 asset checks passed. Window spacing, thresholds and some rear details remain approximate. Work remains local with no commit, push or publication. [Science complex review](docs/lawrence-science-exterior-review-2026-11-24.md).
- Registered the separate Straub and Earl campus-map outlines over 2024 imagery. The source Straub candidate overlaps 54.74% of the mapped Earl outline. Two unnamed mesh fragments and the former Earl-labeled fragment overlap three Earl wings. Screening the two draft outlines found zero new route conflicts. Both exteriors stay at L1 while the vertical split is investigated. [Straub–Earl crosswalk](docs/earl-boundary-audit.md#registered-footprint-follow-up-2026-11-24).

## 2026-11-24 - Allen Hall exterior at L2 (local)

- Rebuilt Allen's 1954 west wing, Journalism wing and 2012–13 addition around the campus-map footprint and registered roof levels. The model adds the limestone window bands and plaque rhythm, recessed east glazing, and east, west and south approaches. The building keeps its original ID and falls back to the prior exterior on a failed package check. Allen reaches L2 against Knight Library. The west areaway depth, relief details and real entrance grades remain approximate.
- Compared 647 shared lidar cells and ten paired views. All 7,705 route edges clear the new model without added conflicts. Eight targeted browser tests, desktop and mobile production checks, byte-identical model, descriptor and configuration regeneration, 194 JavaScript tests, 26 preservation tests and 241 source asset checks passed.
- Recorded the overlap of the old Lawrence candidate with mapped Pacific and Columbia, the separate east Lawrence roof candidate, and the mislabeled Pacific and Columbia source locations. The three proposed campus-map footprints produce zero new conflicts in a preliminary 2D route check. Work remains local with no commit, push or publication. [Allen exterior](docs/allen-exterior-review-2026-11-24.md) · [Lawrence science complex crosswalk](docs/lawrence-science-exterior-crosswalk-2026-11-24.md).

## 2026-11-24 - Miller Theatre Complex exterior at L2 (local)

- Rebuilt Miller around the campus-map footprint, the Robinson fly tower and auditorium, Hope Theatre wing, west glass lobby and terraced approach. The low east connection now belongs to the theater geometry and meets Villard at the shared boundary. The three buildings keep their IDs and the two hall meshes match the preceding version. The west landing leads to the shared interior preview. A failed model or descriptor check restores the previous two-hall package and Miller exterior. Miller reaches L2 against Knight Library. The modeled thresholds, glass and east connection details remain approximate.
- Compared 1,345 same-position historical lidar cells across six roof areas, reviewed ten paired views and checked all 7,705 route edges with zero added conflicts. Nine targeted browser checks, production desktop and mobile smoke, byte-identical model and descriptor builds for both packages, 194 JavaScript tests, 26 layer-preservation tests and 239 asset hashes passed. Work remains local with no commit, push or publication. [Miller exterior review](docs/miller-exterior-review-2026-11-24.md).

## 2026-11-24 - University Hall and Villard Hall exteriors at L2 (local)

- Registered University Hall and Villard Hall to campus footprints, historical rooftop returns and post-renovation photos. University gains the stepped façades, taller twin mansards and two stair approaches. Villard gains its four corner towers, revised east elevation and the west connection to the independently selectable Miller Theatre Complex. The connection fills the prior gap in view and collision. Both halls reach L2 against Knight Library and the theater stays at L1. Entrances, landscaping and the connector details remain approximate.
- Compared 901 same-position lidar cells and 12 paired render views. Screened all 7,705 route edges with no new collision conflicts. Verified the three entrance round trips, desktop and mobile selection, damaged-package fallback, byte-identical export, 194 JavaScript tests, 26 layer-preservation tests and asset hashes. Work remains local with no commit, push or publication. [Heritage Core exterior review](docs/heritage-core-exterior-review-2026-11-24.md).
- Registered the adjacent theater's campus-map footprint and orthophoto against 1,915 eligible lidar cells. The fly tower and eastern connection separate into distinct height ranges for theater modeling. [Miller roof registration screen](docs/miller-west-study.md#roof-registration-follow-up-2026-11-24).

## 2026-11-24 - Fenton Hall exterior at L2 (local)

- Replaced Fenton's estimated exterior with a registered two-story original building, standing-seam hipped roof and skylight, east entrance terrace, central tower and five-story western stacks. Added modeled east and south approaches with stair and planter collision. Both doors connect to the shared preview and return to their own approach. Fenton keeps its original ID and Tykeson's planting remains independent. The package falls back to the previous exterior on a failed hash. Fenton reaches L2 on comparison with Knight Library. Sills, roof details and rear window spacing remain approximate.
- Compared four roof regions at 600 matched historical lidar cells, checked all 7,705 route edges, and reviewed nine before-and-after camera pairs. The prior package remains available in the development preview. Thirteen targeted browser checks, production desktop and mobile smoke, byte-identical model and descriptor rebuild, 194 JavaScript tests, 26 preservation tests and asset hashes passed. Work remains local with no commit, push or publication. [Fenton exterior review](docs/fenton-exterior-review-2026-11-24.md).

## 2026-11-24 - Chapman Hall and Condon Hall exteriors at L2 (local)

- Registered both exteriors to the campus footprints and roof heights. Chapman gains the stepped parapets, terracotta cornice and north and west approaches. Condon gains the original block, west stair tower and 1967 south addition with separate roof heights. Main stairs now have collision and the approach follows the foot of each flight. The package retains both IDs, preserves Peterson planting and falls back to both earlier exteriors on a failed hash. Both exteriors reach L2 individually against Knight Library. Roof equipment, ornament and measured thresholds remain approximate.
- Compared four roof regions at 364 matched historical lidar cells. All 7,705 route edges, ten paired render views, 12 targeted browser tests, 194 JavaScript tests, 26 layer-preservation tests, reproducible asset exports, and production desktop and mobile selection and fallback passed. Work remains local with no commit, push or publication. [Memorial Quad exterior review](docs/memorial-quad-exterior-review-2026-11-24.md).

## 2026-11-24 - Susan Campbell Hall and Hendricks Hall exteriors at L2 (local)

- Registered and rebuilt both exteriors on the Women's Memorial Quad. Susan Campbell gains two gambrel roof sections, brick parapets, a west portico and an east approach. Hendricks gains separate residential and refectory roof forms, parapets, south awnings and two approaches. The historical Hendricks wing maps to the canonical ID, and both current exterior records reach L2 against the Knight Library example. Trimmed one route end to clear Susan Campbell's corrected south wall.
- Five roof sections improve on 245 shared historical lidar positions. The outline, 7,705 route edges, paired renders, batch triangle removal, byte-identical scene and route regeneration, asset and inventory validation, 194 JavaScript tests, 26 preservation tests, 26 browser checks and desktop/mobile production smoke passed. Entrance positions, full masonry detail and field thresholds remain approximate. Work remains local with no commit, push or publication. [Women's Memorial Quad exterior review](docs/womens-quad-exterior-review-2026-11-24.md).

## 2026-11-24 - Gerlinger Hall and Annex exteriors at L2 (local)

- Registered both buildings to campus footprints and rebuilt their roofs and main façades. The Hall has two dormer rows, four copper stair-tower roofs, and the east portal and south stairs. The Annex has a stepped flat roof, a concrete-panel and glazed north frontage, and a concrete breezeway. The new package preserves both IDs and each exterior reaches L2 against the Knight Library example. The modeled threshold and connector elevations remain approximate.
- Compared lidar heights at 161 Hall and 319 Annex roof positions shared by both versions. Median absolute differences decreased from 2.289 m to 0.424 m and from 2.756 m to 0.067 m respectively. Checked 7,705 route edges, paired renders, 12 selected browser checks, 194 JavaScript tests, 26 preservation tests, byte-identical rebuild, asset hashes, and production desktop and mobile selection and fallback. Work remains local with no commit, push or publication. [Gerlinger site review](docs/gerlinger-site-review-2026-11-24.md).

## 2026-11-24 - Jordan Schnitzer Museum of Art exterior at L2 (local)

- Replaced the prior west overlay and blockout with a registered default exterior under the same museum ID. Rebuilt the stepped roof, three open courts, west portal and apron, and east addition frontage. West entrance interaction now follows the modeled approach. The exterior reached L2 on comparison with Knight Library. The current thresholds, detailed ornament and roof equipment remain approximate.
- On 525 historical lidar samples the median roof height difference was 0.200 m, compared with 0.441 m for the prior inventory height. Checked 7,705 route edges, reviewed five paired views and the interior-facing courtyard view, and reproduced the model and descriptor byte for byte. Desktop and mobile selection, gate interaction, damaged-package fallback, the production build, 23 browser tests, 194 JavaScript tests, 26 layer preservation tests and asset hashes passed. Work remains local, with no commit, push or publication. [Museum review](docs/museum-west-refinement.md#registered-exterior-and-courtyard-review-2026-11-24).

## 2026-11-24 - Johnson Hall and Millrace 3 at L2 (local)

- Updated Johnson's hipped roof and raised central gable, side casements and green awnings, and its southern stair and framed glass canopy. On 170 withheld historic lidar cells the roof's median absolute height difference fell from 1.648 m to 0.256 m. Millrace 3 gains taller south dormer glazing, lower lap cladding and a timber entry frame with paving. Both exteriors were reviewed individually against Knight Library and recorded at L2. The roof fixtures, exact thresholds and Millrace frame dimensions remain approximate.
- Verified 7,705 route edges, 540 approach records and nine paired render views. Thirty other roof patch records match the prior version, and both updated assets reproduce byte for byte. Ten selected browser tests, 194 JavaScript tests, 25 preservation tests, asset hashes, production desktop and mobile selection, and roof package fallback passed. Work remains local with no commit, push or publication. [Johnson review](docs/johnson-rear-refinement.md#exterior-review-and-roof-registration-2026-11-24) and [Millrace 3 review](docs/compound-context-exteriors-2026-11-23.md#millrace-3-exterior-review-2026-11-24).

## 2026-11-24 - Cascade Hall and Volcanology at L2 (local)

- Adopted both exteriors and the coordinated courtyard in the local default scene. Cascade gains the brick arch courses, capped posts and slender rails. Volcanology gains divided sashes, side window pediments, corner brickwork, steps and paving at the south entrance. The rendered exteriors were reviewed separately against Knight Library and recorded at L2. The Volcanology source ID retains its approximate map label and the stair, threshold and rail dimensions remain estimates.
- All 7,705 route edges gained zero collisions, and the sampled courtyard approach clears the pier and walls by 0.57 m before applying player clearance. The 7,772 retained context triangles matched in index and attribute bytes. Five paired views added one or two draw calls. The export reproduced byte for byte, and all 22 selected browser checks passed after correcting the stale named-building count. The 194 JavaScript tests, 25 preservation tests, asset checks, desktop and mobile production checks and corrupt-package fallback passed. Local work has no commit, push or publication. [Exterior review](docs/cascade-wall-study.md#default-adoption-and-exterior-review-2026-11-24).

## 2026-11-24 - McArthur Court, Esslinger Hall and Student Recreation Center at L2 (local)

- Adopted the three exteriors in the local default. McArthur gains corner ornament, paired east stairs and landings. Esslinger gains the grille pattern on its west doors and the light roof finish visible on two southern roof portions. SRC gains the blue curtain-wall band, sunshades and two upper window bands at the east lobby. The three were reviewed individually against Knight Library and recorded at L2. The Esslinger 2026 roof finish, newer SRC heights and McArthur stair dimensions remain approximate.
- Rebuilt both site files byte for byte. All 7,705 navigation edges were checked and none gained a conflict. Nine paired views added one draw call each except for the stair view, which added two. Desktop and mobile production checks confirmed three site gates, 531 selectable buildings and 571 trees. Corrupt bytes restored the prior site and tree while independent default packages stayed active. The 27 selected browser checks, 194 JavaScript tests, 25 preservation tests, asset hashes and production build passed. The work remains local with no commit, push or publication. [Exterior review](docs/athletic-block-exterior-2026-11-23.md#default-adoption-and-exterior-review-2026-11-24).

## 2026-11-24 - HEDCO Education and Frohnmayer Music Building at L2 (local)

- Adopted both exteriors in the local default scene. The HEDCO courtyard gains the western covered walkway, paving and six support collisions based on aerial and historical height evidence. Frohnmayer gains a three-flight Beall forecourt based on the UO first-floor plan. Both canonical records reached L2 on individual review against Knight Library. The two historical UO 025 meshes point to the unified exterior, leaving 531 selectable buildings. Exact stair, threshold and facade dimensions remain approximate.
- Checked both packages against 7,705 route edges with zero new conflicts. Paired views and the 6,580 unchanged Frohnmayer batch triangles were checked. All 32 selected browser checks, 194 JavaScript tests and 25 preservation tests passed. Desktop and mobile production checks and separate corrupt-asset fallbacks passed. Local work has no commit, push or publication. [HEDCO review](docs/hedco-exterior-2026-11-04.md#default-adoption-and-exterior-review-2026-11-24) and [Frohnmayer review](docs/frohnmayer-exterior-review-2026-11-23.md#default-adoption-and-exterior-review-2026-11-24).

## 2026-11-24 - Ford Alumni Center and Matthew Knight Arena at L2 (local)

- Refined the two default exteriors and their shared plaza using the completed-project photos, drawings and orthophoto. Added Ford's deeper curtain-wall bands and planted terrace edge, the Arena north-facade transoms, and handrails on the two north flights and the east flight. Reused the existing terrain, footprints and four entrance positions. The manual exterior review recorded both buildings at L2.
- Checked nine modeled stair lanes, 25 new collision outlines and all 7,705 route edges. The nearest route stays 13.38 m from new obstructions. Six paired render checks kept the same draw calls. Thirteen browser checks, 194 JavaScript tests, 25 layer checks and desktop, mobile and corrupt-hardscape production checks passed. The work remains local with no commit, push or publication. [Exterior review](docs/ford-arena-exterior-massing-2026-11-23.md#plaza-and-exterior-review-2026-11-24).

## 2026-11-24 - Default EMU and Knight Library exteriors (local)

- Adopted both registered exterior sites in the default build with independent hash fallbacks. The unified EMU includes the southwest wing, circular lawn, Fishbowl storefront and five entrance approaches. The model covers 99.66% of the UO footprint, with zero lawn overlap and zero new conflicts on 7,705 route edges. The manual exterior review recorded EMU at L2 using Knight Library as the comparator. The inventory preserves the southwest legacy ID and maps it to the canonical site.
- Matched two EMU tree stems to the UO inventory and removed one inaccurate lawn-edge tree. The default has 572 visible trees and eight fits. Of 84 screened building mesh groups, the remaining contacts involve three trees at Knight Library and one east of EMU. The built viewer loaded both sites together and retained either one when the other package was corrupted. The 194 JavaScript tests, 25 layer tests, asset hash checks and production build passed. Work remains local with no commit, push or publication. [EMU review](docs/emu-green-exterior-2026-11-23.md#default-adoption-and-exterior-review-2026-11-24) and [Knight review](docs/knight-library-registration-2026-11-23.md).
- Reused the retained triangle range in the Cascade and Volcanology development pair when a separate roof correction shares their mesh batch. The courtyard, bridge collision and doorway keep working with the default roof corrections installed. All 29 selected browser tests and the mobile production check passed. Rebuilding the EMU and both planting files reproduced their bytes.

## 2026-11-23 - Knight Library footprint and south addition (local development preview)

- Aligned the modeled north facade with campus mapping and retained the seven-window composition, masonry reveals, balconies and entrance pavilions. Rebuilt the south addition with separate roof heights, twin pavilions, glazing and stone courses. UO footprint coverage increased from 71.52% to approximately 100%. The median historical roof-height difference on 1,471 paired cells fell from 3.596 m to 0.117 m. The library remains L2.
- Screened 7,705 existing route edges, 1,111 perimeter terrain samples and the nearby tree triangles. Fitted the southwest cherry to UO record 3967 in the default planting layer. The review model and new planting leave three east canopy contacts out of ten prior cases. Verified both approaches, pointer and keyboard entry and return, and corrupt-asset fallback. Five paired views used ten fewer draws. The 194 JavaScript tests, 25 layer preservation tests, reproducible export, asset hashes and production build passed. The candidate remains development-only while the north stair and landing elevations are reviewed. Local work, with no commit, push or publication. [Model and evidence](docs/knight-library-registration-2026-11-23.md).

## 2026-11-23 - Pilot trees fitted to campus records (local)

- Used the UO tree inventory and the 2024 orthophoto to fit five pilot trees to recorded stem positions, heights and canopy spreads. Removed one procedural tree from paving near Knight Library. The local default renders 573 of 600 source trees. The same building mesh screen found 10 trees and 17 tree-part contacts after the changes, down from 16 and 25. The remaining cases concentrate around the Knight Library mesh. The planting inventory remains at L1.
- Compared 4,770 transformed vertices and 231,930 unchanged vertices in two browser scene loads. Confirmed retained triangle indices, draw counts, all 534 existing approach records and independent fallback of both planting recipes. Three browser checks, 194 JavaScript tests, 25 layer-preservation tests, the production build and asset checks passed. Local work, with no commit, push or publication. [Evidence and reproduction](docs/pilot-tree-registration-2026-11-23.md).

## 2026-11-23 - Fourteen level and stepped context roofs (local)

- Added ten single-level and four two-level flat roofs to the local default preview. Current orthoimagery confirmed the main roof forms, edge tones and the two solar rows on one lower roof. Reused source walls, footprints and stable IDs. The preview now loads 31 roof corrections in ten existing context batches. All fourteen additions retain L1.
- On 1,541 reserved historical cells, the median of per-building median height errors fell from 1.086 m to 0.035 m. Verified twenty browser ray samples, 94,068 unchanged triangles, and matching draw counts across fourteen paired views and one PBR pair. The Frohnmayer review preserves the independent stepped roof in their shared batch. Twelve browser checks, 193 JavaScript tests, 24 layer-preservation tests, asset hashes, reproducible generation and the production build passed. Local work, with no commit, push or publication. [Evidence and reproduction](docs/context-flat-roofs-2026-11-23.md).

## 2026-11-23 - Frohnmayer Music Building exterior and courtyard (local)

- Rejoined three source meshes under the existing Frohnmayer scene ID in the development review. Covered 93.4% of the UO outline, up from 74.4%, with the central 909.95 m² court open. Added the Beall west pediment and arches, the 1948 awning frontage, distinct 2009 wing geometry, courtyard paths and planting surfaces and two modeled entrance approaches. The original three entries remain L1.
- Checked 3,909 comparable historical roof cells, 1,555 terrain samples and all 7,705 existing route edges. Verified both entrance approaches, the Beall transition and return, retained geometry in the context batch and the failed-resource fallback. Fifteen browser checks, 193 JavaScript tests, 24 layer-preservation tests and the production build passed. Work remains local, with no commit, push or publication. [Sources and reproduction](docs/frohnmayer-exterior-review-2026-11-23.md).

## 2026-11-23 - Canterbury Court and Millrace 3 compound roofs (local)

- Identified both former context candidates and rebuilt their exterior forms while retaining their stable IDs. Reopened Canterbury Court's 287.57 m² courtyard and drew the hole in collision, roof selection and the minimap. Rebuilt Millrace 3's taller main roof, two sets of dormers, skylights and the historically photographed lower south frontage. Seventeen reviewed roofs now ship in eight existing context batches. Both updated entries retain L1 pending current facade and entrance evidence.
- Against 2013–2015 lidar first returns, median absolute height differences fell from 0.749 m to 0.192 m at Canterbury and 1.369 m to 0.102 m at Millrace 3. Checked 7,705 route edges, rendered paired views with unchanged draw calls, and matched 86,032 untouched batch triangles. Browser checks cover both IDs, clear courtyard center, wall clearance, estimated approaches, and fallback. All 14 selected browser checks, 193 JavaScript tests, 24 layer-preservation tests, asset validation, byte-identical regeneration and the production build passed. Local work, with no commit, push or publication. [Evidence and reproduction](docs/compound-context-exteriors-2026-11-23.md).

## 2026-11-23 - Four more background roof corrections (local)

- Screened 112 further context candidates. Compared the twelve passing roof fits with 2024 orthophotos and added one gable and three hips to the default viewer. The fifteen revised roofs use seven existing mesh batches and retain their stable IDs. All four additions keep their L1 inventory ratings.
- The four buildings' median historical height error across per-building medians fell from 1.145 m to 0.168 m on 139 separately held-out cells. Verified fifteen selectable roof profiles, the retained 82,084 triangles, collision, and invalid-package fallback. The four paired detail views and one PBR pair had equal draw counts. Seven browser checks, 193 JavaScript tests, asset hashes, reproducible regeneration and the production build passed. Local work, with no commit, push or publication. [Evidence and reproduction](docs/context-roof-refinements-2026-11-23.md#expanded-review).

## 2026-11-23 - Erb Memorial Union exterior and Green (local)

- Rebuilt the post-renovation EMU shell in the development review and merged the southwest wing under UO building 033. With the campus map and 2024 imagery aligned, coverage of the official footprint rose from 63.95% to 99.59%. Building projection over the circular lawn fell from about 746 m² to zero, and the new collision clears the lawn. Draped paving connects both modeled entrances. Removed the third undershrub remaining in the lawn.
- Checked 1,222 perimeter samples for terrain contact and verified lawn access, both entrance approaches, the Hearth transition and return, and invalid-asset fallback. The 15 selected browser checks, 193 JavaScript tests, and 24 Python preservation tests passed. The production build and asset integrity checks passed. [Evidence and reproduction](docs/emu-green-exterior-2026-11-23.md).
- The EMU review is development-only while west entrances, exact thresholds and renovated roof heights remain approximate. The exterior inventory retains both baseline rows at L1. Local work, with no commit, push or publication.

## 2026-11-23 - EMU Green and Knight west planting correction (local)

- Registered both 300-tree inputs to the GLB triangle ranges and screened the current source meshes with adopted roofs and site replacements. The 2024 orthophoto and university campus plan support clearing eighteen generated trees from the circular EMU Green and four from western walks or low planting at Knight Library. Also cleared two associated EMU shrubs. Fourteen of thirty source tree models with confirmed surface contacts are covered by this correction. Continuous canopy east of Knight still requires more evidence. [Planting and mesh audit](docs/pilot-tree-clearance-2026-11-23.md).
- Installed a source-pinned recipe that removes 9,336 triangles across five meshes. Verified identical retained indices, vertex attributes and draw counts in paired views, and identical 536 entrance records for 534 building IDs. The default scene shows 574 of 600 source trees after earlier work, the new correction and two Ford/Arena context exclusions. The modeled EMU roof still projects onto approximately 746 m² of the aerial-defined green. The planting and understory entries remain L1.
- Verified 193 JavaScript tests, 24 Python preservation tests, 12 Chromium regressions, the production build and smoke test, byte-stable recipe regeneration and 218 open source/model files. Confirmed source and recipe pins in the real staged rebuild preflight. Local, uncommitted and unpublished.

## 2026-11-23 - Eleven background roof corrections (local)

- Screened 534 building records against the state footprint crosswalk and historical NOAA first returns. Fifty-nine regular context footprints met the initial criteria. Sixteen roof profiles passed the numerical screen, and eleven passed individual 2024 orthophoto review. Used the approved shapes in the local default viewer, with the original roof shapes available using the development comparison query. [Source and modeling record](docs/context-roof-refinements-2026-11-23.md).
- The median of the eleven per-building median differences dropped from 1.123 m to 0.105 m against held-out historical cells used for shape selection. Kept the recorded footprints, building IDs and batch grouping. Verified 33 roof hits and IDs, 73,715 preserved triangles across the six affected batches, the earlier Alder facade layer and equal draw counts in twelve paired views. Remaining uncertainties include current height, exact eaves, facade openings and identities. All eleven remain L1.
- Verified 192 JavaScript unit tests, 24 Python preservation tests, 17 selected Chromium regressions and the final three-test rerun. Confirmed the production build started with the new layer, byte-stable output, four existing site pins and the new layer in the real rebuild preflight, and 217 open assets. Local, uncommitted and unpublished.

## 2026-11-23 - McArthur Court, Esslinger Hall and Student Recreation Center exterior review (local)

- Rebuilt the three adjacent exteriors in one optional development scene using the 2024 orthophoto, UO boundaries and surveys, historical NOAA elevation returns and completed-project photographs. Added the arena's pitched metal roof and exterior trusses, Esslinger's stepped roof and west portal, and the recreation center's north gym roof, glazed expansion and walkable covered approach. Preserved the three stable building IDs and added three modeled entrance points. [Model and sources](docs/athletic-block-exterior-2026-11-23.md).
- Removed 3,229.85 m² of overlap between the former arena and Esslinger footprints. The new plan covers more than 99% of each map outline. Median elevation difference fell from 2.095 m to 0.045 m over 4,600 selected arena roof cells and from 2.227 m to 0.061 m over 4,929 cells in SRC's old north gym. Eight stepped Esslinger roof bands were compared. Checked 2,536 perimeter elevations, the route graph at a 0.42 m margin, matched views in both material modes and one checked tree correction inside SRC's overhang. The comparison uses historical input points. Recent SRC roof heights, the Esslinger roof work and door thresholds remain approximate.
- Verified 192 JavaScript unit tests, 23 Python preservation tests, 14 selected Chromium tests, production build, byte-stable regeneration, four real site pins in the rebuild preflight and 216 open source/model files. All three remain L1. Local, uncommitted and unpublished.

## 2026-11-23 - HEDCO roof wings and open courtyard (local)

- Matched the HEDCO exterior to the 2024 Oregon orthophoto, historical NOAA elevation returns, UO doorway marks and architect photographs. Added four hipped-roof wings, the clock tower and glazed entry, two modeled entrances, courtyard glazing and canopy. The opt-in scene replaces HEDCO's shell and collision together with a prior-scene fallback. [Model and evidence](docs/hedco-exterior-2026-11-04.md#four-roof-wings-and-open-courtyard-2026-11-23).
- The revised wall outline covers 82.44% of UO record 010, up from 62.14%. The west, north and east roof fits have lower median elevation differences on shared NOAA samples, and the candidate covers the south wing's 1,103 screened cells. Screenshots from four paired perspectives and both rendering modes show the new courtyard. Checked 953 terrain perimeter samples, modeled collision, both approaches, main-door entry and return and the prior-scene fallback.
- Verified 192 JavaScript unit tests, 23 rebuild-layer tests, 11 selected Chromium browser tests, production build, reproducible asset hashes and the real three-package rebuild preflight. HEDCO remains L1. Local, uncommitted and unpublished.

## 2026-11-23 - Cascade and Volcanology courtyard review (local)

- Cross-checked the 2024 orthophoto, NOAA elevation returns, the UO Volcanology survey and the museum walking guide. Added a separate Volcanology shell with a setback penthouse, a raised bridge with collidable arch piers, and terrain-aligned courtyard paving. Opened the ground approach to the modeled Cascade south door in the optional development preview. [Site evidence](docs/cascade-wall-study.md#coordinated-courtyard-and-volcanology-review).
- The replacement removes exactly 436 triangles from the source batch, preserving eleven other members. The modeled courtyard route has 0.57 m of minimum centerline clearance. Verified the bridge deck above an open ground point, pier collision, both entries, Cascade door click and return, and a corrupt-asset fallback that leaves the Ford/Arena package active. Checked three matching views, including the arch and south façade, and the aerial view in both material modes.
- Verified 192 JavaScript unit tests, 23 rebuild-layer tests, 17 Chromium browser tests, a production build and smoke check, regenerated hashes and the pinned rebuild preflight. The exterior stair and bridge dimensions remain schematic. The two buildings stay L1. Local, uncommitted and unpublished.

## 2026-11-23 - Cascade Hall exterior candidate and campus roof evidence (local)

- Acquired a full-resolution 160,240-return NOAA scene crop for Cascade Hall and a separate nine-tile campus height screen. First returns cover at least 90% of sampled interior cells in 533 of the 534 original footprints. The historical collection is indexed with its dates, coordinate reference and source limits. [Campus height screen](docs/exterior-refinement-plan.md#historical-point-cloud-height-screen-2026-11-23).
- Exported an editable, georeferenced Cascade exterior candidate with the main roof, pitched strips, south gables, southeast tower, 43 map-registered window positions and the recessed south door. The median absolute height difference on 562 shared main-roof cells fell from 3.034 m to 0.107 m against the historical input. On reimport, the candidate has 5,372 triangles. Compared four matched views in Chromium and sampled 641 footing locations. [Model and verification](docs/cascade-wall-study.md#lidar-and-opening-based-exterior-candidate).
- The southern neighbor and bridge need a coordinated follow-up before replacing the active scene collision. The Cascade candidate remains L1 and is local, uncommitted and unpublished.

## 2026-11-23 - Default Ford/Arena preview and campus footprint screen (local)

- Enabled the paired Ford and Arena package on the local production and development home page. The package includes models, terrain, paving, collision and four interactive entrances. Integrity or loading failures restore the previous scene together. The development comparison query and source-pinned rebuild preflight were verified. [Site evidence](docs/ford-arena-exterior-massing-2026-11-23.md#default-campus-preview).
- Compared 534 scene footprints against 1,767 state reference features, yielding 241 strong reciprocal overlaps, 281 weak or ambiguous overlaps and 12 without intersections of 1 m² or more. At Cascade Hall, the state and UO footprints agree at 0.913 intersection-over-union, while the scene covers 62.85% of the UO footprint. Recorded their source and grade limits in the ledger. [Campus screen](docs/exterior-refinement-plan.md#campus-footprint-comparison-2026-11-23), [Cascade comparison](docs/cascade-wall-study.md#footprint-and-grade-review-2026-11-23).
- Verified 192 JavaScript unit tests, 24 Python tests, 20 Chromium regressions, a production build and production smoke check, stable regenerated model hashes, the current rebuild preflight and the viewer override registry. The existing jump test now switches views by keyboard so the focused view button does not receive Space. Grades remain 1 L2 and 546 L1 for the outdoor scope. Local, uncommitted and unpublished.

## 2026-11-23 - Ford four elevations and south garden (local)

- Registered TVA's site and first-floor drawings and compared the upper floor intervals in three sections. Replaced the repeated Ford window treatment with photograph-informed east glazing and slots, west office bays and sun fins, north atrium glazing, south louver bands and transverse skylight frames. Fitted the east interaction to the larger door bank and added the draped garden and terrace.
- Compared matched Chromium views from all four sides, reimported the generated meshes, and checked collision, routes, sample heights and the shifted door position. The stage is local and unpublished and Ford remains L1 in the ledger. [Source and geometry evidence](docs/ford-arena-exterior-massing-2026-11-23.md#ford-elevations-skylight-and-garden).
- The 192 unit tests, four focused Chromium tests, production build and registered hash checks passed. Draw calls matched the prior site in the four fixed-view comparisons.

## 2026-11-23 - Arena side gates, roof slopes and practice wing (local)

- Used TVA's four published elevations to add the glazed east and west Arena entry volumes, southern curtain wall, lower practice-court wing, roof monitors and opposing slopes of the roof crown and metal band. Added the side-gate approaches and aligned the paved surfaces to the scene's terrain triangles.
- The paired preview exposes three Arena gates and Ford's plaza entry with the authored glass visible at the interaction points. Checked in Chromium for approach clearance, normal scene navigation and click-through and return from the new east door. The current grades remain L1. [Evidence and limits](docs/ford-arena-exterior-massing-2026-11-23.md#arena-side-elevations-and-practice-wing). Local, uncommitted and unpublished.
- The 192 unit tests, seven focused Chromium tests and production build passed. Both paired-site tests also passed after the final practice-wing trim correction. Reimported the meshes and checked asset hashes and the three rendered views.

## 2026-11-23 - Ford and Arena public frontages (local)

- Registered the architect's site plan to 2024 Oregon orthophotography and cross-checked exterior photos. Added the Arena North Gate vestibule with collision, glazed door banks at both buildings, paved approaches and two schematic Arena stair flights. Moved the interactive points to the modeled frontages and suppressed an illustrative tree in the new paved apron.
- Verified the two model approach points, visible apron and ground agreement, the vestibule collision, directions and the previous standard-viewer behavior in Chromium. Screened the updated footprints against the route graph. Exact thresholds, handrails, complete facade geometry and the remaining gates still need review. [Evidence and parameters](docs/ford-arena-exterior-massing-2026-11-23.md#entrance-and-plaza-refinement). Local, uncommitted and unpublished.

## 2026-11-23 - Ford and Arena full-scene site review (local)

- Added an opt-in development-viewer review that loads both replacement masses and collision footprints together. A DOGAMI-based 5 m ground adjustment fits both building bases and the surrounding surfaces, and four model trees were reanchored while one inside the new footprint was suppressed.
- Verified terrain-raycast, visible-foundation and movement-height agreement, paired collision, clear estimated entrance approaches, search selection, directions and the standard viewer regressions in Chromium. Inspected matched northwest, plaza and south views and sampled the wall footing coverage. Both buildings remain L1 pending review of real entrances, landings and facade details. [Site evidence and limits](docs/ford-arena-exterior-massing-2026-11-23.md#full-scene-site-review). Local, uncommitted and unpublished.
- The production build, all 192 unit tests, four focused Chromium tests, registered asset hash checks and `git diff --check` passed.

## 2026-11-23 - Ford and Arena exterior massing candidates (local)

- Authored two georeferenced review GLBs from the 2024 NAIP mosaic, checked against Oregon orthophotography and state footprint features. Ford now has rotated, stepped volumes and an expressed skylight in the candidate. The Arena has a curved outer volume, stepped oval roof and a projecting southeast wing.
- Compared old and new geometry at two browser viewpoints, checked reimported mesh bounds and triangle counts, file hashes and the 0.42 m route clearance screen. The Arena candidate intersects the old Ford footprint, so review both collision boundaries together. The standalone models are local, uncommitted and unpublished. Runtime and L1 grades are unchanged. Five focused unit tests and three browser regressions for the existing runtime passed. The viewer terrain sampler found maximum candidate base gaps of 6.82 m at Ford and 8.52 m at the Arena.

## 2026-11-23 - Campus terrain evidence for exterior placement (local)

- Acquired two DOGAMI bare-earth GeoTIFFs on the scene's 1 m review grid. Compared the 2023 export with the runtime terrain across all 534 building footprints. The newer layer fully samples 457, partly samples four and misses 73. The separately dated Lane County export covers the remaining cell centers.
- Validated GeoTIFF coordinates and units, reproduced the runtime's triangular ground interpolation, visually checked the coverage map, and verified 534 unique output IDs and the source/derived file hashes. Six fully sampled footprints exceed 1 m median difference and need model/site assessment. No terrain, collision, runtime or level change from this screen. Local and unpublished.

## 2026-11-23 - Carson east casements and outdoor L2 inventory (local)

- Refined 16 upper east window groups with offset metal transoms based on the Carson survey photograph and written window description. Preserved prior components and refreshed the three asset hash records. Reconciled the 534 building IDs and 13 outdoor groups with the existing inventory and used the upstream grading reference. Carson remains L1 pending review of its full exterior.
- Verified 192 JavaScript tests, formatting, production build, asset and override hashes, and the focused browser test. Reviewed front and oblique before/after captures with equal draw counts, camera, selection, sampled collision and entrance data. Round-tripped the overlay GLB with exact mesh attributes. Local and uncommitted. Not pushed or deployed.

## 2026-11-16 - Scrollable building cards on mobile (release candidate)

- Long building information now scrolls within the viewport; touch scrolling remains available in portrait and landscape, and the Enter action remains reachable. This change was integrated on top of the later landmark and fixed-person work already on main; earlier local working files were retained separately.
- Verified 191 JavaScript unit tests, the Vite production build, formatting and both 390×844 and 844×390 touch-browser regression cases. The previous main-branch full browser CI failed with multiple timeouts and interaction failures; these targeted checks do not establish that the full suite is fixed. Publication and deployment are to be verified after push.

## 2026-11-03 - Asset refinement inventory (local)

- Added a maintainable inventory covering 534 exterior identities, 534 planned building-specific interiors and 13 existing environment, prop, shared-interior and character/animal entries. The user-specified baseline assigns Knight exterior level 2 and other existing assets level 1; absent interiors remain ungraded. Levels 3–5 await user criteria.
- Validated unique IDs, both building ID sets against the manifest, status/level assignments and evidence paths. Inventory is local and uncommitted; no publication or model changes. See [inventory](docs/asset-refinement-inventory.md).

## 2026-11-03 - Knight Library north facade refinement (local)

- Refined the two entrance pavilions, window plaques, spandrel and cornice in the existing Architectural Toon palette; retained building identity and geographic massing. Source evidence and inferred dimensions are recorded in [the refinement note](docs/knight-refinement.md).
- Blender 4.5.15 rebuilt the pilot and expansion. The expansion audit passed: 534 unique identities and no embedded images. A standalone Blender render was visually inspected, and all 42 preview unit tests passed; a local browser review confirmed the campus placement, north-facing facade and toon materials with no console warnings or errors; hardware performance was not tested. Existing illustrative vegetation obscures portions of the building. Local work only; not committed or published.

## 2026-11-01 — Publication confirmed: 0.13.0 deployed and anonymously verified

- Implementation [ba2aeb8](https://github.com/williamQ96/open-campus-uo/commit/ba2aeb8a8649023973990274e3e5b51f835ba4a5) is pushed and [GitHub Pages deployment](https://github.com/williamQ96/open-campus-uo/actions/runs/41349051268) succeeded. [Live explorer](https://williamq96.github.io/open-campus-uo/) returns anonymous HTTP 200 with iteration 16 and 534 entrances.
- Live checks passed: Chapman Hall card and exact placeholder, selected-label suppression, model hover/click, hero-free Overview classroom with no hero/outdoor-GLB requests, exact outdoor pose/framing restoration, ordinary E-entry playable hero with Follow/First-person, and 390 px touch walk/full-drag run/cancel with no Run button or page overflow. Zero page errors. All three remote campus/ground/classroom GLB hashes match local files. See [production evidence](data/metadata/release-v013-verification.json); diagnostic screenshots remain local.
- The published lock pins clean upstream implementation 16e754a (pipeline 0.12.0 / template 0.4.0). [Upstream CI](https://github.com/williamQ96/open-geospatial-to-3d-reconstruction-pipeline/actions/runs/41348974431) succeeded completely. Downstream source/media/assets/geography/ground audit succeeded. At this record, [the downstream complete browser workflow](https://github.com/williamQ96/open-campus-uo/actions/runs/41349051286) is still in_progress; its format, JS and build steps succeeded, with complete browser regression running. This does not claim a finished remote browser suite. Local prior scenario results remain preserved separately.
- This documentation/evidence-only confirmation uses [skip ci] and changes no runtime, asset or deployment. Historical pending/local entries retain their original capture context. Development logs remain downstream, methodology updates upstream; attachments and local diagnostics stay excluded.

## 2026-11-01 — Publication batch: Open Campus: UO 0.13.0

User authorized pushing both accumulated local iterations and deploying Pages. This release combines iteration 15 analog phone walk/run, 534 inferred portals and exportable shared classrooms with independent world/GPU lifetime, and iteration 16 Overview cards, hero-free room inspection and subtle hover. Shared runtime is synced to clean upstream implementation 16e754a918e87d77cebc8e511e5932191f8d4924 (pipeline 0.12.0 / template 0.4.0), dirty=false; historical model generation, phase15/16 local evidence and reconstruction pins retain their original provenance. Local verification passed 34 upstream Python, 42 JS per repository and full upstream 17-case browser suite, with consumer search/room/card/phone/navigation/landmark scenarios. Source/model geometry is retained and the new original classroom GLB is registered. This entry prepares publication; successful Actions and anonymous live checks will be recorded after deployment. Development logs/art/evidence stay downstream, reusable methods upstream; attachments and local screenshots/traces are excluded.

## 2026-11-01 — Local pending iteration 16: Overview building card, observer rooms and hover

- **Overview selection:** clicking a label or building body, or choosing a search result, opens a single building-anchored card. Name at top, exact `to be fill` information placeholder, Enter at bottom, close button. Hide only the selected building's ordinary label; restore on close or character view. Keep other labels/decluttering, world anchoring, search framing, portrait/landscape limits and the existing character-mode selection panel.
- **Observer room:** Overview Enter now loads an explicit overview inspection document with open ceiling, orbit controls and no indoor hero object/model request. The outdoor hero stays at its saved campus position. Return restores that position and the prior Overview framing. Ordinary Follow/First-person door entry remains a playable three-view classroom. Inspection mode is carried in the URL and uses the existing isolated-world/GPU lifetime; no hidden live campus is added.
- **Mouse hover:** small emissive lift for individual buildings, stronger persistent selection, clearing hover without clearing selection. Batched context resolves one stable footprint ID with boundary tolerance and uses a per-building source-footprint edge cue, preserving material batches. One pending mouse pick at most every 80 ms; skip drags/modals, clear on pointer leave; no touch hover. No quality settings or geographic/model assets are reduced or regenerated.
- **Verification:** 34 upstream Python, 42 JS per repository, full upstream browser 17 cases, both format/build checks pass. Initial downstream focus run passed 7/9; two test-only assumptions used a live :visible locator and expected an off-camera label to appear. Stable-ID targeting and explicit facing corrected those tests; final card/hover/phone/observer scenarios passed 3/3, search/ordinary-room scenarios 6/6, and navigation/landmark/material checks 4/4. Native UO review confirms Chapman Hall card text, hidden label, heroPresent=false / player=null / original outsidePlayer retained, no character-model request, exact outdoor pose/framing recovery and zero page errors. See [structured evidence](data/metadata/phase16-verification.json) and [design guide](docs/interiors-mobile.md). Screenshots remain local under artifacts. The existing Vite large shared-code advisory remains; no phone-FPS claim.
- **Ownership / status:** generic implementation and card/observer/hover methods are maintained locally upstream with separate method records. UO profile iteration 16 and these project records remain downstream. All 43 managed runtime hashes match upstream; dirty=true honestly identifies uncommitted work. This iteration and the prior local batch are not committed, pushed or deployed; published 0.12.0 and all historical model/reference evidence are preserved. Local preview: http://127.0.0.1:5173/.

## 2026-11-01 — Local pending iteration 15: analog mobile movement and building interiors

- **Mobile behavior:** Follow and First person now map lower-half drag continuously from stationary through walking to 4.6 m/s running (6 px dead zone / 48 px full stick); upper-half looking remains independent. Removed the separate Run button. Actual displacement controls the gait threshold and distance-based footsteps; keyboard/Shift/jump and touch cancellation remain.
- **Entrances / shared classroom:** all 534 building records have lightweight original green/gold inferred doorways; all 534 approach points pass the existing footprint-collision audit. Mouse click or touch enters in every camera mode; E and an Enter button work nearby in character modes. All buildings share an original inferred 24 × 18 m classroom, 15 desk/chair sets, teaching desk, board, windows, ceiling, furniture collision and exit. Indoor three views, familiar movement and audio remain; Overview opens the ceiling. These are estimated doors and a generic room, not verified real entrances, accessibility or UO floor plans.
- **World lifetime / return:** dynamic campus/interior entry plus full-document navigation, explicit pagehide renderer/GPU disposal and BFCache reconstruction keep one active world. Indoor production requests contain no outdoor GLBs or campus code chunk. Restore outdoor position, hero facing, camera pose/framing/mode, density, motion and display/sound settings from same-tab session state; denied/invalid storage falls back to the regular map start. Navigation, selection, NPC trajectories, beta and developer state restart. The stable-ID doorway override contract allows later correction and independent indoor detail.
- **Open assets / methodology:** original classroom GLB is 162,700 bytes (10 meshes / no embedded images), SHA-256 397a9825a4efe1c2d9136f80c2b9ef056254148b9c023ccbcbb4485ed450489e, registered under CC BY 4.0. Parametric code and export script are Apache-2.0. No new reference photos or third-party assets; existing campus/ground geometry and provenance stay unchanged. Generic runtime/design/indoor-lifetime policy are implemented locally upstream with a separate methodology log; project art/evidence and this log stay here.
- **Actual verification:** 34 upstream Python; 40 JS per repository; both format/build checks passed. Full upstream browser 13 passed before the added storage-denial case, then final 4 interior cases passed. Downstream full run passed 27/28; the sole failure was a stale iteration-14 feedback assertion, corrected to use the current profile. Focused mobile/audio/feedback/interior rerun passed 10/10, followed by final 4/4 interior cases including denied storage. All 29 current browser cases are covered across those runs; this is not a claim of a fresh single 29-case full run. Assets 23, building IDs 534, semantic paths 70 / parking 20 and ground-height audit passed. Production-preview test confirms exact return position/view, saved Low density / No motion / muted sound, zero outdoor GLB/code requests and zero page errors. See [design](docs/interiors-mobile.md) and [structured evidence](data/metadata/phase15-verification.json). Existing Vite shared-code size advisory remains.
- **Final polish:** the hero faces the teaching board when entering, and Follow camera height stays below the ceiling. The final consumer E-entry/return smoke case passed after this adjustment; formatting/build remain passing.
- **Status:** local uncommitted changes only; no push or deployment. Published 0.12.0 remains unchanged. Viewer lock matches all 41 upstream managed files and reports dirty=true against the actual upstream base. Historical reconstruction locks/evidence and user attachments are preserved. Local viewer is available at http://127.0.0.1:5173/.

## 2026-10-31 — Publication confirmed: 0.12.0 deployed and anonymously verified

- Implementation [f26e5a5](https://github.com/williamQ96/open-campus-uo/commit/f26e5a511b471ad9095baeebb62be863a1011ca3) is pushed and [GitHub Pages deployment](https://github.com/williamQ96/open-campus-uo/actions/runs/41277741074) succeeded. [Live explorer](https://williamq96.github.io/open-campus-uo/) returns anonymous HTTP 200 with iteration 14, adaptive Overview near=32 m, rigged hero, 18 cloud clusters, Mid 29 instances and static haze cache off.
- Production search, three views, No density, beta start/exit and 390 px no-overflow layout passed; zero JavaScript errors. The 34,638,580-byte campus model and 9,630,380-byte ground layer match local SHA-256. See [production evidence](data/metadata/release-v012-verification.json).
- Clean upstream implementation 64ed0a2 is pinned; [upstream checks](https://github.com/williamQ96/open-geospatial-to-3d-reconstruction-pipeline/actions/runs/41277680207) succeeded. Downstream source/media/asset/geography/ground audits succeeded. At this record, [the complete downstream browser workflow](https://github.com/williamQ96/open-campus-uo/actions/runs/41277741143) is in_progress (awaiting final result); local complete 24-case browser integration already passed. This is not a claim of a finished remote browser run.
- This evidence-only follow-up uses [skip ci] after a successful Pages build and anonymous production verification; it changes no runtime, assets or deployment. Historical local preparation records are retained and superseded for publication status. Development records stay downstream, methods upstream; attachments and local traces are excluded.

## 2026-10-31 — Publication batch: Open Campus: UO 0.12.0

User authorized pushing all accumulated local changes and updating Pages. This release combines phases 12–14: roofs and seeded semantic activity, developer tools, Zombie School and restart, sky/clouds/ground coverage, adjustable motion, pedestrian detours, and depth/quality-preserving CPU fixes. Static haze caching remains off. The runtime is synced to clean upstream `64ed0a21898d8f156bc8657595a5407629491bb1` (pipeline 0.11.0 / template 0.3.0), with dirty=false; historical geometry and local measurement records retain their actual prior provenance. Tests already passed 34 upstream Python, 35 JS in each project, 9 upstream and 24 downstream full browser cases, both format/build checks and asset/media/geographic audits. This commit prepares publication; successful Actions and anonymous live checks will be recorded after deployment. Development logs/assets stay downstream; methods remain upstream. User attachments, traces, raw local data and Blender backups are excluded.

## 2026-10-31 — Pending local iteration 14: distant flicker and quality-preserving rendering assessment

- **Bug diagnosis/fix:** controlled same-pose tests reproduced pale roof stripes with a 0.08 m near plane and removed them by changing only near to 16 m. The default viewer now derives a conservative Overview near plane from the static map bounds with 8 m padding, a one-tenth empty-space distance and downward power-of-two quantization, capped at 64 m; the default campus view uses 32 m. Follow/First person and inside-bounds views retain 0.08 m. Roof/paving materials, source geometry, FOV and far coverage stay intact.
- **Default optimization:** render all 63 world-anchored labels through a separate small CSS scene; retain 184 static map transforms; cache identical minimap raster inputs and avoid replacing unchanged coordinate text. Dynamic actors, label projections/pinning/update frequency, route invalidation, three views, antialiasing, pixel ratio, lighting and population are retained. No asset regeneration or model simplification.
- **Assessment:** native headless Chrome/RTX5090 steady orbit label CPU time measured 0.334→0.191 ms (about 43% less); render submission 1.405→1.249 ms. Geometry is identical at 1,585,723 counted mesh vertices, 947,049 steady rendered triangles / 229 draw calls, same pixel ratio. A CPU-throttled/DPR2 stress run also reduces label work. Native Chrome was already near the 120Hz cap; these are subsystem gains, not a 40% overall FPS or embedded-browser/phone guarantee. The reported embedded-browser slowdown was not reproduced in that separate native setup.
- **Not adopted by default:** optional static spatial-haze field caching preserved the tested Toon/PBR image to one channel unit in one pixel, but repeated GPU trials gave small, unstable benefits while adding 5,166,728 attribute bytes with CPU/GPU copies and load work. Keep cache_static_haze=false in UO; default extra cached vertices/attribute bytes are zero. Preserve the experiment and exact comparative records rather than claiming a general win.
- **Verification:** 34 upstream Python, 35 upstream and 35 downstream JS cases passed; full browser suites passed 9 upstream / 24 downstream. Both formatting checks and production builds passed. Audits verified 22 asset files, 17 source images and all 534 building identities; GLB/Blender/image inputs and historical provenance remain unchanged. Runtime hashes match upstream with dirty=true. See [report](docs/overview-performance.md) and [structured verification](data/metadata/phase14-verification.json). Vite's existing chunk advisory remains.
- **Ownership/status:** generic depth, render caching and evidence-led optional-cache methods are local upstream with a separate methodology entry. Campus measurements, review outputs, profile iteration 14 and this development log remain downstream. Work remains uncommitted, not pushed or deployed; both base commits and the published site remain unchanged. No public profiling API or analytics events were added; harness references exist only in isolated test pages.

## 2026-10-31 — Pending local iteration 13: sky, comfort, detours, restart and ground coverage

- **Behavior:** blue gradient sky with 18 merged rounded-block cloud clusters; reduced-motion-aware drift. First-person motion is now No/Low/Mid/High, default Low, with 0/3/6/10.5 mm maximum vertical sway, proportional lateral motion, zero roll and no change to footstep/animation contacts. System reduced motion takes precedence.
- **Collision recovery:** walking students wait, attempt a bounded bypass inside inset authored pedestrian paving, then rejoin their fixed route at normal speed. Preserve holes/building/road exclusions, cache waypoint heights, use consistent contact margins and permit at most one planning request per frame. Narrow or blocked passages still yield; no habitat fallback.
- **Zombie recovery:** height-aware contact ends the round once and freezes play. A centered You are dead modal sits above a 30% black world shade below the UI. Escape does not dismiss it. Restart reloads the original T-junction spawn/facing and all fresh-page defaults, including Overview, Mid density, Low sway and beta/developer off.
- **Ground development:** archive a second public-domain USDA NAIP reference covering the full 2 × 2 km (two tiles acquired 2024-06-08). Use broad smoothed color cues plus inferred aprons/lawns/urban concrete/asphalt, with original matte grain. Preserve exact source dates, export extent, license and SHA in the image directory; Google screenshots remain context-only. New editable `assets/landcover/eugene-ground.blend` and texture-free `landcover.glb` add 9,630,380 bytes / 320,000 triangles. Retain the original terrain for physics/checks while drawing a single full base; fix duplicate-ground depth flicker. Existing roads and 534 building identities stay unchanged in this phase.
- **Verification:** 34 upstream Python, 31 upstream and 31 downstream JS cases passed; 8 upstream browser cases and the full 21-case downstream suite passed, followed by two new ground/material/mobile-modal cases. Both formatting checks and production builds passed. Audit verified 22 asset files, 17 source images, 70 semantic paths / 20 prop slots, all 534 building identities and the new foundation's original heightfield coordinates (maximum float export error 0.00000376 m). No embedded image textures. Review screenshots and structured checks are linked in the [phase guide](docs/phase13-environment-comfort.md) and [evidence](data/metadata/phase13-verification.json). Vite's existing chunk advisory remains; no physical-device FPS claim. The final shade/label stacking correction then passed four focused consumer browser cases and regenerated both builds.
- **Ownership / status:** generic rendering, comfort, bounded bypass and terminal-state contracts are maintained locally in upstream, with its separate methodology log. Images, classification, Blender/GLB assets, screenshots and this project log stay downstream. Current phase 12 + 13 work remains local, uncommitted, not pushed or deployed; base commits and the published site are unchanged. The managed-runtime lock honestly remains dirty.

## 2026-10-31 — Pending local phase 12: gait bug fixes, roofs, semantic templates and Zombie School beta

- **Bug fixes:** replace the independent animation/audio clocks with one actual-displacement gait phase. Explorer walk/run are 1.7/4.6 m/s and footfall spacing 0.95/1.5 m; ordinary walk cadence is about 1.8 contacts/s rather than the former >4/s. Sampled 65 poses of the delivered GLB and set its contact offset to 0.15625 cycles; retain source hash and markers in `data/metadata/gait-calibration.json`. First-person sway is limited to 3 mm vertical / 1 mm lateral with zero roll, optional and reduced-motion-aware. Mobile hold-to-run supports escaping chase mode and releases on contact end/reset.
- **Roof development:** explicitly treat all 534 identities using inferred gable/metal/tile/slate or flat/parapet/seam/skylight/service grammar, with a smaller background budget. Landmark source geometry is retained with roof color/detail treatment; no new photo evidence or photoreal claim. Save a new editable source at `assets/roof-refinement/eugene-campus.blend`, preserving previous campus/pilot files. Reopening it verified 534 independent identities and no assigned legacy gray `roof` material. GLB remains 93 semantic meshes, now 34,638,580 bytes versus 25,382,236 before; this is an explicit download/geometry cost increase. Successful temporary export replaces the served GLB atomically.
- **Activity development:** 70 precompiled routes (14 pedestrian, 8 driving, 40 grass, 8 tree) and 20 fixed parking slots, checked against authored surface masks. No cross-habitat graph fallback. The activity-v1 snapshot is archived; activity-v2 stores heights and original bends while navigation remains v1. Selected tree anchors are committed in config: regeneration produces identical bytes without ignored preparation artifacts.
- **Demand-generated templates:** shared base assets plus only active instances; Mid 29 / High target 74 / No zero, with actual destruction/disposal rather than a hidden High pool. Versioned per-ID seeds replay independent student m/f presentation, bounded normal height, continuous skin RGB, six hair styles, five bag styles, colors, speed/run state; vehicles/riders and squirrels vary too. Merge accessory parts by bone attachment. Ordinary animation performs no building/terrain classification each frame; no device FPS claim is made.
- **Developer entry:** About → Developer mode, default off; click an unobstructed NPC to inspect/copy template version, seed, properties, fixed path/slot and current state. Removing the object or disabling the entry clears the panel. Beta monsters are also inspectable; the entry is reserved for later tools.
- **Beta development:** first-level Beta functions tab beside Settings/About. ZOMBIE SCHOOL!!! is opt-in and saves/restores ordinary density; enabling it destroys civilians/props and spawns up to 28 uniform original chibi monsters on clear terrain within 160 m. They wander within 12 m at 0.45 m/s, attract at ≤30 m, chase at 2.2 m/s, release beyond 60 m and reset the wander center at their current location. Shared geometry/material, collision, throttled obstacle routing, pause-in-dialogs and full exit disposal are implemented. No combat/damage was added.
- **Verification:** 34 upstream Python cases, 26 upstream and 23 downstream JS tests passed. Full browser regression passed 6 upstream / 19 downstream cases; the calibrated rig/audio change then passed its focused browser case. Both formatting checks and production builds passed. Asset audit verified 20 files, media audit retained 16 source images, semantic masks/routes/slots passed, and all geographic source identities/records were preserved. Local visual checks covered roofs, six student accessories/hairstyles, the monster and developer panel. An initial touch-release test used the wrong CDP contact; correcting the fixture yielded passing native release checks. Vite's existing large-chunk advisory remains; no physical-device FPS benchmark is claimed.
- **Method flow / status:** reusable compiler, seeded templates, gait calibration hooks, developer and reversible beta lifecycle / Zombie School template are implemented and documented in the sibling upstream. These campus configurations/assets and this development record remain downstream. Work is local, uncommitted and not pushed/deployed; bases remain downstream `30b20091909811ffd003960bb5ddf4260b0b3c42` and upstream `c02f6cd3098dcff2635f4d9a347f9308639bc1f3`. The shared runtime lock accurately records `dirty: true`; published versions/site remain unchanged. See [phase guide](docs/phase12-npc-beta.md).

## 2026-10-31 — Publication confirmed: both repositories pushed and Pages updated

- **Live site:** [Open Campus: UO](https://williamq96.github.io/open-campus-uo/) is updated and accessible without login. The deployed implementation is [`b6a9cc54d8beac7a19574601faf4f94381d3afcb`](https://github.com/williamQ96/open-campus-uo/commit/b6a9cc54d8beac7a19574601faf4f94381d3afcb), application 0.11.0.
- **Upstream:** reusable implementation [`6b15ce8`](https://github.com/williamQ96/open-geospatial-to-3d-reconstruction-pipeline/commit/6b15ce8878051dbbd0928d4332f507e6a5df4780) and methodology publication record [`c02f6cd`](https://github.com/williamQ96/open-geospatial-to-3d-reconstruction-pipeline/commit/c02f6cd3098dcff2635f4d9a347f9308639bc1f3) are pushed. The clean viewer lock intentionally pins the implementation revision; the later record changes only methodology documentation.
- **GitHub checks:** [upstream implementation](https://github.com/williamQ96/open-geospatial-to-3d-reconstruction-pipeline/actions/runs/41264186786), [upstream record](https://github.com/williamQ96/open-geospatial-to-3d-reconstruction-pipeline/actions/runs/41264324084), [downstream checks](https://github.com/williamQ96/open-campus-uo/actions/runs/41264257199) and [Pages deployment](https://github.com/williamQ96/open-campus-uo/actions/runs/41264257127) all succeeded. The committed-source integration includes all 16 downstream browser cases and asset/media/geographic audits.
- **Production verification:** anonymous HTTP 200 and a ready 3D scene; the deployed 25,382,236-byte campus GLB matches its source SHA-256. Mid has 29 ambient/prop collision bodies including eight squirrels; No clears them. Three views, building search and feedback dialog work. Music, footstep and squirrel file bytes match local originals/exports. A 390 px layout has no horizontal overflow, and the page reports no JavaScript errors. No real feedback issue was created. See [structured production evidence](data/metadata/release-v011-verification.json).
- **Record ownership / provenance:** project development and deployment records remain here; the upstream keeps methodology records only. Historical reconstruction/art source hashes and build-time states were preserved. Chat attachments and Blender backups were not uploaded.
- **Confirmation commit:** this final documentation-only record and current-status wording do not change the tested/deployed runtime. The commit uses `[skip ci]` to avoid repeating the complete test suite for publication evidence; all implementation checks and deployment results above refer to their exact tested commits.

## 2026-10-31 — Publication batch: Open Campus: UO 0.11.0

- **Scope:** publish the accumulated local batches together: fixed walking-route origins; photo-pattern landmark/campus refinement, 534 stylized building records and exterior haze; four-level campus density, open squirrels and collision; music, grounded footsteps, reduced-motion-aware first-person sway; downstream GitHub feedback drafts. Existing three views, search, minimap, navigation and mobile controls remain available.
- **Ownership:** this development log and campus assets stay downstream. Only generic methods, template code and the methodology log were published upstream. Chat attachment folders, generated test artifacts and Blender backup files are excluded.
- **Upstream pin:** runtime upgraded through the hash-checked sync tool to clean upstream commit `6b15ce8878051dbbd0928d4332f507e6a5df4780` (pipeline 0.10.0, template 0.2.0). The viewer lock now truthfully records `dirty: false`. Historical asset-generation locks, model hashes and the art layer's actual build-time dirty provenance are preserved; the model is not relabeled as regenerated.
- **Verification:** before publication, 32 upstream Python tests, 19 upstream/16 downstream JS tests, formatting/builds and asset/media/geographic-invariant audits passed. Full browser integration from the implementation batch passed 4 upstream and 16 downstream cases. GitHub Actions will validate committed source bytes and build/deploy the static site. Completion and live checks are recorded below after they finish.
- **Status:** user authorized push and website update for all local batches. Upstream implementation is pushed; this downstream commit prepares the Pages publication. The prior local-only entries remain historical records. See the subsequent deployment record for confirmed online status.

## 2026-10-31 — Pending local iteration 11: density, wildlife, sound and feedback

- **Purpose / behavior:** replace two switches with one No / Low / Mid / High slider, default Mid. No removes moving actors, props and collision bodies while keeping the hero and map. Add a decimated open squirrel model, authored estimated routes with pauses, class-sized capsule volumes, player substep collision and NPC yielding. Density changes actual populations; blocked spawns may reduce targets.
- **Assets:** archive the original Innerscene CC0 squirrel GLB and IntelligentGene / Another Page Studio CC0 Overworld (BGM) MP3. Preserve creator/license evidence and actual file hashes. Provide a 900-triangle, one-material, no-image squirrel GLB (93,480 bytes) and editable Blender source; clear unused imported materials/images before saving the adaptation. The footstep is original deterministic synthesis dedicated to CC0. Credits are visible in About and NOTICE; CC0 sources remain CC0.
- **Audio / motion:** master sound icon beside Directions, default on; retry after a user gesture when autoplay is blocked. Music loops quietly and hidden tabs pause audio. Actual grounded displacement drives footsteps in Follow/First person. Idle, blocking, airborne movement, Overview and dialogs suppress steps. Gentle first-person camera sway is independent of player/navigation coordinates and respects the motion setting and system reduced-motion preference.
- **Feedback:** user approved the native GitHub confirmation flow. Content is required; title and coordinates are optional. Blank titles use a UTC draft identifier plus iteration. Coordinates stay blank until explicitly included. Continue opens a prefilled downstream issue; reporters log in and confirm on GitHub. Preserve drafts, popup fallback and lossless long-body copy/paste. Do not claim creation from the campus page or send content/coordinates to analytics. No test issues were created.
- **Method flow:** generic density/collision, wildlife/audio/profile hooks, walking motion and feedback draft behavior live in the upstream template and were synced with a dirty lock. The early-playable, moderate-fidelity, source-plus-inference, community/developer refinement loop is documented upstream in English/Chinese. Local assets, routes and this development log remain downstream.
- **Verification:** downstream 16 JS unit tests and all 16 browser tests passed; formatting and production build passed. The upstream passed 32 Python unittest cases, 19 JS tests, 4 synthetic browser tests, formatting and build. Source/media audits passed: 19 archived asset files, 16 reference images, and retained geographic invariants for all 534 buildings. Reopening the adapted Blender file verified one 900-face mesh with no image/material texture dependencies; original/runtime MP3 bytes match. Browser tests cover counts at every density (0/7/29/74 bodies), clean-mode removal, audio mute/play, distance-based steps, reduced motion, optional-location feedback and a 320 px header/form. Existing mobile two-finger walking, searches, three views and fixed navigation origins remain tested. Browser rendering uses local Chrome/SwiftShader, not a physical-phone performance claim. Vite retains its existing large-chunk advisory.
- **Evidence:** [interaction guide](docs/ambience-feedback.md), [asset archive](data/asset-sources/campus-life/README.md), `tests/browser/ambience-feedback.spec.js`, `tests/ambience.test.js`. Preview remains available on the local development server. Campus model and geographic source binaries were not rebuilt by this iteration.
- **Publication status:** local and uncommitted; no push or deployment, as requested. Downstream base remains `7c6558d9272b315afad94d234db4778bc0f55d95`; upstream base remains `0361592966089072333ce3bf6eea22772c5d3079`. Viewer lock retains `dirty: true`; iteration 11 identifies the local feedback draft, not a newly published package release.

## 2026-10-31 — Pending local batch: layered campus and background refinement

- **Request:** extend Architectural Toon Realism using photo-derived patterns rather than photographic replication; upgrade peripheral whiteboxes cheaply without changing geographic placement or street/block planning.
- **Modeling:** retain the original pilot Blender source; refine Gerlinger Hall/Annex from two newly archived CC BY 4.0 photographs, and add restrained details to Knight Library, EMU and Johnson Hall. Provide stylized appearance for all 534 records: 135 in the art-priority area and 399 in the background. Generic types, colors and roofs are seeded by stable IDs; source coordinates, footprints and height records remain unchanged.
- **Landscape:** retain the 300-tree aerial-guided pilot and add 300 explicitly inferred trees and additional campus lawns. No new aerial extraction is claimed.
- **Delivery / maintenance:** the new Blender source keeps 534 independently editable building objects, 542 source meshes total. Export-only copies batch 470 anonymous IDs into 21 meshes; the GLB has 93 meshes and is approximately 25.4 MB. The model contains no embedded photographs. Original sources and the old model stay intact.
- **Viewer:** fixed-world exterior haze, desaturation and tint are on by default, with a Background haze switch; the priority area remains clear. Vertex evaluation and terrain-field offset metadata reduce recurring shader/raycast work. Existing interactions, NPC/prop switches and the preceding fixed-start navigation change remain in place.
- **Sources / audit:** [photo evidence](data/metadata/campus-expansion-photo-evidence.json), [per-ID model audit](data/metadata/campus-expansion-audit.json), [implementation/report](docs/campus-expansion.md). The image archive now has 16 approved records. Binary source/model hashes are exact; text provenance retains raw hashes plus an additional portable LF digest to handle Git line endings.
- **Verification so far:** upstream 32 Python tests, 15 JS tests and 4 browser tests passed; downstream 12 JS tests and all 13 browser tests, formatting and builds passed. Geographic identity, original source Blender, image rights/checksums and zero embedded images passed audit. Export-only source granularity is being checked again against the final saved file.
- **Final export checks:** reopening the saved Blender file confirmed 542 source meshes and 534 unique independently editable building identities. The final GLB/source hashes and all 534 runtime identities passed audit; all 13 downstream browser tests passed again against that final export. Shared runtime hashes match both the local upstream files and the deliberately dirty viewer lock. Baseline HEAD/tracking revisions are unchanged.
- **Scope / publication:** project-specific records stay here; only the reusable hierarchy, algorithms, renderer hooks and validation practices go to the upstream methodology log. Downstream HEAD remains `7c6558d9272b315afad94d234db4778bc0f55d95`; upstream base remains `0361592966089072333ce3bf6eea22772c5d3079`. All changes are local, uncommitted, not pushed and not deployed; the local viewer/art records disclose the dirty method revision.

## 2026-10-31 — Pending local batch: stable walking navigation origin

- **Request / reason:** the blue origin followed the avatar and made navigation visually uncomfortable. Freeze the origin at route start.
- **Change:** Follow and First person capture A when Start route is pressed. Walking no longer replans/trims the route or moves the blue circle. The moving player/minimap marker, animated white chevrons and arrival detection remain active.
- **Mode transitions:** First person ↔ Follow retain the same origin. Overview keeps its independent manual A; returning to a walking mode restores the saved walking origin. Explicit Start route captures the current position for a new route; Clear/new endpoint selection resets the saved origin.
- **UI / docs:** English A label now says “You · fixed starting point” for an active walking route; English and Chinese navigation notes describe the behavior.
- **Verification:** focused life/navigation browser tests: **3 passed**, including >6 m movement in both walking modes, unchanged complete route coordinates, mode switching, an explicit restart and Clear. Additional checks are recorded below when complete.
- **Completed checks:** downstream **10 JS tests and all 13 browser tests passed**, including mobile controls, search and jump regressions; formatting and production build passed. Shared upstream template **12 JS tests and 4 browser tests passed**, with formatting/build passing. Local runtime hashes match the viewer lock and upstream files. Both repositories' HEAD and tracking revisions remain at their stated baselines; no commit, push or deployment was performed.
- **Logging:** this is the first maintained project development-log entry. Earlier work remains documented in [the campus life/navigation report](docs/campus-life-navigation.md), [visual refinement](docs/visual-refinement-v0.7.md), and earlier linked reports.
- **Local baseline:** downstream `7c6558d9272b315afad94d234db4778bc0f55d95`; shared upstream base `0361592966089072333ce3bf6eea22772c5d3079`. Changes are **uncommitted and not pushed**. No web deployment is requested for this batch.
- **Viewer lock:** the local lock deliberately records `dirty: true` because it includes uncommitted upstream runtime changes. Before publishing the next batch, commit upstream, re-sync the viewer to a clean revision, verify, then publish only when authorized. Do not relabel the historical reconstruction or art-generation pins.

## 2026-11-03 — Bicycle prop refinement (local, unpublished)

Refined the generic bicycle with open rims, spokes, seat post, crank and pedals; retained existing placement and routes. Regenerated runtime GLB and an additional editable Blender candidate while preserving the prior Blender file. PROP-03 remains level 1; scooter, rider proportions and in-campus review remain open. Production build, finite-vertex checks and a standalone browser review passed; see [details and evidence](docs/bicycle-refinement.md). The shared viewer lock still points to its original props source and must be reconciled on upgrade.

## 2026-11-03 — Environment batch (local, unpublished)

Restored the existing inferred ground layer reference; added generic vehicle hubs, pickup bed and scooter details. Existing bicycle reviewed in campus context. Preserved the upstream viewer baseline and added a separately verifiable local override record. Production build, 42 unit tests, finite-geometry check, local browser review and override hashes passed. The builder may overwrite ground metadata on regeneration; individual surveys and other inventory work remain open. [Evidence](docs/environment-batch-2026-11-03.md).

## 2026-11-03 — Vegetation clearance screen (local, unpublished)

Added a reproducible conservative 2D tree/footprint screen: zero tree centers inside candidate footprints; seven pilot tree crowns flagged for further inspection and none in the expansion snapshot. This is not a 3D intersection test or current tree survey, and does not change geometry or levels. Two exploratory campus views were captured; see [methods and candidate records](docs/vegetation-clearance-audit.md). Existing landcover checker also passed against the restored layer (160,801 vertices, 320,000 triangles and preserved terrain coordinates).

## 2026-11-03 — Cloud shape refinement (local, unpublished)

Varied the scale, direction and lobe arrangement of the existing procedural clouds, preserving their merged mesh and reduced-motion behavior. ENV-07 stays level 1 and seasonal/campus-view review remains open. Production build, 42 unit tests and a direct drift/reduced-motion check passed; [before and after](docs/sky-refinement.md). The downstream sky hash is recorded separately from the upstream viewer baseline.

## 2026-11-03 — Environment triage and provenance (local, unpublished)

Recorded context views for planting, stairs, paving, furniture and the shared room, plus runtime checks of estimated entrances and life density. Knight steps show vegetation crossing the illustrative approach; full pilot regeneration risks overwriting landmark work, so this remains an isolated-mesh correction task. Updated only this pass’s prop source-manifest sizes, hashes and license. Full asset checker now stops on pre-existing campus-expanded GLB and roof Blender hash mismatches from separate landmark work; these were not overwritten. See the [13-entry triage](docs/environment-triage-2026-11-03.md). No levels changed.

## 2026-11-03 — Isolated Knight tree correction (local, unpublished)

Moved one inferred conifer off a decorative Knight stair using a source-pinned runtime vertex patch and editable vegetation-only Blender candidate. Original combined building GLB and roof Blender were not rewritten. The patch checks 68 source positions and 204 split vertices atomically; comparison found no other vegetation vertex-position changes. Browser context review, production build and 43 unit tests passed. Shrubs still intrude and the approach is not surveyed; see [evidence and rebuild limits](docs/knight-vegetation-correction.md).

## 2026-11-03 — Paired understory correction (local, unpublished)

Moved the inferred shrub paired with the previously relocated Knight tree using a second source-pinned patch. The isolated Blender comparison confirms only 68 tree and 63 shrub vertices translated with topology counts unchanged. Browser review, production build and 43 unit tests passed; other planting and actual access remain unverified. [Evidence](docs/knight-vegetation-correction.md).

Final verification after both Knight patches: full-campus browser loading/movement regression passed; nine campus/interior browser tests passed before the shrub follow-up. The full 32-test browser run was interrupted during later work and was not completed. Override and ground checks pass; the global asset checker still reports the pre-existing landmark asset mismatch.

## 2026-11-03 — Landmark provenance and environment rebuild guard (local, unpublished)

Reconciled two obsolete source manifest entries against the earlier Knight build records, matching config/audit hashes and sizes, a successful expansion audit, and a targeted zero-distance Knight Blender/GLB vertex comparison; previous hashes are retained. The 27-file open asset check passes. The campus art builder now stages its Blender and GLB outputs, validates current environment assets, carries verified ground and source-pinned vegetation references for an identical GLB, and stops before replacement if patches no longer match. Five preservation unit checks passed; an isolated real Blender rebuild preserved both patches and ground, while synthetic stale-pin and existing-asset mismatch checks stopped before replacing prior assets. Other rebuild paths and multi-file atomicity remain outside this guard. [Details](docs/landmark-provenance-2026-11-03.md), [rebuild notes](docs/campus-expansion.md#protecting-adopted-environment-layers).

## 2026-11-03 — Portable inventory status alignment (local, unpublished)

Normalized the UO CSV status codes to the upstream template’s `existing` and `planned`; the Chinese guide explains their meanings and the shared classroom fallback. All 1,081 rows were compared: IDs, levels and every other field remained unchanged. The upstream structural validator passed; it does not verify source evidence or assess quality.

Final regression after the environment patches: all 32 browser tests passed in the workspace copy using local Chrome/SwiftShader; this completes the earlier interrupted run. The 43 JavaScript unit tests, five rebuild-preservation tests, 27-file open asset check, ground and expansion audits, override hashes and upstream inventory structural validation also passed. No hardware performance claim.

## 2026-11-03 — 3D vegetation overlap triage (local, unpublished)

Added a reproducible read-only Blender BVH screen of seven earlier 2D tree candidates against their corresponding authored building meshes. Three show surface intersections (two Knight, one EMU); four did not in this limited test. The original stair tree intersects Knight while the edited candidate does not. No additional tree was moved: coarse clearance candidates are roughly 26–30 m away and need better reference/placement review. [Evidence and limits](docs/vegetation-clearance-audit.md#read-only-3d-follow-up). Levels remain unchanged.

## 2026-11-03 — Dated aerial review and rider contact (local, unpublished)

Reviewed the archived 2024 NAIP image and licensed Knight/EMU photos for three intersecting trees. Suppressed one inferred EMU tree whose center is on visible open lawn/paving in the dated image; no speculative 26–30 m relocation was made. Two Knight trees remain unresolved in dense or occluded imagery. The unchanged source GLB contains 600 generated trees and the presentation reports 599 visible. Added a source-pinned reversible patch, isolated editable candidate and rebuild preservation. Adjusted generic bicycle/scooter riders to maintain hand and foot contact across sampled heights. Before integration, production build, 45 JS unit tests, six affected browser tests, six rebuild-preservation tests, isolated Blender build and geometry comparison passed. [Evidence and limitations](docs/environment-refinement-2026-11-03.md). No levels changed.

Post-integration after environment reconnection: verified all candidate and destination hashes before applying once. Production build, 45 JS unit tests, six affected browser tests, six preservation tests, 28-file open-asset check, reference-media audit, expansion/ground audits, override and portable inventory checks passed. Project Blender mesh audit matched its recorded evidence. All remains local and unpublished.


## 2026-11-03 — sourced building cards and exterior plan

Added optional, ID-keyed official UO building information for 32 identities, with sources and checked dates; missing or unavailable information displays an explicit unknown state. This is information coverage, not an exterior level promotion. Added a proposed exterior-only batching plan; Knight remains the only level-2 building example, while other levels are unchanged. The existing individual interiors and campus geometry are unchanged. Staged validation: production build, 45 unit tests, five targeted browser tests including phone sizes and missing data. Viewer override hashes are recorded. Remaining: source and refine the rest of the campus in verified regional batches.


## 2026-11-03 — Johnson rear and planting detail

Added a source-pinned reusable geometry layer for Johnson Hall: simplified rear door, stone surround, canopy and steps, plus photo-inspired flanking shrub masses. The 2012 archived CC BY 4.0 reference, inferred details and before/after visual evidence are recorded in docs/johnson-rear-refinement.md. No base campus GLB or interiors were rebuilt; building and ENV-03 remain level 1. Staged verification: production build, 46 JavaScript tests, seven rebuild-preservation tests, six landmark/card browser tests and a fixed-camera context review. Layer and viewer override hashes are recorded; local only, not published.


## 2026-11-03 — Gerlinger Hall and additional cards

Added photo-informed Gerlinger Hall entrance, railings and illustrative flanking shrubs as a second independently pinned detail layer; the original campus GLB and interiors remain untouched. Source, limitations and controlled context screenshots are in docs/gerlinger-refinement.md. Multi-layer rebuild protection now preserves and validates each layer, including the existing Johnson layer. Six sourced official building cards bring coverage to 38. Flagged an unresolved mismatch between the Annex photo/model and UO 2025 building survey; no Annex geometry was changed. No levels promoted. Staged validation: build, 46 unit tests, eight rebuild tests, six landmark/card browser tests, visual captures and viewer hashes; local and unpublished.


## 2026-11-03 - Building information follow-up

Added ten official UO sourced building entries (48 total) and an automated check of known identities, dates and official HTTPS domains. A browser check verified the Straub card. Known occupants remain partial; no asset grades or interiors changed. Local, unpublished.


## 2026-11-03 - Gerlinger identity and facade correction

Compared official UO survey/site-plan evidence with the approximate existing coordinates: the Annex identity is spatially consistent but the old arched/dormered appearance was wrong. Added an isolated source-pinned modern flat-roof replacement and approximate planted frontage; original GLB remains intact. Deactivated the previous Hall detail layer because its east-elevation reference was placed on the north side, preserving the candidate for a later accurate rebuild. Annex card now cites the Department of Dance. Limitations and visual evidence: docs/gerlinger-annex-correction.md. No level promotion; local and unpublished. Staged validation: build, 48 JS tests, eight rebuild tests, six landmark/card browser tests, dedicated Annex selection, and visual context comparisons.


## 2026-11-03 - Gerlinger Hall east facade

UO plans and source mesh ray samples confirmed the east wall. Added an independently source-pinned, photo-informed east pediment, windows, awnings, entry, balcony rails and approximate planted shrubs; the incorrectly north-placed candidate remains disabled. Updated the card with UO Human Physiology office information. Detail primitives now batch by semantic kind using vertex colors, resolving a browser draw-call ceiling failure while retaining material modes. Source, uncertainty and diagnostic images: docs/gerlinger-east-refinement.md. No grade promotion, base GLB or interiors changed. Staged build, 49 JS tests, eight rebuild tests, landmark/Annex browser checks and visual review passed. Local, unpublished.


## 2026-11-03 - EMU tree 216

Suppressed one inferred tree whose center has no clear canopy on the archived 2024 NAIP aerial; tree 297 remains unchanged because its boundary is ambiguous. The source-pinned patch validates exact exported positions, was regenerated byte-for-byte from the pinned Blender source, and leaves the base GLB untouched. Source trees 600; visible trees 598 including earlier tree 273 suppression. Guard now checks multiple suppression hashes and counts. See docs/emu-tree-216.md for uncertainty and before/after. No grade promotion, interior or building edit. Staged build, 49 JS tests, nine guard tests, affected landmark/Annex browser checks and visual review passed. Local, unpublished.


## 2026-11-03 - Four additional sourced cards

Added official UO information for Computing Center, Jaqua Academic Center, Matthew Knight Arena and McArthur Court. Sourced card coverage is now 53 building identities. Data validation and a Jaqua browser check passed. No level or geometry changes; local and unpublished.


## 2026-11-03 - Johnson north frieze

Corrected the north entablature wording to the historically documented Administration Building using a reversible, source-pinned runtime text layer. Browser canvas renders original text without photo pixels; typography and current condition remain approximate. The original GLB, existing rear layer and interiors remain unchanged. Before/after, source and limitations: docs/johnson-frieze-refinement.md. Building stays level 1. Staged build, 50 JS tests, nine rebuild tests, visual comparison and landmark/material/draw-call browser checks passed. Local, unpublished.


## 2026-11-03 - Three further building cards

Added official UO information for Cascade Hall, Ford Alumni Center and Outdoor Program Barn. Sourced coverage is 56 building IDs; occupants remain partial. Dataset validation and a Cascade browser check passed. No geometry or level changes; local and unpublished.

### 2026-11-03: Friendly Hall west facade

Added a source-pinned, selectable west-facade procedural replacement with archived CC0 photo and official historic assessment evidence. Preserved the original GLB and building identity; the level remains 1. See docs/friendly-west-refinement.md for limitations and validation.

### 2026-11-03: Building card information

Added five official-source building information records for Bean, the Central Power Station, Collier House and the two Living Learning Center entries. Identities and current tenant lists remain subject to verification. See docs/building-information-east-campus.md.

### 2026-11-03: Friendly west details and planting

Added paired-window mullions, entrance column pairs, a belt course and six illustrative shrubs from the existing archived photo reference. Scene selection, render modes and pilot regression passed; no level promotion. See docs/friendly-west-refinement.md.

### 2026-11-03: Villard Hall east

Added a source-pinned, selectable simplified east facade and illustrative planting from a CC0 photo and UO elevation. Other elevations and dimensions remain unverified; level remains 1. See docs/villard-east-refinement.md.

### 2026-11-03: University Hall exterior

Added a source-pinned simplified two-tower exterior and illustrative planting, plus a reusable tapered roof primitive. Historical evidence and gaps are documented; level remains 1. See docs/university-hall-refinement.md.

### 2026-11-03: University and Villard arch details

Introduced reusable two-axis arch geometry; refined University Hall windows and tower dormers and Villard east ground-floor windows. Existing dated references, level 1, and uncertainty remain. See individual refinement documents.

### 2026-11-03: University entries and Villard roof

Added illustrative arched entry bays and stairs at University Hall and tapered Villard roof volumes. Both remain level 1; tree clearance, access and dimensions are unverified. See respective refinement notes.

### 2026-11-03: Anstett south frontage

Added a source-pinned south frontage, illustrative planters, shrubs and benches; enriched its card from UO. Added semantic prop support to the reusable detail layer. Level remains 1; see docs/anstett-south-refinement.md.

### 2026-11-03: Peterson south frontage

Reused the paired-building vocabulary in a source-pinned illustrative south frontage and three shrubs; enriched the card with the UO-listed Oregon MBA. Existing background junctions and dimensions remain unverified; level 1. See docs/peterson-south-refinement.md.

### 2026-11-03: Bench detail and Knight Campus cards

Refined two illustrative Anstett bench backs and armrests, and added two official-source Knight Campus information cards. Rejected two Peterson seam trials due to overlapping geometry; see the corresponding refinement notes. Levels unchanged.

### 2026-11-03: Anstett planter refinement

Added stone rims, soil and varied low vegetation to the two illustrative beds; expanded the reusable palette. Species and current site conditions remain unverified; level unchanged. See docs/anstett-south-refinement.md.

### 2026-11-04: Tykeson north frontage

Added source-pinned simplified glazed frontage, canopy and illustrative planting to the existing approximate envelope. Source, inferred orientation, occlusion and unresolved dimensions are recorded; level remains 1. See docs/tykeson-north-refinement.md.

### 2026-11-04: Susan Campbell Hall

Added a reversible, source-pinned simplified L-shaped exterior and gambrel roof, and a reusable gambrel primitive. Historic source and significant unknowns are documented; level remains 1. See docs/susan-campbell-refinement.md.

### 2026-11-04: Hendricks exterior source audit

Compared the UO survey, aerial context and staged roof candidate. Rejected the candidate because its building boundary is unresolved and it obscures existing details; level remains 1. See docs/hendricks-exterior-audit.md.

### 2026-11-04: Generic transport prop details

Added simple vehicle bumpers, mirrors and window separators and scooter hub, grip and reflector details. Regenerated the GLB and retained level 1; see docs/prop-detail-2026-11-04.md.

### 2026-11-04: Versioned editable prop snapshot

Created a non-overwriting Blender import of the current prop GLB, stored its source hash in the scene and verified all five mesh coordinates and transforms against a fresh import. Procedural source remains authoritative; older Blender files remain preserved.

### 2026-11-04: Straub west frontage

Added a reversible, UO-survey-informed west facade overlay. The footprint, windows and entrance remain approximate; the roof and other sides remain unresolved, and level stays 1. See docs/straub-west-refinement.md.

### 2026-11-04: Condon east entrance

Added a reversible source-informed entrance, approximate terrain-adjusted steps and illustrative planting. Building and environment categories remain level 1; see docs/condon-east-refinement.md.

### 2026-11-04: Fenton south entrance

Added a reversible survey-informed entrance overlay with illustrative steps and shrubs. The source footprint and heights remain approximate; building and environment categories remain level 1. See docs/fenton-south-refinement.md.

### 2026-11-04: Chapman west entrance and two building cards

Added a reversible west-entry overlay and illustrative planting informed by UO surveys; the approximate building and environment entries remain level 1. Refreshed Villard and Chiles cards with scoped UO-sourced occupants. See docs/chapman-west-refinement.md and docs/building-info-2026-11-04.md.

### 2026-11-04: Oregon Hall facade and two office cards

Added a source-informed reversible west-wing frontage overlay; the nearest-roof identity and placement remain approximate and level 1. Updated Lillis and Columbia cards using scoped UO office evidence; see docs/oregon-south-refinement.md and docs/building-info-offices-2026-11-04.md.

### 2026-11-04: Oregon Hall raised lawn

Added a source-informed schematic raised lawn and retaining edge as a reversible non-building layer; dimensions, present conditions and access remain unverified. ENV-05 and ENV-06 remain level 1. See docs/oregon-south-refinement.md.

### 2026-11-04: Collier House and two building cards

Added a reversible survey-informed runtime exterior replacement with approximate roof, porch and addition; prior GLB and interior remain intact and level stays 1. Refreshed Collier and Clinical Services cards with scoped official uses. See docs/collier-house-refinement.md and docs/building-info-collier-clinical-2026-11-04.md.

### 2026-11-04: Collier collision alignment

Added validated source-pinned conservative collision envelopes and routing checks for the reconstructed Collier exterior, retaining the original footprint. Porch and steps are deliberately blocked; graph and browser checks passed. See docs/collier-house-refinement.md.

### 2026-11-04: Venue cards and exterior boundary review

Updated McArthur and Hayward cards with scoped UO-sourced program uses; documented McArthur/Esslinger footprint overlap and rejected an unaligned Clinical Services roof candidate. No geometry was added in this review.

### 2026-11-04: Outdoor Barn solar illustration and arena card

Added a reversible, source-informed illustrative solar array and validated primitive rotation. Exact roof identity and array configuration remain unverified; level stays 1. Added a sourced basketball home-venue association to the Matthew Knight Arena card. See docs/outdoor-barn-solar-refinement.md and docs/building-info-arena-2026-11-04.md.

## 2026-11-04 — provisional Volcanology identity

Added a source-pinned optional identity annotation and scoped official-source faculty-office card for roof-399a0551. Map match is approximate, original manifest unchanged, level remains 1. Rejected facade candidate due to terrain and roof intersections. See docs/volcanology-identity-audit.md. Verified 62 unit tests, 6 targeted browser tests and production build.

## 2026-11-04 — illustrative Volcanology south elevation

Added a source-pinned, photo-informed south facade for the provisional map match after testing terrain and roof heights and checking front and oblique browser views. Identity and dimensions remain uncertain; level 1 and original entry/collision data remain unchanged. See docs/volcanology-identity-audit.md.

## 2026-11-04 — Anstett landscape furniture

Added two illustrative globe lamps and a seasonal basket to a separate source-pinned Anstett landscape layer, based on the archived 2019 reference. Positions, species and conditions remain uncertain; levels remain 1. See docs/anstett-south-refinement.md.

## 2026-11-04 — four generic road-vehicle models

Refined four procedural vehicle kinds and corrected the pickup windshield; added SUV to the export and a matching six-model Blender snapshot. Scene placement and collision are unchanged, PROP-02 stays level 1. See docs/vehicle-family-refinement-2026-11-04.md.

## 2026-11-04 — pilot bench family

Source-pinned selection and reusable environment geometry refine nine existing bench backs and armrests while retaining seats, lamps, locations and original GLB. Runtime merging retains the draw-call budget. Existing path/ground placement uncertainty remains; PROP-01 stays level 1. See docs/pilot-bench-batch-2026-11-04.md.

## 2026-11-04 — regional fern-like planting

Refined three existing inferred planting clusters with reusable fern-like foliage and source-pinned suppression, merged into the existing understory batch. Eight candidates remain unchanged due to partial paving/building conflicts; species and locations unverified, ENV-03 stays level 1. See docs/pilot-ferns-2026-11-04.md.

## 2026-11-04 — plaza planting conflicts

Suppressed three inferred plaza planting clusters after comparing existing paving and 2024 USDA NAIP; no locations were guessed. Added source-pinned reusable environment patch list and rebuild checks. Five other candidates remain uncertain; ENV-03 and ENV-05 remain level 1. See docs/plaza-plant-clearance-2026-11-04.md.

## 2026-11-04 — pilot globe lamp family

Refined eight existing illustrative lamps with reusable stepped bases and globe supports, merged into the existing metal batch. Three locations remain unaltered pending review; styles and positions are not surveyed, PROP-01 stays level 1. See docs/pilot-lamps-2026-11-04.md.

## 2026-11-04 — Anstett south elevation

Reworked the source-pinned south facade in one photo-informed pass: corrected wing window bays and added brick piers, entry surround, central motif and twin stair walls. Existing landscape components and original GLB remain; dimensions and other elevations unverified, level 1. See docs/anstett-south-refinement.md.

## 2026-11-04 — Collier multi-elevation exterior

Used labeled UO 2018 historical photos to add two schematic east porches, west chimney, roof/eave and porch details. Added conservative collision envelopes for the new visible geometry; original footprint, GLB, vegetation and interiors are preserved. Dimensions and present conditions remain unverified, level 1. See docs/collier-house-refinement.md.

## 2026-11-04 - Villard multi-elevation exterior

Added schematic north and south facades, corner roofs, north steps and conservative collisions using the UO 2017 historic assessment. Existing east elevation, footprint, GLB and interiors remain. Dimensions and accessibility remain unverified; level 1. See docs/villard-east-refinement.md.

## 2026-11-04 - Susan Campbell multi-elevation exterior

Added schematic multi-pane windows, six wing dormers and conservative collision volumes, using the UO historic survey. Removed overlap-buried details; original layout, source GLB and interiors remain. Entrances, exact details and accessibility are unverified; level 1. See docs/susan-campbell-refinement.md.

## 2026-11-04 - Condon original entry and addition

Added schematic entry cornice, addition facade frame and flat-roof edge guided by UO survey. Source mesh, landscape, navigation and interiors remain unchanged. Exact dimensions, unviewed sides and accessibility remain unverified; level 1. See docs/condon-east-refinement.md.

## 2026-11-04 - Friendly Hall multi-elevation exterior

Used UO historic elevation and roof plans to add schematic north, south and east facade details, a mansard-like roof and conservative collision boxes. Prior west details, vegetation, source GLB and interiors remain. Wing massing, grading and accessibility remain unverified; level 1. See docs/friendly-west-refinement.md.

## 2026-11-04 - Chapman multi-elevation exterior

Added schematic north and south cornices and sash detailing using UO historic assessment and existing glass geometry. Original flat roof, west entrance, GLB, vegetation, navigation and interiors remain. Entries, grading and accessibility are unverified; level 1. See docs/chapman-west-refinement.md.

## 2026-11-04 - Fenton orientation correction and stacks

Oregon archive identified the previously south-placed principal entrance photo as the east elevation. Relocated the schematic bay, removed steps pending grade verification, and added illustrative south/west stacks windows and roof rail. Original GLB, landscape and interiors remain. Real grade, details and accessibility remain unverified; level 1. See docs/fenton-south-refinement.md.

## 2026-11-04 - Gerlinger multi-elevation exterior

Used UO historic views to add schematic south windows, louvers and dormers, plus north wing windows. Prior east layer, source GLB, vegetation, navigation and interiors remain. Base-mesh north pediment provenance, grade, access and current details remain unverified; level 1. See docs/gerlinger-east-refinement.md.

## 2026-11-04 - Oregon Hall east-wing exterior

Added schematic four-level east-wing window bands and roof-edge trim informed by UO survey; the unphotographed east side is extrapolated. Preserved west facade, planter, source GLB, vegetation, navigation and interiors. Identity, boundaries and access remain unverified; level 1. See docs/oregon-south-refinement.md.

- 2026-11-04: Added source-pinned schematic McKenzie Hall west/east exterior overlays; see docs/mckenzie-exterior-refinement.md for sources, visual checks, collision caveats and remaining level-1 gaps.

- 2026-11-04: Added source-pinned schematic Allen Hall west exterior overlay and consolidated adjacent Anstett vegetation and prop draws; see docs/allen-west-exterior-refinement.md for sources, visual checks, collision caveats and remaining level-1 gaps.

- 2026-11-04: Added source-pinned Carson Hall schematic exterior, source-checked wall recolor and rebuild preservation; see docs/carson-exterior-refinement.md for evidence and level-1 limitations.

- 2026-11-04: Added source-pinned PLC tower facade and nearby planting batching; corrected Carson navigation test axes. See docs/plc-tower-refinement.md and docs/carson-exterior-refinement.md.

- 2026-11-04: Added source-pinned schematic museum west exterior and pointed-arch geometry, with nearby planting batching; see docs/museum-west-refinement.md for evidence and level-1 limitations.

- 2026-11-04: Added source-pinned Bean exterior study and wall recolor with nearby planting batching. See docs/bean-exterior-refinement.md for sources and level-1 limitations.

- 2026-11-04: Added source-pinned LLC North exterior study, wall recolor and guarded source-building mesh consolidation. See docs/llc-north-refinement.md for references and level-1 limits.

- 2026-11-04: Added source-pinned LLC South facade, wall color and guarded local roof reconstruction. See docs/llc-south-refinement.md for references and level-1 limits.

- 2026-11-04: Added source-pinned natural and cultural history museum exterior study and wall recolor. See docs/natural-museum-refinement.md for evidence and level-1 limits.

- 2026-11-04: Added source-pinned central power station exterior study and wall recolor. See docs/power-station-refinement.md for evidence and level-1 limits.

- 2026-11-04: Refined the reusable generic scooter and regenerated its prop export; see docs/scooter-detail-2026-11-04.md for evidence and level-1 limitations.

- 2026-11-04: Refined the generic bicycle and saved verified six-prop Blender snapshot; see docs/bicycle-drivetrain-2026-11-04.md.

- 2026-11-04: Refined nine illustrative pilot bench seats with source-pinned slats; see docs/pilot-bench-seats-2026-11-04.md.

- 2026-11-04: Refined reusable fern fronds at three existing sites; see docs/fern-arched-2026-11-04.md for evidence and limitations.

- 2026-11-04: Added reversible source-pinned color variation to the pilot canopy batches; see docs/pilot-canopy-tone-2026-11-04.md for scope and limitations.

- 2026-11-04: Added subtle cloud underside shading without changing cloud geometry; see docs/cloud-shading-2026-11-04.md.

- 2026-11-04: Added source-pinned Knight Law Center western exterior study and wall recolor. See docs/knight-law-refinement.md for evidence and level-1 limits.

- 2026-11-04: Added source-pinned Clinical Services roof slope study with rebuild protection; see docs/clinical-roof-refinement.md.

- 2026-11-04: Added source-pinned Cascade Hall wall color study. See docs/cascade-wall-study.md for evidence and level-1 limits.

- 2026-11-04: Added source-pinned Miller Theatre Complex western study and wall recolor. See docs/miller-west-study.md for evidence and level-1 limits.

- 2026-11-04: Added source-pinned thin overlay collision for the Miller west facade, with footprint-adjacency and route safeguards. See docs/miller-west-study.md.

- 2026-11-04: Added editable Blender snapshot and verified single-mesh GLB for the nine pilot bench detail overlays; see docs/pilot-bench-editable-overlay.md for source and exclusions.

- 2026-11-04: Added an illustrative source-pinned Ford Alumni Center north/east exterior study and route-screened collision; see docs/ford-alumni-study.md. Local only.

### 2026-11-04 — Science complex footprint screen (local only)

Added a reproducible 2D manifest-footprint screen and source-based Huestis and Global Scholars notes. Huestis overlaps the existing Willamette candidate by 746.09 m²; 13 of 63 named candidates have at least one screened overlap. These are candidates, not confirmed mesh collisions. Global Scholars is a rectangular placeholder while UO describes two enclosed courtyards. No building, interior, collision, maturity grade or deployed version changed. Reproduced the screen against the SHA-256-pinned manifest; see `docs/science-and-global-footprint-audit-2026-11-04.md`.

### 2026-11-04 — Bounded low-frame navigation candidate (local only)

The published browser regression trace and local approximately 1 FPS reproduction identified movement time discarded by the per-frame clamp. A local candidate bounds visible horizontal movement time to 0.25 seconds per frame, retains collision substeps, and calculates walking/running state from the movement timestep. The original 6 m / 15 s test is unchanged. The navigation, simulated slow-frame and mobile browser batch passed 8/8 after correcting an initial mobile state regression; 117 unit tests, build, formatting and viewer hashes passed. The underlying low renderer throughput remains unresolved; GitHub has not run the candidate. Details and limitations: `docs/github-browser-regression-2026-11-04.md`. Not pushed or deployed.

### 2026-11-04 — Generic road vehicle profiles (local only)

Refined the shared car, SUV and pickup bodies with sloped hood and rear profiles while retaining their established bounding boxes, placements and collision shapes. Van, bicycle and scooter geometry is unchanged. Regenerated and hash-pinned the standalone GLB; its six position arrays match the procedural source. All 117 pre-existing unit tests and a new focused profile test passed, as did five browser tests including the original draw-call limit, production build, formatting and the 106-record open-asset check. The prior GLB is retained. Blender was unavailable, so the previous editable snapshot predates this change and a new one remains outstanding. See `docs/vehicle-profile-2026-11-04.md`. PROP-02 remains level 1; no deployment.

### 2026-11-04 — Jaqua exterior (local only)

Added a source-pinned, selectable four-face glass-and-metal schematic overlay to the approximate Jaqua envelope, using one merged mesh and eight perimeter collision strips. Existing terrain, building source and interiors are unchanged. Two context views and the architect reference were reviewed; 119 unit tests, 14 preservation tests, build, 107 open-asset records and viewer hashes passed. The browser batch covers selection, render modes, navigation and the existing draw-call budget. Geometry, roof, pool and actual boundary are unverified; level remains 1. Blender was not found, so no new editable Blender snapshot is claimed. See `docs/jaqua-exterior-2026-11-04.md`. Not published.

### 2026-11-04 — Knight Campus 2 east face (local only)

Added a source-pinned east-side glass and fin overlay on the existing approximate Knight Campus 2 envelope, with one merged mesh and four narrow collision strips; selection and terrain remain. The existing 85 m envelope is shorter than the approximately 107.6 m length published by UO, and actual offset mass, other facades, roof, bridge and surroundings remain unresolved. Level stays 1. Source pins, route screening, 120 unit tests, 14 preservation tests, build, 108 open-asset records, browser selection/navigation and existing draw-call budget passed. Editable runtime JSON is preserved; no new Blender snapshot was produced. See `docs/knight-campus2-east-2026-11-04.md`. No deployment.

### 2026-11-04 — Lillis south entrance (local only)

Added a source-pinned, selectable schematic glass and light portal overlay to a sampled south wall of the approximate-nearest-roof Lillis candidate, with illustrative photovoltaic panels and one perimeter collision strip. Source photo is reference-only; no logo or third-party geometry is embedded. The campus source, surroundings and interiors remain unchanged. Seven modeled wall ray samples and matched before/after views were checked; 121 unit tests, 14 preservation tests, build, formatting, 109 open-asset records, source hashes and five browser selection/navigation/budget checks passed. Level remains 1; real boundaries, geometry and other elevations remain unverified. The editable runtime JSON has no new Blender snapshot. See `docs/lillis-south-2026-11-04.md`. Not published.

### 2026-11-04 — Student Recreation Center east face (local only)

Added a source-pinned, selectable schematic east glass facade on a sampled sloped wall of the approximate recreation-center candidate. Original geometry, terrain, plantings and interiors remain. A separate-mesh candidate reached 180 draw calls and failed the unchanged <180 limit; the final layer uses the existing checked source-mesh merge. Six browser tests including original positions/colors/normals, selection, navigation and draw budget, 122 unit tests, 14 preservation tests, build, formatting, 110 open-asset records and viewer hashes passed; the current 40-layer preservation was additionally checked as a metadata simulation. Actual footprint, glazing, entry and other elevations remain unverified; level stays 1. The rotated runtime JSON has no independent Blender/GLB snapshot, and the existing unrotated exporter cannot faithfully generate one. See `docs/rec-east-2026-11-04.md`. No deployment.

### 2026-11-04 — Rotation-aware facade exports (local only)

Added a reusable, source-pinned runtime-box overlay GLB exporter with baked XYZ rotations, input stability checks and exclusive output creation. Exported recreation-center, Jaqua, Knight Campus 2 and Lillis overlays to new standalone GLBs, retaining prior assets. All four on-disk files match runtime positions, normals, colors and identity transforms; a synthetic three-axis rotation and a side-by-side recreation image comparison passed. The originals and collision data are separate, and no per-object Blender snapshot was created. Asset levels and runtime are unchanged. See `docs/rotated-exterior-export-2026-11-04.md`. Not published.

### 2026-11-04 — Knight Campus 1 partial south facade (local only)

Added a source-pinned schematic folded-glass pattern to 61 m of the existing south envelope, stopping at least 4 m in model coordinates from the unresolved unnamed neighbor. The source mesh is preserved through the existing verified merge; no building, terrain, tree or interior moved. A standalone rotated-overlay GLB was independently checked against all 2,808 runtime vertices, normals, colors and transform. Nine browser checks, 123 unit tests, 14 preservation tests, build, formatting, 116 open-asset records and viewer hashes passed; 41 layers passed a metadata-only preservation simulation. Two-volume massing, bridge, actual boundaries and the remaining facade are unresolved, level stays 1, and no per-object Blender snapshot was produced. See `docs/knight-campus1-south-2026-11-04.md`. Not deployed.

### 2026-11-04 - HEDCO exterior (local only)

Added a source-pinned schematic brick and vertical-window treatment to two sides of the approximate HEDCO envelope, with merged detail and six route-screened collision strips. The rectangle, flat roof and window layout are not a faithful reconstruction of the actual courtyard complex; level remains 1. An overlay-only GLB matches all 6,984 runtime vertices, normals and colors; no new Blender snapshot was made. Original building, layout and interiors are preserved. See `docs/hedco-exterior-2026-11-04.md`. No deployment.

### 2026-11-04 - Bounded fern variation (local only)

Introduced deterministic, bounded variations in the existing reusable fern fronds across three existing clusters; placements, topology, source GLB and batch remain. An independent normalized fern GLB matches all 2,040 runtime positions and normals and records the source hash. Level remains 1; actual species and locations are unverified, and no new Blender snapshot was produced. Computing Center was deferred because its approximate footprint overlaps the Chiles candidate. See `docs/fern-variation-2026-11-04.md`. Not deployed.

### 2026-11-04 - Shared estimated entrance portal (local only)

Added a center stile and paired handles to the existing shared two-mesh entrance marker, affecting 534 inferred entries without changing locations, inference, interaction, collision or interiors. The extra 60 triangles per instance preserve the prior bounds; a local first-person view measured 190 draw calls, while the existing defined-camera budget test remains the acceptance check. The new two-mesh standalone GLB is source-pinned and omits placement; no Blender snapshot was created. PROP-04 remains level 1 and entries are not surveyed. Pacific Hall facade work was deferred pending reliable candidate registration. See `docs/shared-entrance-portal-2026-11-04.md`. Not deployed.

### 2026-11-04 - Entrance performance and cloud export (local only)

Same-camera testing found 190 draw calls both before and after portal refinement; the initial added 32,040 triangles were reduced to 6,408 by planar trim while retaining visual detail and two instanced meshes. The fixed-camera budget test remains unchanged. The optimized portal GLB was re-exported and the earlier version retained. A separate reusable cloud-mesh GLB now matches the existing runtime cloud geometry and controlled render; it omits dome, drift and camera following, and its fog/tone mapping defaults require consumer setup. No new Blender snapshots or maturity promotions. See `docs/entrance-performance-2026-11-04.md` and `docs/cloud-standalone-2026-11-04.md`. Not deployed.

### 2026-11-04 - Reference footprint screening and lamp overlay export (local only)

Screened 63 named project candidates against 664 public Oregon reference polygons, retaining only overlap metrics and identifiers. Pacific Hall official plan and state geometry suggest a possible merged or misassigned Lawrence/Pacific mesh; state records have duplicate building IDs and unavailable source dates, and no identity or geometry was changed. Added a bounded reusable box/column environment exporter and an independently checked GLB for 40 existing details on eight inferred lamps; it omits original lamps and does not change scene visuals. No Blender snapshot or maturity promotion. See `docs/oregon-footprint-screen-2026-11-04.md` and `docs/pilot-lamp-overlay-export-2026-11-04.md`. Not deployed.

### 2026-11-04 - Pilot paving treatment (local only)

Added a source-pinned, subtle world-space joint material to the existing authored pilot paving in both toon and PBR, without changing its geometry, paths, terrain, buildings or interiors. NAIP establishes broad dated hardscape context only; the grid is illustrative and ENV-05 remains level 1. The standalone GLB and existing Blender files do not include the runtime shader. Matched toon views showed 71 draw calls before and after; shader fragment cost is not a device benchmark. 127 Node tests, 17 Python tests, five browser checks, build, formatting and hashes passed; a metadata-only simulation preserved 42 detail layers and this patch. See `docs/pilot-paving-joints-2026-11-04.md`. Not deployed.

### 2026-11-04 - Unplaced bike-rack candidate (local only)

Added an original parameterized low-poly hoop rack and source-pinned standalone three-hoop GLB using published UO dimensions as context. UO map A27 indicates a covered facility near the approximate Tykeson envelope, but a nearby trial falls on the modeled lawn with existing shrub and building alignment uncertainties; no site geometry or rack placement was added. Source, scope and coordinate checks are recorded in `docs/bike-rack-candidate-2026-11-04.md`. 128 Node tests, 17 Python tests, four browser checks, build, formatting and asset/viewer hashes passed. PROP-01 remains level 1; no new Blender snapshot or deployment.


## 2026-11-04 — pilot lawn and bike rack screening

Local: added source-pinned illustrative pilot lawn tone in toon and PBR, with no geometry or navigation changes; ENV-05 remains level 1. Screened UO F50, F20 and A12 bike-parking points against the scene and left the rack unplaced due to modeled lawn/building conflicts. See docs/pilot-lawn-tone-2026-11-04.md for evidence, limitations and standalone-export gap.


## 2026-11-04 — campus lawn extension

Local: extended the source-pinned lawn tone to the existing vertex-colored campus lawn extension, preserving geometry and vertex colors. ENV-04 and ENV-05 remain level 1. Matched screenshots show 39 draw calls before and after; see docs/campus-lawn-extension-2026-11-04.md for source, validation and runtime-only export limitations. Not published.


## 2026-11-04 — context tree trunks

Local: source-pinned octagonal trunk geometry replaces the 300 inferred context-tree square trunks, preserving their positions, canopy and navigation. ENV-02 remains level 1. Same-view draw calls remain 39 and triangles rise by 1,200. See docs/context-tree-trunks-2026-11-04.md for checks, sources and runtime-only export limitation. Esslinger and Chiles remain unmodified pending boundary evidence. Not published.


## 2026-11-04 — Unthank west facade

Local: added a source-pinned, schematic Unthank west facade and standalone overlay, preserving the existing building envelope and interiors; level remains 1. Three west-wall collision strips were checked against route edges. Approximate footprint, Bean overlap, other faces and export limitations remain unresolved. See docs/unthank-west-2026-11-04.md for sources and validation. Not published.


## 2026-11-04 — arena north facade

Local: added an illustrative source-pinned north curtain wall and standalone overlay for the Matthew Knight Arena placeholder. Existing estimated entrance and modeled navigation remain intact; level remains 1. Actual curved form and other elevations remain unverified. Yasui south facade deferred due to overlapping model geometry and collision. See docs/arena-north-2026-11-04.md for sources and export limits. Not published.

Verification: revised entrance comparison passed after correcting the initial 2 cm shift; 132 JavaScript and 19 Python tests, 13 browser tests, build, format and 136 asset hashes passed. Metadata-only preservation carried 44 detail layers; no full Blender rebuild. Local only.

Final v3: separated coincident entrance-facing surfaces after visual review; strict entrance comparison and 13 browser tests passed. Rechecked 132 JavaScript tests, build, formatting, viewer hashes and 137 assets; metadata-only preservation retained 44 layers. Local only.


## 2026-11-04 — context tree export and Hayward screening

Local: exported the existing 300 refined context trees to a single source-pinned standalone GLB and verified geometry plus an independent rendered view. ENV-02 remains level 1; per-tree Blender source remains unavailable. A Hayward roof candidate was isolated after the existing solid west-stand placeholder produced a misleading warehouse-like result; no Hayward scene change. See docs/context-trees-standalone-2026-11-04.md and docs/hayward-west-screen-2026-11-04.md. Not published.

Validation: 132 JavaScript tests, 19 Python tests, five browser checks, build, formatting, viewer hashes and 139 asset records passed. A metadata-only preservation simulation retained 44 layers and excluded the isolated Hayward study. No full Blender rebuild; local only.


## 2026-11-04 — shared planting material

Local: fixed 40 inferred pilot shrubs rendering black because canopy tone changed a material shared with a mesh lacking vertex colors. Canopy materials are cloned before enabling their vertex colors; shrub geometry and canopy values remain unchanged. ENV-03 remains level 1. See docs/planting-shared-material-fix-2026-11-04.md for evidence and export implications. Not published.

Verification: 133 JavaScript tests including shared-material isolation, 19 Python tests, six browser tests, build, formatting, viewer hashes and 139 archived assets passed. Metadata-only preservation carried 44 layers; no full Blender rebuild. Local only.


## 2026-11-04 — bounded pilot shrubs

Local: added source-pinned bounded variation to 40 existing inferred pilot shrubs across two groups, with no expanded bounds, relocated plants or canopy changes. Exported a verified one-mesh standalone PBR GLB; ENV-03 remains level 1. See docs/pilot-shrub-variation-2026-11-04.md for sources, two view comparisons and Blender/export limitations. Not published.

Validation: 133 JavaScript tests, 20 Python tests, seven browser tests, build, formatting, viewer hashes and 141 asset records passed. Metadata-only preservation carried the shrub layer and 44 exterior layers; no full Blender rebuild or hardware benchmark. Local only.

## 2026-11-04 - isolated understory candidate

Investigated 71 existing low shrub groups; an earlier fern-named patch suppresses three additional shrubs. A bounded 64-group variation was prototyped but its foreground silhouette exposed sharp underlying foliage, so it was isolated and not integrated. See local-only research notes and before/after screenshots. Inventory remains level 1; no standalone export. Local only.
Validation after isolation: build, two existing browser tests, 20 Python tests, viewer override hashes and 141 archived assets passed. The Vite build reports its existing large-chunk warning.

## 2026-11-04 - complete pilot bench export

Local: combined existing original supports and refined wooden details for nine inferred pilot benches in a standalone GLB; runtime and campus positions remain unchanged and PROP-01 stays level 1. The export is a two-mesh campus-coordinate collection, not nine separately editable benches. Cedar/Yasui overlap remains unresolved; no facade change. Sources, comparison, provenance and limitations: docs/pilot-benches-complete-2026-11-04.md. Not published.

Validation: 133 JavaScript and 20 Python tests, five targeted browser checks, build, formatting, viewer hashes, 142 asset records and 1,081-row inventory passed. No full rebuild, Blender snapshot or hardware benchmark; existing build chunk warning remains.

## 2026-11-04 - provisional Alder north facade

Local: added a source-pinned illustrative 42-box north facade and porch to the unnamed roof-ee63827c candidate near Alder Building; its identity remains provisional and level 1. An unmerged version exceeded the existing fixed-view draw budget; a validated static batch merge retains 179 calls and source/selection semantics at the tested points. No interior change or publication. Sources, visual comparisons, collision/entrance tests and standalone overlay limitations: docs/alder-north-provisional-2026-11-04.md.

Validation: 134 JavaScript tests, 20 Python tests, three browser tests, build and metadata-only preservation of 45 layers passed; no full Blender rebuild or hardware benchmark.
Additional checks: formatting, viewer hashes, 144 archived asset records and the 1,081-row inventory passed.

## 2026-11-04 - University–Villard shrub batching

Local: merged two compatible, source-pinned non-selectable shrub layers without changing building meshes, layout or materials. At 1440 × 1000 the same fixed initial overview fell from 179 to 178 draw calls, with identical triangles; seven comparison images matched pixel-for-pixel. At two closer views coarser culling drew 640/320 extra triangles, with unchanged pixels. All 534 entrance records and both building search selections were retained; levels unchanged. Evidence and limitations: docs/shrub-batching-performance-2026-11-04.md. Not published.

Validation: 135 JavaScript tests, 20 Python tests, three browser checks and build passed; no hardware frame-time test or full rebuild.

## 2026-11-04 - isolated Agate facade study

After shrub batching passed, screened a potential Agate Hall west facade against UO's survey, dated photograph and archived NAIP. The unnamed roof-b068940e identity remains provisional. A candidate retained numerical entrance state but concealed its green entrance marker in the matched campus view, so it remains isolated and is not loaded; no level, collision or campus geometry changed. The first version exceeded the existing batch-bound guard; that guard was not changed. Details and before/after evidence: docs/agate-west-candidate-2026-11-04.md. Local only.
Additional checks after the isolated Agate screen: format, viewer hashes, 145 archived asset records, 1,081 inventory rows and all seven comparison-image hashes passed.
Follow-up: a visible University PBR comparison also matched exactly (eight A/B pairs total), and actual pointer clicks selected University and Villard in both batched and unbatched scenes.

## 2026-11-04 - Agate west provisional refinement

Correction: the earlier claim that the Agate v1 candidate hid the entrance marker was a visual-review error; the original entrance crops match and rays found the marker in front. The v1 study remains isolated. Adopted a second source-pinned 77-box west overlay that fills its tan entry seam, preserving the original estimated marker and provisional unnamed identity; level remains 1. Integrated into the existing three-building static batch, with original geometry and export verified. Source, image/ray evidence, navigation and limitations: docs/agate-west-provisional-2026-11-04.md. Local only; no interiors changed or publication.

Validation: 136 JavaScript, 20 Python, four browser tests, build and metadata-only preservation of 46 layers passed; fixed overview remained 178 calls under the unchanged limit. No hardware benchmark or full Blender rebuild.
Additional verification: formatting, viewer hashes, 147 archived asset records, 1,081 inventory rows, six image hashes and five recorded entrance rays passed.

## 2026-11-04 — provisional Longhouse-area exterior

- Added a source-pinned 23-box south frontage and bounded palette to the unidentified `roof-f736712f` candidate near Many Nations Longhouse. The UO references, approximate location, visual before/after and unresolved identity/roof/entry limitations are documented in `docs/longhouse-south-provisional-2026-11-04.md`. The asset remains unidentified, level 1; interiors and placement are unchanged.
- Palette checks match 92 of 20,148 source vertices before modifying colors; source GLB remains untouched and 22 batch identities stay intact. The editable JSON and original-source pins are recorded; standalone 828-vertex overlay GLB round-trips positions, normals and colors with zero error and excludes the base and palette. No Blender snapshot was generated.
- Validated 138 JavaScript and 21 Python tests, production build, formatting, 150 archived asset hashes, viewer override hashes, 1,081 inventory rows, real-GLB geometry/merge check, entry picking/navigation, Agate and vegetation selection regressions. Matched three-view calls were 44/167/17 before and after; original overview budget test passed at 178 (<180). 534 entrance records were unchanged. An earlier temporary test failed to initialize after injecting the already-integrated overlay twice; it was corrected to test the actual scene without changing the limit. No device benchmark or full Blender rebuild was run. Local only; not published.

## 2026-11-04 — Lokey Education candidate wall color

- Applied an illustrative source-pinned brick tone to 120 vertical wall vertices of approximate `roof-74ecc113` only, using the existing wall-patch pipeline. UO education-complex material context, a 2013 reference photograph, matched views, approximate identity and incomplete roof/entrance/source-export limitations are recorded in `docs/lokey-wall-color-2026-11-04.md`. The candidate remains level 1. Original GLB, campus layout and interiors remain unchanged; no Blender snapshot or baked standalone export was created.
- Real-GLB browser validation confirmed all other positions, normals, indices, material and object identity unchanged; a wrong expected count was rejected. Building selection, estimated entry and all 534 entrance records matched before/after. Four matched views remained 28/89/23/67 draw calls; the existing overview test passed at 178 (<180). 138 JS and 21 Python tests, three browser tests, production build, formatting, viewer hashes and 151 source/model hashes passed. No hardware benchmark or full Blender rebuild. Local only, not published.

## 2026-11-04 — van profile and Onyx Bridge candidate screen

- Added a generic sloped hood to the existing procedural van; placement, collision, routing and visible envelope are unchanged. Regenerated the six-kind prop GLB and retained the preceding version; `docs/van-profile-2026-11-04.md` records the neutral comparison, UO context and the missing current Blender snapshot. PROP-02 remains level 1.
- The UO historic survey describes Onyx Bridge as four stories with exterior trusses, while its approximate nearest-roof candidate is 166 m² and 4.14 m high. Recorded the identity/scale uncertainty and nearby candidate distances in `docs/onyx-candidate-screen-2026-11-04.md`; no truss, geometry, identity or collision was changed.
- 139 JS tests, 21 Python tests, seven targeted browser tests, production build, formatting, viewer override hashes and 152 archived asset hashes passed. All six exported prop positions match the procedural generator; five unchanged prop types retain their former positions, normals, colors and transforms. The van has 2,196 vertices versus 2,184 before. The fixed overview stayed 178 draw calls (<180); no hardware frame-time or campus-context van visual assessment was performed. No new Blender snapshot or deployment; all work remains local.

## 2026-11-04 — context tree trunk variation

- Added a source-pinned second pass for 300 existing inferred context-tree trunks: upper radius 78% of the existing base and stable bark-color factors within ±6%. It leaves canopy attributes and indices, tree centers/heights, terrain, layout and interiors unchanged. Reference context, limitations and before/after/PBR views are in `docs/context-trunk-variation-2026-11-04.md`; ENV-02 remains level 1.
- Added a non-overwriting standalone 300-tree GLB with position/normal/color round-trip error zero and exact indices. The previous standalone GLB remains unchanged and its original browser test still passes. Neither export is a per-tree Blender scene; no new Blender snapshot was created. Metadata-only preservation verifies the new layer and its dependency on the original trunks.
- 139 JS, 22 Python and six targeted browser tests passed, including unchanged canopy preservation, both old and new exports, selection and the original <180 fixed overview (178). Matched close views stayed 39 draws and 749,989 triangles; PBR was reviewed. Build, formatting, 154 asset hashes, viewer hashes and 1,081 inventory rows passed. No full rebuild or hardware performance/peak-memory benchmark. Changes remain local and unpublished.

## 2026-11-04 — EMU circular paving

- Added an optional, bounded circular staggered-joint treatment to the existing pilot paving shader at the EMU forecourt. The archived 2017 CC0 photo and 2024 public-domain NAIP cue inform its broad character and approximate location; individual stone layout, dimensions, stairs and current conditions remain unverified. `docs/emu-radial-paving-2026-11-04.md` records the evidence and matched toon/PBR views. ENV-05 remains level 1; no geometry, campus layout or interior was changed.
- 141 JS, 22 Python and six browser tests passed, including all 534 entrance records, modeled collision, unrelated-pixel and navigation checks. The matched close view stayed 71 draws / 819,257 triangles; the fixed overview stayed 178 (<180). Build, formatting, 155 archived asset hashes, viewer hashes, 1,081 inventory rows and metadata-only preservation passed. The runtime shader is absent from standalone GLB and Blender files; no new baked export, Blender snapshot, full rebuild or device benchmark. Local only, not published.
- Screened a separate far-north landcover correction against the archived aerial; the isolated 792-vertex candidate had minimal in-scene visibility under existing spatial haze, so it was not integrated or exported.

## 2026-11-04 — rounded cloud volumes

- Replaced 90 existing cloud lobes in the runtime with low-poly rounded volumes while preserving each lobe's horizontal center/base and existing 18-cluster motion, palette and material. The NWS context, matched campus and PBR views, limitations and reproducible export are documented in `docs/rounded-cloud-volumes-2026-11-04.md`; ENV-07 remains level 1. The original sky generator and old standalone cloud export remain unchanged.
- Added a separate 27,000-vertex cloud GLB; reimported positions, normals and colors have zero error. It excludes the sky dome and animation, and no new Blender snapshot was made. Two matched campus views held draws at 71 and 70 and each reduced triangles by 18,000. The fixed overview remained 178 draws (<180); no device frame-time or peak-memory benchmark was run.
- 143 JS, 22 Python and seven browser tests passed, including old/new export, reduced motion, navigation and existing budget; build, formatting, viewer hashes, 156 archived asset checks and 1,081 inventory rows passed. Existing build chunk warning remains. Local only; not published.
- Screened Frohnmayer against the UO guide and 2024 aerial: the named 505 m² roof candidate appears to cover only part of a multi-wing complex. `docs/frohnmayer-candidate-screen-2026-11-04.md` records the limitation; no building geometry, identity, collision or interior was changed.

## 2026-11-04 - individual pilot bench export

- Added `assets/exterior-refinement/pilot-benches-individual-2026-11-04.glb`: nine separately pivoted groups with original metal supports and wood. Source-pinned export and 18-mesh world-space roundtrip checks preserve the prior combined export, which remains available. `docs/pilot-benches-individual-2026-11-04.md` records the source, matched comparison, limits and reproduction. PROP-01 stays level 1; no runtime visual or campus layout change. No new Blender snapshot; individual wood components remain merged.
- Screened UO map bike-parking area A20: 25 sample points on the approximate scene area hit modeled lawn, so the generic rack was not placed; map coordinates, uncertainty and remaining evidence needs are documented. No field inventory claimed.
- 143 JavaScript tests, production build and two focused browser tests passed; geometry comparison was exact, while the screenshot comparison permits small raster differences (max channel 44). Existing build chunk warning remains. Local only, not published.

## 2026-11-04 - landscape reference screen

- Recorded primary UO references for Gerlinger Field Green and Science Walk in `docs/landscape-reference-screen-2026-11-04.md`. Their broad historic descriptions support future investigation, but do not establish individual modeled tree positions or a registered, licensed artwork layout. Existing science-building overlap issues remain open. No asset, runtime, inventory level or publication changed, and no new runtime test was required for this documentation-only screen.

## 2026-11-04 - grass-detail candidate screen and inventory reconciliation

- Tested a world-space near-camera grass-fleck shader on the two existing lawn meshes. Two targeted browser checks passed, including the unchanged fixed-view draw budget and toon/PBR shader load, but the visual result resembled repetitive ground marks rather than convincing grass. The candidate was rejected, the previous `src/lawn-tone.js` restored, and the temporary candidate code and screenshot retained in the task workspace outside the project. No runtime appearance, geometry or performance threshold was changed by this screen.
- Reconciled PROP-01 in `docs/asset-refinement-inventory.csv` with the previously completed nine individual bench groups and remaining component/Blender limitations; it remains level 1. CSV parsed as 1,081 rows and 143 JavaScript tests passed after restoring the runtime. Local only, not published.

## 2026-11-04 - squirrel eye details

- Added two small eye accents to the existing generic squirrel, merged into its shared mesh without changing the source body, actor counts, paths, collision, buildings or interiors. No species claim; LIFE-01 remains level 1. OSU regional context, CC0 source and licensing, three-angle views, guarded generator and limitations are in `docs/squirrel-eyes-2026-11-04.md`.
- Exported a separate source-pinned GLB with exact position/normal/color reimport checks; original source GLB and Blender snapshot are retained, and no new Blender snapshot was made. Adds 160 triangles per visible squirrel; one mesh per actor remains. No hardware frame-time benchmark was run.
- 143 JS tests, build, formatter and two targeted browser checks passed, including unchanged fixed-view draw budget and eight default squirrels; the squirrel test and build were repeated after the final source guard. Inventory parsed at 1,081 rows. Existing chunk warning remains. Local only, not published.

## 2026-11-04 - University Hall dormers and eaves

- Refined University Hall's existing full exterior with linked-photo-informed dormer pediments and side frames, continuous main and tower eaves and stylized brackets on all four sides. Preserved the prior source specification, layout, original 210 objects, interior and existing vegetation. Source, four campus views, isolated before/after and unverified details are in `docs/university-hall-refinement.md`. University Hall remains level 1 pending stronger whole-building evidence and review against Knight; no invented level standard.
- Added an independent full replacement GLB with four prior illustrative shrubs; exact exported position/normal/color checks passed. Original campus GLB and Blender snapshots are unchanged; no new Blender snapshot or editable individual component hierarchy. At isolated view two draw calls stayed unchanged and triangles rose 10,004 to 12,420. Two campus before/after draw counts matched; no hardware frame-time measurement.
- 143 JS, 22 Python and three affected browser tests passed; the campus comparison was repeated after adjusting cameras. Original fixed-view <180 budget, selection, render modes, 534 entrance records and two sampled collision checks passed; production build and formatter passed. Initial test discovery path and initial formatting check failed, then corrected and passed. Existing chunk warning remains. Inventory remains 1,081 rows. Local only, not published.

## 2026-11-04 - Villard exterior eaves and tower crest

- Refined Villard's existing east oculus surrounds, east/north/south cornice brackets, entry balcony side returns and four tower-cap crests, using the archived CC0 photograph and UO survey as references. The original 206 specification objects, campus layout, shrubs, collision and interior are unchanged. The central-roof railing candidate was rejected as visually misaligned; the west/theater junction and other historic details remain uncertain. See `docs/villard-east-refinement.md` for source, matching views and limits. Villard remains level 1.
- Added a source-pinned standalone full-exterior GLB with the eight prior illustrative shrubs; position, normal and color reimport errors were zero. Original campus GLB and Blender sources are unchanged; no new Blender snapshot, collision or individually editable component hierarchy. Isolated draw calls stayed 2 and triangles rose from 6,948 to 9,780; two campus comparisons held draw counts. No hardware frame-time benchmark.
- 143 JS, 22 Python and three browser tests passed, including selection, both render modes, existing fixed-view <180 budget, 534 entrance records and two sampled collision checks. Build and formatter passed; existing large-chunk warning remains. Inventory remains 1,081 rows. Local only, unpublished.

## 2026-11-04 - Johnson Hall shallow roof and cornices

- Added a source-informed shallow light hipped roof above Johnson's existing flat roof and continuous rear/side cornice brackets. Three original roof markers are covered and represented by simplified copies at the same horizontal coordinates on the new roof; their identities are unverified. Prior rear layer, front portico/frieze, building ID, vegetation, interior and layout are retained. UO survey, 2024 public-domain aerial, 2012 CC BY 4.0 photograph, matched views and outstanding gable-on-hip accuracy are documented in `docs/johnson-rear-refinement.md`. Johnson remains level 1.
- Exported a source-pinned roof/rear overlay GLB including prior illustrative shrubs, but not the source building, front lettering, navigation or collision; position/normal/color reimport errors zero. No new Blender snapshot. Isolated combined source and overlay kept 13 draws while triangles rose from 8,480 to 9,660; two campus views had matching before/after draw counts. No hardware benchmark.
- 143 JS, 22 Python and two browser tests passed; the original fixed-view <180 budget, selection, 534 entrance records and two sampled collision checks passed. Build and format passed; existing chunk warning remains. Inventory remains 1,081 rows. A Friendly gable candidate was retained outside the project because it visibly conflicted with existing dormers; Friendly runtime unchanged. Local only, not published.

## 2026-11-04 - Johnson Hall gable-on-hip correction

- Replaced the prior truncated hipped roof with a shallow central-ridge roof and hipped ends, following the UO historic survey's gable-on-hip description and 2024 aerial context. The outer two illustrative existing roof markers were tilted and lowered to contact the new roof; horizontal centers, the rest of the prior exterior, vegetation, collision and interior remain. `docs/johnson-rear-refinement.md` records reference, matched views and unverified details. Johnson remains level 1.
- Added reusable `gable-hip` construction with dimensional guard and a surface-ray test of the ridge, slopes and marker contact. The former specification and generator are preserved; a new source-pinned overlay GLB passed exact position/normal/color roundtrip. Original base GLB, prior overlay and Blender snapshots remain; no new Blender snapshot or full building/collision in the overlay. Isolated draws stayed 13, triangles 9,660 to 9,652; two campus views retained draw counts. No hardware frame-time benchmark.
- 144 JS, 22 Python and two browser tests passed; selection, entrance records, sampled collision and existing <180 fixed-view budget passed, as did build and format. The initial marker test expected a 0.10 m gap instead of the existing 0.12 m support thickness; corrected and passed. Existing chunk warning remains, inventory 1,081 rows. Local only, unpublished.

### 2026-11-04 — Collier north upper bay study (local)

Used a linked UO photograph to add paired tapered upper bays and a schematic balcony railing to Collier House; preserved its anchor, collision specification and interiors. The prior spec and generator are retained, the standalone GLB round-trips positions/normals/colors, and the building remains level 1 because the lower bays, porch roof relationship and current dimensions require verification. Matched campus north/east views retained 60/93 draw calls; selection, entrance, collision probes and existing toon/PBR budget browser tests passed, as did 145 JS tests and the production build. See `docs/collier-house-refinement.md` for sources, images and limitations. Friendly roof/dormer candidate remains isolated after visual review. Local only; not published.

### 2026-11-04 — Collier lower bays and central porch (local)

Added the photographed lower bay forms aligned with the existing upper bays, narrowed the illustrative porch to the central span and removed conflicting outer porch pieces; original anchor, interiors and conservative collision rectangles remain. Level 1 remains because proportions, porch structure and current conditions are unverified. Three matched views retained 60/60/93 draw calls; selection, entrance, collision probes, existing toon/PBR budget, 146 JS tests and production build passed. The standalone GLB round-trip retained positions, normals and colors; no new Blender snapshot. See `docs/collier-house-refinement.md` for references, comparison and limitations. Local only; not published.

### 2026-11-04 — University Hall tower study (local)

Used cited UO records and a licensed historical photo to replace each end tower's single schematic arch with three narrower arches and add simplified roof cresting. Existing building anchor, entrances, surroundings, collision and interiors remain; the prior specification is retained. The building remains level 1: mansard form, chimneys, proportions, access and present condition require further evidence. Three campus views retained 80/36/26 draw calls; selection, entrance records, collision probes, existing toon/PBR budget, 147 JS tests and production build passed. The generated GLB reimport matched positions, normals and colors, but is not an updated Blender snapshot. See `docs/university-hall-refinement.md`. Local only; not published.

### 2026-11-04 — University Hall mansard study (local)

Replaced three constant-slope roof approximations with reusable two-slope mansard forms and adjusted the four tower dormer pairs to remain attached and visible. An early candidate accidentally touched entrance objects; these were restored and a per-object regression verifies the final scope. Building anchor, entry, surrounding scene, interiors and collision are preserved. The unmeasured slopes, dormers, chimneys and current conditions remain uncertain; the building remains level 1. Four matched views retained 80/36/26/121 draws; roof/dormer geometric tests, selection, entrance records, collision probes, existing toon/PBR budget, 149 JS tests and production build passed. GLB positions/normals/colors round-tripped; no updated Blender snapshot. See `docs/university-hall-refinement.md`. Local only, unpublished.

### 2026-11-04 — Friendly flared-roof study deferred (local)

Compared a flared-gable and 17 extended dormer caps with the current Friendly replacement. The UO 2025 survey and preliminary assessment describe the roof using different terminology, and the extended candidate presents chunky far-side silhouettes in elevated views. Preserved the candidate, generator and images for review; restored the original runtime generator and left the pinned Friendly layer and level 1 unchanged. West/south screening views matched 77/34 draws, while the east view was obstructed and the north camera fell back, so those are not a complete campus verification. See `docs/friendly-west-refinement.md` for sources and exact limitations. No export or publication.

### 2026-11-04 — Villard roof profile study (local)

Used the cited UO survey and elevation context to replace five constant-slope roof profiles with the existing reusable two-slope approximation. Their bounds, all other components, collision, entrance, vegetation and interiors remain unchanged; the prior specification is retained. The west/theater junction, roof curvature, exact dimensions and current condition are unverified, so the building remains level 1. Matched east/north/south views retained 27/133/21 draws; the attempted west camera fell back and is not a valid visual check. Five-roof geometry, selection, entrances, collision probes, existing toon/PBR budget, 150 JS tests and production build passed. The generated GLB reimport matched positions/normals/colors, but is not an updated Blender snapshot. See `docs/villard-east-refinement.md`; local only, unpublished.

### 2026-11-04 — Villard west camera and junction screen (local)

Identified the old west camera coordinate as blocked by the theater collision, causing the existing return fallback. Established four reproducible first-person views from collision-free positions and added a browser regression for blocked/valid coordinates. The model shows a gap where UO's 2025 survey identifies an attachment; the 2017 proposed connection is not sufficient as-built evidence after renovation. Preserved geometry, collision and level 1 pending current imagery or measured plans. See `docs/villard-east-refinement.md`; local only, unpublished.

Chapman north entry was also screened using the 2016 assessment and a collision-free local view; foreground geometry obstructs that view and a measured entry-to-model mapping remains unresolved. No Chapman geometry changed. See `docs/chapman-west-refinement.md`.

### 2026-11-04 — Susan Campbell brick parapet study (local)

Used UO's survey and a licensed 2011 photograph to add two illustrative brick parapet volumes to the long roof elevation and reposition the associated existing window frames. Roof intersection and glass visibility are tested; unrelated objects, anchor, collision and interiors remain unchanged. The prior specification is retained. Position, proportions, orientation, courtyard entry and current conditions remain unverified, so level stays 1. Three software-rendered views retained 87/58/45 draws with partial occlusion; selection, entrances, collision probes, existing toon/PBR budget, 151 JS tests and production build passed. The building-only standalone GLB reimport matched positions/normals/colors, not a Blender snapshot. See `docs/susan-campbell-refinement.md`; local only, unpublished.

### 2026-11-04 — Exterior provenance pin reconciliation (local)

Reconciled stale downstream hashes for five locally refined building specifications and the exterior generator after matching each old building hash to its preserved prior snapshot and checking the current presentation/base pins. Retained prior source records and registered the checked snapshots and latest GLBs; no scene geometry changed. All 101 tracked viewer outputs and 169 archived asset files now match their recorded hashes; 22 Python tests passed, and the preservation function validated 47 current exterior layers with source tree count 600. The first direct probe omitted rebuilt statistics and correctly failed input validation; the corrected probe passed. See `docs/exterior-source-pin-reconciliation-2026-11-04.md`. Local only, unpublished.

### 2026-11-04 — Susan courtyard entry study (local)

Using the UO survey's courtyard photograph and an approximate scene mapping, added a stylized door/porch at the inner elevation and two small conservative post collision boxes; removed the conflicting schematic window. The exact position, orientation and accessibility are not verified. The existing separately estimated south-side interaction marker remains unchanged and the new door is not an interactive entrance; level remains 1. No existing navigation edges intersect the two new boxes at 0.5 m margin. Three software-rendered views retained 47/47/88 draws; geometry, post collision, selection, entrance records, existing toon/PBR budget, 152 JS tests and build passed. The building-only GLB reimport matched positions/normals/colors; no new Blender snapshot. See `docs/susan-campbell-refinement.md`. Local only, unpublished.

### 2026-11-04 — Fenton entrance and balustrade connection (local)

Used the UO survey and state masonry assessment to distinguish the decorative arch from Fenton's rectangular east door and connect the previously floating balustrade to the entry cornice. Existing footprint, vegetation, collision and interiors are unchanged. The source's steps were not modeled because the current terrain/threshold relationship requires verification; massing, exact dimensions, access and current condition remain uncertain, so level stays 1. Matched east/oblique/south software-rendered views retained 54/77/36 draws; geometry, selection, entrance records, collision samples, original toon/PBR budget, 153 JS tests and production build passed. The overlay-only GLB reimport matched positions/normals/colors and is not a new Blender snapshot. Source/output pins and prior records were updated; see `docs/fenton-south-refinement.md`. Local only, unpublished.

## 2026-11-04 — Straub west roof and attic study

Added an estimated west-wing gable and light attic band to the existing source-pinned Straub overlay based on the linked UO survey, preserving the original building, existing overlay geometry and collision data. Three ground views and an aerial view were inspected; west/northwest browser comparisons retained selection, entrance data, sampled collision and draw counts. The existing lawn performance-budget test passed. A standalone additive GLB was exported and its position, normal and color attributes matched on reimport. Source and export are registered with hashes and the earlier specification is retained. Exact roof geometry and rear junctions remain unverified; level stays 1. See `docs/straub-west-refinement.md`. No publication.

## 2026-11-04 — Fenton east elevation candidate deferred

Compared the two-storey east elevation described by the linked UO survey with the current three-row estimated massing. A source-isolated two-storey facade candidate leaves original windows and eave discontinuities exposed, so it was not integrated. Two browser views retained 54 and 77 draw calls; this is a visual screen rather than a full navigation or performance validation. See `docs/fenton-south-refinement.md`; runtime assets and level remain unchanged. Local only, unpublished.

## 2026-11-04 — Fenton source filter and Anstett orientation review

Screened an isolated Fenton mesh filter: 144 indexed triangles were removed in memory and two campus views retained 54/77 draws; the candidate still has incomplete end faces and lacks the guards and interaction checks needed for integration, so the runtime is unchanged. Also recorded a discrepancy between the UO survey's west-facing Anstett entry description and the current south-plane overlay; neither placement was changed. See the respective refinement records. No new GLB or Blender snapshot; local only, unpublished.

## 2026-11-04 — Guarded Fenton east-window correction

Integrated the source-pinned Fenton east-window correction after validating all 144 removed window triangles and their 288 source vertex signatures. A cloned runtime mesh preserves all remaining indices, original GLB and identity; mismatched source hash, geometry or target rejects without mutation. The original eave, entrance and collision remain; angled corner windows and actual proportions still need verification, so Fenton remains level 1. Before/after browser checks preserved selection, entrance data, sampled collision and draw counts; the existing draw budget and walking navigation regression passed. Build, 156 JS tests, 23 Python tests and formatting checks passed. The additive overlay export roundtripped attributes but does not include the base mesh or source filter; no new Blender snapshot. See `docs/fenton-south-refinement.md`. Local only, unpublished.

## 2026-11-04 — Fenton corner lower windows and load check

Replaced the oversized lowest generic windows on two existing angled corner faces with smaller, source-informed windows, extending the source-verified filter from 144 to 168 triangles. Prior source specification, upper windows, roof, building identity, original GLB and collision remain. Three camera-verified before/after views, source tamper, draw budget and walking-navigation regressions passed, along with 157 JS tests, 23 Python tests, build and formatting. The current roof boundary remains too uncertain to alter safely. Six in-browser SHA-256 samples for the 34.8 MB GLB were 22.0–23.4 ms; limited scene-ready comparisons do not isolate total load overhead. The roundtripped additive GLB excludes the base and triangle filter, and no Blender snapshot was created. Fenton remains level 1; see `docs/fenton-south-refinement.md`. Local only, unpublished.

## 2026-11-04 — University Hall entry stairs

Using the linked UO historic assessment, connected the existing east and west entry steps to stylized solid concrete wing walls and central handrails. A first floating-wall candidate was corrected after oblique visual review; a reusable wedge primitive produces the adopted walls. Earlier model components, roof, building anchor, collision, navigation and interior remain. Three camera-verified before/after views retained selection, entrances, sampled collision and draw calls; the existing performance budget and walking navigation regression passed. 158 JS tests, 23 Python tests, build and formatter passed. The roundtripped standalone replacement excludes terrain, navigation and collision, and no new Blender snapshot was made. Dimensions and access remain unverified, so level remains 1. See `docs/university-hall-refinement.md`. Local only, unpublished.

## 2026-11-04 — University Hall stair collision

Added six restricted full-height 2D collision boxes for the two modeled stair wings and center rails, with the previous specification retained. Both side lanes remained traversable in 0.42 m-radius simulation; no existing navigation edge intersects the boxes with a 0.5 m margin. Before/after browser checks preserved all entrance records and the 38-point Johnson-to-University route; the existing walking regression passed. Actual stair access, vertical movement and accessibility remain unverified. The standalone GLB does not include collision. Level remains 1. See `docs/university-hall-refinement.md`. Local only, unpublished.

## 2026-11-04 — Tykeson upper frontage

Reworked the existing source-pinned Tykeson front overlay to a two-row upper cladding and adjusted glazing, referencing the attributed historical image and design architect project. The existing entrance canopy, planting, base blockout, roof, collision, campus placement and interior remain. Three camera-verified views retained 68/69/98 draws and an aerial candidate retained 82; selection, entrance, sampled collision, toon/PBR and original performance-budget checks passed. The roundtripped additive overlay excludes base, terrain, navigation and collision; no new Blender snapshot. The three actual building volumes and other elevations are still absent or unverified; level remains 1. 160 JS tests, 23 Python tests and build passed. See `docs/tykeson-north-refinement.md`. Local only, unpublished.

## 2026-11-04 — Gerlinger east portico

Added a stylized columned entry surround to Gerlinger Hall's previously mapped east facade, informed by the linked UO assessment and attributed historical photo. The original layer, door, upper windows, planting, roof, base GLB and interiors remain; the curved entry arch and actual grade require more work. Three verified camera views retained selection, entrance data, sampled collision and 62/43/101 draws; the south view is obstructed. Geometry tests keep the door visible and the lintel below the upper window. The existing toon/PBR draw budget passed. The additive GLB roundtripped attributes but excludes the source building, terrain and collision; no Blender snapshot. Entry columns are visual only, with no access guarantee. Level remains 1; see `docs/gerlinger-east-refinement.md`. Local pending publication review.

## 2026-11-04 - Lamp overlay generator pin refresh

Re-exported the existing additive lamp overlay after the shared generator changed, retained the old file, and verified 3,840 positions, normals and colors plus scene merge and material consistency. No runtime geometry changed; PROP-01 remains level 1. See `docs/pilot-lamp-overlay-export-2026-11-04.md`.

## 2026-11-04 - Johnson rear upper window and band

Added a source-informed approximate upper window, awning and horizontal band to the existing rear layer. Two views retained 56/71 draws, selection, entrances and sampled collision; the new additive GLB roundtripped positions, normals and colors. Prior source is retained; no interior or collision changed. Dimensions and present condition remain unverified, so level remains 1. See `docs/johnson-rear-refinement.md`. Local only; publication paused.

## 2026-11-04 - Fixed person prototype (local)

Added a source-attributed, stylized named-person prototype near Deschutes with a bounded, collision-screened walk, endpoint pauses, minimap marker, lightweight interactive label, proximity text and linked accessible profile card. Reuses the rigged base with procedural plaid and accessories; the user-provided line is fictional game text and appearance dimensions are not verified. See `docs/fixed-person-dan-carrere.md` and review image. Local only; publication paused pending user review.

## 2026-11-04 - Fixed person building occlusion (local)

Added throttled two-point building occlusion for person labels and bubbles without changing the reviewed character. Real-scene desktop/touch blocked and clear views, card interaction, path, 178-draw budget and low-frame-rate regression passed; partial occlusion is approximated and trees are not checked. See `docs/fixed-person-dan-carrere.md`. Local only; bubble reference and publication remain pending.

## 2026-11-04 - Fixed person speech bubble reference

Adjusted the dialogue bubble to the user-provided rounded white reference, with an inset shadow and a lower-left tail pointing toward the character; positioned it above-right without overlapping the name. The reference was visually checked in the parent thread and is not redistributed. The reviewed person appearance is unchanged. See `docs/fixed-person-dan-carrere.md`; publication validation pending.

## 2026-11-04 - Six-view test fixture efficiency

CI-mode full browser regression produced 168 passes and three 90-second timeouts in Gerlinger, Tykeson and University Hall six-view comparisons; the original isolated retest reproduced two timeouts. Reused one browser context per comparison with a new page per version and explicit local storage and cookie cleanup, retaining every original camera, screenshot, assertion and 90-second limit. All three passed in an isolated CI-mode retest. Failure artifacts remain in the local task workspace; full regression is being rerun before publication.

## 2026-11-05 - Fixed person floating card (local)

Changed the named-person profile to a non-modal card projected beside the person, with left/right or below-person placement and viewport bounds. The path remains paused while its card is open; moving the camera or player updates the anchor and the card closes when the person leaves view or is occluded. Escape, close, focus restoration, model/label activation and touch remain supported. Preserved the speech and profile data. Local validation: 164 unit tests, production build, formatting, four fixed-person desktop/touch and occlusion browser tests, and five existing building-card browser tests passed. The full browser suite was not rerun; the previously reported Linux CI timeouts remain unresolved. Prepared for user-authorized publication.

## 2026-11-05 - Overview zoom and character speeds (local)

Forwarded Overview wheel events from building and fixed-person labels to the existing orbit controls so a label moving beneath the pointer during a pan does not swallow zoom. Keyboard walking now uses the former run speed (4.6 m/s), Shift uses 9.2 m/s; touch remains analog up to 9.2 m/s and walk/run feedback follows the new threshold. The shared movement function applies indoors as well. Validation: 165 unit tests, production build, formatting, desktop wheel bounds before and after pan (including over a building label), touch pinch after pan, four mobile movement tests, five building-card tests and a one-render-per-second sprint test passed. Two fixed-person card tests failed twice; the same tests failed at the same assertions against the HEAD versions of the changed runtime modules. The underlying person-card failures remain unresolved. Full browser suite and Linux CI were not rerun. The pre-existing wildlife.js template-lock mismatch was present at HEAD and is unchanged. Local isolated branch only; not published.


## 2026-11-05 - Touch zoom bounds and person-card investigation (local)

Extended the browser regression to exercise real two-finger gestures to the existing 12 and 6000 orbit-distance limits, both before and after a two-finger pan; both desktop and touch tests passed. The two existing fixed-person failures reproduce with the HEAD versions of the changed runtime modules: the moving label keeps Playwright waiting for a stable target before hover can pause the person, and the mobile dialog is initially at (0, 0) before its next render update positions it beside the person (observed at 50 ms). These failures remain unresolved; no person behavior or test assertions were changed. Of 43 locked viewer files, the three modified files match their override hashes and upstream pins; wildlife.js is the sole mismatch and its actual hash equals HEAD, with no registered override. No push or deployment.

## 2026-11-10 - Squirrel close-up accents and immediate person-card anchoring (local)

Refined the existing generic CC0-derived squirrel with an original charcoal nose and restrained chest/fur vertex colors. Source geometry, silhouette, placement, routes and original GLB remain unchanged; the refined animal retains one draw object and 1,060 triangles. Temporary merge geometries are now released. A new independently reimported standalone GLB preserves all 3,180 position, normal and color values exactly; previous exports remain. See `docs/squirrel-eyes-2026-11-04.md` for limitations and review images. LIFE-01 stays level 1.

Fixed the named-person card's initial top-left flash by computing its anchor synchronously after opening, reusing that calculation during subsequent updates. New same-task desktop/mobile assertions fail 0/2 against the original implementation and pass 2/2 against the fix; all six related person-card/occlusion browser regressions pass. The existing moving-target test focuses the label before a real click rather than waiting indefinitely for animation stability; no interaction assertion was removed.

Validation so far: 169 JS unit tests, 23 Python unit tests, production build, semantic activity, campus expansion and landcover checks pass; the squirrel campus/batching browser regression passes. All 189 archived model/source files verify after restoring the existing sky archive's LF checkout bytes (no Git content change). The downstream override now explicitly records the previously unregistered wildlife customization; the upstream template pin is unchanged. Entire-tree formatting passes with line endings set to auto; the ordinary check reports pre-existing Windows CRLF checkout differences, and no unrelated reformat was applied. Existing sound-bundle size warning remains. No full browser suite/Linux CI rerun and no push/deployment; remaining usage is not visible.

## 2026-11-10 - Knight Library solid balcony silhouettes (local)

Added three source-informed solid stone balcony parapets, side returns, coping and tapered undersides on the north elevation using the archived CC-BY-4.0 photograph. The source-pinned layer has 21 pieces merged into one mesh. Original building GLB, footprint, windows, entrances and collision remain. Dedicated before/after browser test passes: 42 to 43 draw calls, unchanged sampled collision/entrances and no page errors. See `docs/knight-refinement.md` for images and limitations: dimensions, carvings and current conditions are not verified; single-view acceptance only. Knight remains level 2. No push/deployment.

## 2026-11-10 - Integration follow-up and archive byte protection (local)

Completed all 14 selected browser integration tests: five building-card cases, two overview pan/zoom cases, one low-render-rate sprint case and six fixed-person opening/interaction/occlusion cases. A direct-node Vite server on a unique strict port prevented accidentally testing another checkout; no browser/runtime tests were weakened. The missing-information warning is deliberately induced by its passing fault-tolerance test. These results supersede the earlier interrupted partial navigation run, not the unrun full browser/Linux CI suites. Protected the already-checksummed historical sky JS archive with a precise `-text` Git attribute so future Windows checkouts preserve its expected bytes; the archive content and digest did not change. No push/deployment.

## 2026-11-10 - Knight tall-window depth and reusable layer exports (local)

Added seven photo-informed masonry window reveals as a separate source-pinned, one-mesh layer (42 components), preserving the pane apertures, blank plaques and completed balconies. This is interpreted outward wall thickness around the existing glazing, not surveyed recess geometry; Knight stays level 2. Front and oblique before/after browser checks now assert actual player coordinates and viewing direction, preventing a rejected viewpoint's default-spawn fallback from passing as visual evidence. Both corrected views passed with unchanged sampled collision/entrances and no page errors; draw calls changed 44 to 45 and 41 to 42. Existing tree occlusion remains. See `docs/knight-refinement.md`.

Exported the balcony and reveal layers as separate reusable GLBs with source/generator hashes and true generation-time evidence. Positions, normals and colors survive reimport with zero error, and local/browser construction agrees; material and identity also verify. The exporter accepts only the two pinned Knight layers, an explicit localhost port and new output files. It does not export the original building, collision or Blender scene. Original evidence is retained; the shareable verification record omits workstation paths. See `docs/knight-standalone-export-2026-11-10.md`.

Final local checks: 173/173 JS unit tests, production build, format with automatic line endings and all 191 archived source/model checksums pass. This complements the 14/14 integrated browser regressions above and the dedicated Knight views; full browser suite/Linux CI remain unrun. Earlier geometry and source evidence remain intact. No commit, push or deployment.

## 2026-11-10 - Gerlinger masonry, Johnson capitals and evidence corrections (local)

Added a shallow Gerlinger east masonry overlay: 36 central alternating brick accents and 15 compact window-crown pieces, preserving existing apertures and awnings. Rejected floating outer-corner candidates after visual review and fitted the retained accents against the actual source mesh. Front/oblique checks retain entrances and sampled collision, with 64 to 65 / 44 to 45 draw calls. Added six Johnson north column capitals with twelve original simplified volutes, preserving the inscription and original column geometry; the 2,832-triangle layer passed front/oblique checks at 81 to 82 / 86 to 87 draws. Both buildings stay level 1. Standalone GLBs and zero-error attribute roundtrip evidence are retained; see their dated refinement documents. Aggregate scene draw-budget validation is separate: the full diagnostic suite subsequently detected 182 draws against the existing <180 budget; a guarded overlay batching fix is in progress, not a reason to increase the threshold.

The Johnson rail audit corrected an earlier candidate premise: the source stair generator and actual GLB already contain two rail assemblies. Adding two more would be unsupported; no rail geometry was changed. Inventory evidence links were updated without changing any status/level, and its count was reconciled to 1,082 rows including the later fixed-person entry. A locally registered Knight balcony output digest was corrected to exact raw JSON bytes rather than an LF-normalized digest; the source JSON, presentation pin and exported artifact were already consistent and unchanged.

Windows autocrlf also altered the unchanged bike-rack, sky and random-template generator working bytes, causing exact-export provenance checks to fail. Their GLB embedded hashes match both Git HEAD and LF source bytes. Restored only those canonical LF bytes and added exact file attributes to preserve them; no geometry, export checksum or assertion was changed. Stable browser reruns are pending. No push/deployment.

## 2026-11-10 - Tykeson canopy, keyboard access and draw-budget recovery (local)

Refined Tykeson's two existing canopy plates into a framed/ribbed, glass-colored infill treatment and added fine upper-cladding seams clipped around the retained window openings. The complete prior 52-object JSON is preserved; all other 50 original objects remain exact. Both verified viewpoints retained 71 draws, entrances and collision. The new standalone GLB roundtrips exactly; opaque glass-colored shading, inferred spacing and unresolved hidden massing remain documented. Level stays 1.

Building cards now anchor synchronously when opened or switched, with desktop/mobile same-task regressions failing on the original implementation and passing after the fix. Keyboard Enter/Space activates labels and card buttons without global movement shortcuts swallowing the native action; keyboard-opened cards receive focus and restore it safely on closing, while pointer opening does not steal focus and Tab remains non-modal. Ten focused browser cases passed, with a strengthened keyboard-enter test pass afterward.

Recovered the original scene budget without removing geometry or raising its threshold: three fixed-source, same-building overlay pairs are merged only after exact JSON digests, generated geometry, static transforms, material and unique ownership checks all succeed. Positions/normals/colors and raycast identity are preserved, along with vegetation and independent source exports. Actual comparison is 182 draws before versus 179 after; the existing toon/PBR <180 regression passes. A configured historical source pin is not eligible for the new recipe and remains separate, whereas corruption under a supported current pin is rejected atomically. Historical before/after tests retain all non-draw exact assertions and permit only fewer/equal draws, rather than requiring redundant work.

Canonical source line endings are now pinned in Git attributes so strict viewer hash checks and the ordinary formatter pass on Windows. Three historically literal-CRLF exporters remain exact-byte exceptions. Past raw-byte generation receipts are unchanged; see `docs/source-byte-normalization-2026-11-10.md`. Full-suite work remains diagnostic until its changed-source/HMR failures are reconciled under the stable version. No commit, push or deployment.

## 2026-11-10 - Frozen current-browser acceptance completed (local)

The current 186 browser tests across 144 files all passed on a frozen source/scene/test state: 182/182 in the main stable batch, plus four complementary fixed-person tests, with zero skipped or flaky results. Raw SHA-256 snapshots confirmed no changes across either stable batch. This is complete current-suite coverage in two batches, not a single 186-test invocation. The earlier non-frozen diagnostic (163 passes, 14 failures) remains preserved; all fourteen failures subsequently passed after the documented fixes and stable reruns. See `docs/browser-validation-2026-11-10.json` for actual times and report hashes.

Final supporting checks passed: 183 JavaScript unit tests, 23 Python tests, production build, default formatting, all 43 viewer baseline/override raw hashes, registered viewer outputs and 195 source/model file checksums. Existing large sound-chunk warning remains. Windows Chrome/SwiftShader acceptance is not Linux CI, real mobile-GPU benchmarking or live deployment verification. Isolated exporter tests retain their artificial removed-DOM console warnings in raw logs. No commit, push or deployment. The next source-supported Susan Campbell candidates remain a plan, not completed geometry.

## 2026-11-10: Next local refinement batch (in progress)

Continued the authorized UO refinement after the frozen 186-case browser acceptance. Susan Campbell's two photo-supported small arched parapet details are being added to the existing merged layer; the complete pre-change specification is preserved. The source pin is updated locally, but visual/export/regression acceptance is still pending. Earlier acceptance applies to the preceding checkpoint, not automatically to this new geometry. No commit, push or deployment.

### Local Susan/NPC results before integration retest

- Susan: retained all 463 existing components and added eight parts for two shallow arched motifs supported by the archived 2011 photo. Exact old source snapshot retained; level remains 1. Front/oblique actual-camera comparisons pass with 81→81 / 79→79 draw calls; entrances and collision contracts unchanged. Standalone GLB 642704 bytes, SHA-256 `40b507d808bab0d438e7481b572a0f03631a409fa68bb7e882c08b27efaffb25`; all 17808 position/normal/color attributes round-trip exactly. The initially tree-obscured front proof was replaced by a verified unobstructed local facade close-up, not claimed as a full-building view. Uncertain projecting window groups remain deferred.
- NPC controls: Space on the person label or close button incorrectly triggered campus jumping. Two new browser cases failed before the fix; all eight related cases pass after narrowly preserving native button Space activation without propagating to movement. Enter/Escape remain tested.
- Local production build and standard formatter pass. Frozen targeted integration retest is running; preceding full-suite receipt is retained separately. No commit, push or deployment.

### Susan/NPC batch acceptance

Frozen focused browser regression: **27/27 passed**, zero failures/skips/flaky, 4.7 minutes; source/browser-test/scene pre/post hashes identical. Existing global draw budget remains **179 (<180)**. The expected invalid-source negative test remains enforced. Full current JS suite **186/186** and Python suite **23/23** pass; build, format, viewer hashes and **197** archived asset records verified. See `docs/browser-validation-2026-11-10-round2.json`. This focused retest supplements, not replaces, the earlier 186-case full-browser receipt. Uncommitted/local only.

## 2026-11-10: Friendly Hall round-shaft batch (in progress)

Following the verified Susan/NPC checkpoint, four photo-supported freestanding porch shafts change only their primitive from box to existing octagonal column. All positions, dimensions, materials and the other 486 objects are preserved. The old source is archived with nested provenance. Local source pin updated; final visual/export/regression evidence is still pending. No commit, push or deployment.

### Friendly batch acceptance and evidence-based stopping point

Only four shaft shape fields changed semantically; all other 486 objects, dimensions/materials/placement, collision and navigation remain exact. New serialized source uses LF and preserves the complete prior raw-byte snapshot, so raw Git text diff is larger than the semantic edit. The building adds 80 triangles but no draw calls. Three actual-camera comparisons pass; standalone building-only GLB (796100 bytes; `cc96fee2b2bf1564a3deb81335557cb1a3e9e9d87bc955fc5f862e1ea2f4311a`) round-trips 22068 position/normal/color attributes exactly. Export stdout receipt was recorded later with actual record time; no unavailable export timestamp invented.

Final frozen focused browser regression **7/7 passes**, zero failed/skipped/flaky, source/test/scene hashes unchanged; fixed scene budget remains **179**. See `docs/browser-validation-2026-11-10-round3.json`. All **187 JS tests**, build and normal formatter pass; all **43** template/override raw hashes and **199** archived asset records verified. The unchanged Python scope passed 23/23 in the preceding batch.

A bounded review of University Hall, Villard Hall and Gerlinger Annex found no reliable new small addition: existing details already cover the visible candidates, unresolved roof mappings need better evidence, and the Annex reference has an existing identity warning. See `docs/refinement-candidate-audit-2026-11-10-c-stop.md`. End this batch rather than invent geometry or consume quota without benefit. Usage balance is not exposed. Every change remains local/uncommitted; no push/deploy or upstream-pin claim.

## 2026-11-10: Continued evidence and interaction quality pass (in progress)

Following the final geometry checkpoint, the continued request now checks new public sources rather than repeating exhausted photo candidates, and tests real interaction defects. Archived reference README counts were stale: verified all 23 manifest records against raw bytes and corrected both languages to 15 photo files, 2 aerial subsets, 5 design images and 1 texture. Retained files are not all valid current building references; the existing Gerlinger Annex identity warning remains explicit. No source image added or relicensed. A newly reproduced person-label pointer/focus conflict is under bounded repair and verification. No publication.

### New-source Annex and NPC focus results (integration pending)

- Reopened official UO survey evidence and independently inspected the photographed building sign and site plan: the modern Annex north frontage can be distinguished from the misidentified archived Commons image. The survey image has no verified open image license and stays link-only; no source pixels are added or reused as textures. Five shallow 0.03 m recesses are an explicitly stylized use of the existing module, not measured count/spacing. Only the upper panel is repartitioned; the other 83 objects, facade envelope, collision and entrance records remain unchanged. Real raycasts verify 0.03 m depth. Context/oblique/close comparisons keep 39/38/36 draws unchanged; trees are not moved or hidden.
- Annex export: 179300 bytes, SHA `9572877db1ce9a010e09f87eddb953926bd38faaf4bcb782ba7bd30776ed7bf8`; 2700 building and 2208 vegetation vertices round-trip position/normal/color exactly. Raw stdout retained, unknown export time stays null.
- Reproduced NPC pointerleave incorrectly clearing ongoing keyboard focus (red 0/1). Separated model-hover, label-hover and focus; 10/10 related browser checks now pass, including reverse blur, hidden/disposed cleanup and not stealing another input focus.
- All 189 JS tests, build and normal formatter pass. Frozen 16-case integration retest is running; no publication.

### Annex/NPC batch acceptance

Frozen integration **16/16 passed**, 144.9 s, no failed/skipped/flaky cases and no runtime/scene/browser-test hash drift. Global draw count remains **179**; Annex context/oblique/close counts remain **39/38/36**. Current 189 JS tests, build/format, 43 raw viewer/template records, 201 asset registry records and 23 reference-image archive records verified. See `docs/browser-validation-2026-11-10-round4.json`. Local uncommitted only; continuing independent source research after this checkpoint.

## 2026-11-10: Chapman west relief batch (in progress)

Independent review confirms the west entry projection lacks the photo-visible shallow arcade pattern; existing other-face motifs are outside this scope. Proceeding with original, limited 10 m relief using the existing generator and retained 144 objects. Source remains link-only UO survey: a new attribution-only low-resolution photo does not satisfy the pinned archival license whitelist, and focused CC/PD replacements were different universities. No false license, CI relaxation or public photo intake. Source pin updated locally; visual/export/regression checks pending. The reviewed pinned reference checker passes all 23 existing records; semantic activity, campus identity and landcover checks also passed.

### Chapman and native-button results (integration pending)

Chapman now retains all 144 prior objects and adds 121 pieces for a continuous shallow stone band with twelve 4 cm arch-relief motifs. The first isolated-arch version looked like hanging horseshoes and was rejected, not accepted because tests passed. Equivalent rotations were normalized into the existing validator range without relaxing it; corrected close/oblique cameras now show the actual frieze. Final three-view local comparisons maintain 109/44/41 draws. The original 144-object fixture now checks the exact preserved prefix and explicit added count, not a weakened inequality.

Independent overlay GLB is 419904 bytes, SHA `90ebcc700a8809c30242066f3f8877344f53c6e7cf8d56e726e7c5c704d5573d`, with 10872 building and 720 shrub vertices; position/normal/color round-trip error is zero. Raw stdout is retained and unknown generation time remains null.

A further real keyboard defect was reproduced: Follow and Settings buttons consumed Space as a world jump (red 0/2). The shared key handler now returns only for Space targeted at a native button. Native activation works without jumping; viewport Space still jumps and mouse-click Follow then W still moves. Eight local related cases pass. Existing upstream baseline remains unchanged; the downstream override is explicitly hashed. Frozen 15-case integration retest is running. No commit/push/deploy.

### Chapman/native-button batch acceptance

Frozen integration **15/15 passed**, 132.5 s, zero failed/skipped/flaky; source/scene/browser-test hashes unchanged. Chapman view budgets **109/44/41** remain unchanged; global count **179**. Native button activation, viewport jumping, W movement, NPC/building keyboard controls and overview wheel/pinch/slow-frame regressions pass. Current **191 JS tests**, build/format, 43 viewer raw hashes, 203 open-asset records and all 23 reference-image records pass. See `docs/browser-validation-2026-11-10-round5.json`. This supplements previous full/focused receipts, not a fresh full-browser run. No commit, push or deployment.

## Release closeout, 2026-11-10T22:09:23.045485+00:00

The user instructed: finish the current batch, record it, push/deploy, then stop. No further implementation started. The latest Carson candidate remains explicitly unimplemented; the additional search/touch audit passed 6/6 without code changes. Read-only proposed extra overlay batching was rejected: incompatible semantic buckets or already-batched content, no safe new benefit.

Publishing the complete locally verified November 10 batch from existing `main` baseline `8cbb19b71268090c086a8ec2eb25ed8476137fb3`. A fresh fetch showed no ahead/behind divergence with origin/main. Existing GitHub Pages workflow is the deployment route; no credentials, permissions or hosting settings are being changed. Release commit and actual workflow/deployment outcomes are recorded by GitHub after this entry, not assumed here. All earlier local/pending statements are historical. No additional refinement will run after publication verification.
