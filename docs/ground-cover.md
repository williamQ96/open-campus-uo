# Eugene campus ground cover

This is a visual reconstruction of the full 2 km × 2 km scene. Its bounds also include nearby streets and properties outside UO. No parking count, restriction, walking route or timetable in this layer is an official campus service.

## Sources and scope

- The [surface extract](../apps/web-preview/public/scene/grounds/uo-surfaces.json) and [derived bay and paint data](../apps/web-preview/public/scene/grounds/bays.json) credit [© OpenStreetMap contributors](https://www.openstreetmap.org/copyright) under [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/). The extract records its Overpass query and database timestamp. It stores selected tags, way or relation identifiers and local polylines rounded to centimetres. Rounding is a storage choice and does not imply survey precision. Coordinates use the origin in the scene manifest, in EPSG 3740.
- [Eugene impervious areas](https://gis.eugene-or.gov/arcgis/rest/services/PWE/Land/MapServer/22), the [UO transportation plan](https://transportation.uoregon.edu/sites/default/files/2026-04/UO%20Campus%20Transportation%20Plan.pdf#page=35) and the [archived USDA aerial view](../data/metadata/naip-2024-main-campus-reference.json) are cross-checks. City coverage varies across the campus. The city response, plan graphics and aerial pixels are not shipped in these ground masks.
- [Existing local parking](../apps/web-preview/public/scene/grounds/site-bays.json) comes from the project's clinical drop-off, Carson clinic court, southwest campus green, Moss South and Moss Seventeenth layouts. Their own markings stay in place. The three vehicle models are original project assets.
- Mapped lot outlines and service lanes constrain inferred bays. Where no aisle is mapped, a rectangular lot can admit a provisional central aisle. Footpaths, gates, trees, route corridors, planted areas and mapped special bays limit placement. Sites with too little clearance keep their pavement. Not every lot or individual parking space is surveyed. The vehicle mix is a deterministic sample, with reduced occupancy in the mobile profile. It does not reflect current availability.
- Narrow distance bands mark asphalt and paths. Green parcels use separate tones. Paint uses ground-draped geometry for resolution independent of the ground atlas. Existing plazas and garden meshes keep their materials. This layer changes visible surfaces and parked-car collision only. It does not promote map lines into navigation or change any building's tracking status.

## Rebuild

Run `python scripts/build-campus-ground-cover.py` from the repository root. The generator works offline with the versioned extract. Run with `--import-osm <file>` only after obtaining a new matching Overpass response. Recheck changes to roads, paths, bay clearances and site masks before adopting a refresh.

With the local preview running, use `node scripts/bake-fast-campus.mjs http://127.0.0.1:5297/ --ground-only` in `apps/web-preview`, adjusting the local port if necessary. This rebuilds the fast ground from the detailed scene at noon without baking moving actors, parked vehicles, shadows or fog. Verify `npm test`, `npm run build` and `tests/browser/ground-cover.spec.js`. Compare the same camera positions at Villard, EMU, Carson, HEDCO, Moss Street and the river. Confirm that activity off removes parked vehicles and their collisions.

## 中文说明

地表覆盖完整的 2 × 2 公里场景，包含校园之外的街区。道路、步行与骑行铺装、停车场及绿地采用上面的 OpenStreetMap 数据，保留 ODbL 署名和可下载的派生数据。市政地表图、UO 交通规划与项目存档航片用于核对。原有广场、庭院和已划线停车区保留各自的精细模型。

车道宽度、部分车位排列及车辆占用是视觉推算。车位避开已识别的通道和绿岛，空间不足时只保留停车场地面。没有准确资料的部分仍需后续校准。地面升级不改变原有建筑追踪名单或导航图。手机采用较小的地表贴图和较少的车辆。关闭校园活动会移除停放车辆及相应碰撞。

在仓库根目录运行上述地表脚本后，启动本地预览，在网页应用目录重新烘焙首屏地面。运行测试并检查同机位前后截图。停车数字不代表学校公布的容量或实时余位。
