// SPDX-License-Identifier: Apache-2.0
import { Frustum, Matrix4, Sphere, Vector3 } from "three";
import sites from "./uo-art.json" with { type: "json" };

// These are site obstacles, independent of download timing or the selected LOD.
export const sculptureBoxes = sites.flatMap((site) => site.boxes);
const range = { smooth: 28, balanced: 55, fine: 95 };
export function focusSculpture(id, camera, orbit) {
  const [key, part, ...rest] = (id ?? "").split("-");
  const site = sites.find((s) => s.id === key);
  if (!site) return false;
  const point =
    part === undefined
      ? site
      : site.anchors?.find((anchor) => anchor.part === part);
  if (!point || rest.length) return false;
  const { e, n, yaw, ground } = point,
    top = site.top;
  const [heading, radius, rise] =
    point === site && site.camera
      ? site.camera
      : [yaw + (key === "074" && part === "B" ? 169 : 12), 11.7, 4.1];
  const a = (heading * Math.PI) / 180;
  orbit.target.set(e, (ground + top) / 2, -n);
  camera.position
    .copy(orbit.target)
    .add(new Vector3(Math.sin(a) * radius, rise, Math.cos(a) * radius));
  orbit.update();
  return true;
}

export function createSculptures(camera, root) {
  const frustum = new Frustum(),
    matrix = new Matrix4();
  const records = sites.map((site) => {
    const { top, id } = site;
    // Group members can be far apart. Test each disc, not the middle of the quad.
    const spheres = (site.anchors || [site]).map(
      (p) =>
        new Sphere(
          new Vector3(p.e, (p.ground + top) / 2, -p.n),
          id === "071" || id === "080" ? 5 : 3,
        ),
    );
    return {
      site,
      spheres,
      requested: false,
      near: false,
      blocks: ["base", "detail"].map((tier) => ({
        ...site[tier],
        sculpture: id,
        tier,
      })),
    };
  });
  const blocks = records.flatMap((r) => r.blocks);
  const failures = [];
  return {
    blocks,
    install(block, mesh) {
      const r = records.find((item) => item.site.id === block.sculpture);
      // Retain the registered stone until its replacement has passed pin/mesh
      // checks. Leave site collision and navigation intact, even after an error.
      if (block.tier === "base" && r.site.replaces)
        root?.getObjectByName(r.site.replaces)?.removeFromParent();
      r[block.tier] = mesh;
      // The base and the upgrade occupy identical contacts and never draw together.
      mesh.visible = false;
      mesh.frustumCulled = true;
    },
    fail(block) {
      failures.push(block.url);
    },
    update(level, canRequest) {
      frustum.setFromProjectionMatrix(
        matrix.multiplyMatrices(
          camera.projectionMatrix,
          camera.matrixWorldInverse,
        ),
      );
      let best,
        nearest = Infinity;
      for (const r of records) {
        if (!r.base) continue;
        let distance = Infinity;
        for (const sphere of r.spheres)
          distance = Math.min(
            distance,
            camera.position.distanceTo(sphere.center),
          );
        r.near = distance < range[level] * (r.near ? 1.15 : 1);
        const showDetail = !!r.detail && r.near;
        r.base.visible = !showDetail && distance < 360;
        if (r.detail) r.detail.visible = showDetail;
        if (
          canRequest &&
          r.near &&
          !r.requested &&
          distance < nearest &&
          r.spheres.some((sphere) => frustum.intersectsSphere(sphere))
        ) {
          nearest = distance;
          best = r;
        }
      }
      if (best) {
        best.requested = true;
        return best.blocks[1];
      }
    },
    state: () => ({
      failed: [...failures],
      sites: records.map(({ site, base, detail }) => ({
        id: site.id,
        base: !!base,
        detail: !!detail,
        visible: detail?.visible ? "detail" : base?.visible ? "base" : null,
      })),
    }),
  };
}
