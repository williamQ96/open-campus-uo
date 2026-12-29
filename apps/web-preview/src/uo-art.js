// SPDX-License-Identifier: Apache-2.0
import { Frustum, Matrix4, Sphere, Vector3 } from "three";
import sites from "./uo-art.json" with { type: "json" };

// These are site obstacles, independent of download timing or the selected LOD.
export const sculptureBoxes = sites.flatMap((site) => site.boxes);
const range = { smooth: 28, balanced: 55, fine: 95 };
export function focusSculpture(id, camera, orbit) {
  const site = sites.find((s) => s.id === id);
  if (!site) return false;
  const { e, n, yaw, ground, top } = site;
  const a = ((yaw + 12) * Math.PI) / 180;
  orbit.target.set(e, (ground + top) / 2, -n);
  camera.position
    .copy(orbit.target)
    .add(new Vector3(Math.sin(a) * 11.7, 4.1, Math.cos(a) * 11.7));
  orbit.update();
  return true;
}

export function createSculptures(camera) {
  const frustum = new Frustum(),
    matrix = new Matrix4();
  const records = sites.map((site) => {
    const { e, n, top, ground, id } = site;
    const center = new Vector3(e, (top + ground) / 2, -n);
    const sphere = new Sphere(center, id === "071" ? 5 : 3);
    return {
      site,
      sphere,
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
        const distance = camera.position.distanceTo(r.sphere.center);
        r.near = distance < range[level] * (r.near ? 1.15 : 1);
        const showDetail = !!r.detail && r.near;
        r.base.visible = !showDetail && distance < 360;
        if (r.detail) r.detail.visible = showDetail;
        if (
          canRequest &&
          r.near &&
          !r.requested &&
          distance < nearest &&
          frustum.intersectsSphere(r.sphere)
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
