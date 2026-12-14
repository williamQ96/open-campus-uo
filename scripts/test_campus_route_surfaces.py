# SPDX-License-Identifier: Apache-2.0
"""Regression checks for the final JSON grid used by the routing client."""

from importlib import import_module
import json
import unittest

from shapely.geometry import MultiPolygon, Polygon, box

coverage = import_module("build-campus-route-surfaces")


class CoverageTest(unittest.TestCase):
    def exported(self, shape):
        rings = json.loads(json.dumps(coverage.encode_polygons(shape)))
        result = MultiPolygon([Polygon(p[0], p[1:]) for p in rings])
        self.assertGreater(result.area, 0)
        self.assertTrue(result.is_valid)
        self.assertEqual(rings, coverage.encode_polygons(shape))
        return result

    def test_rounded_contact_and_clear_gap(self):
        for gap, expected in [(0.0004, 1), (0.0006, 2)]:
            shape = MultiPolygon([box(0, 0, 1, 1), box(1 + gap, 0, 2 + gap, 1)])
            result = self.exported(shape)
            self.assertEqual(len(result.geoms), expected)
            self.assertAlmostEqual(result.area, 2)

    def test_thin_neck(self):
        for half_width, count in [(0.0004, 2), (1, 1)]:
            shape = box(0, 0, 10, 10).union(box(20, 0, 30, 10))
            shape = shape.union(box(10, 5 - half_width, 20, 5 + half_width))
            result = self.exported(shape)
            self.assertEqual(len(result.geoms), count)
            self.assertAlmostEqual(result.area, 200 if count == 2 else 220)

    def test_holes(self):
        shape = box(0, 0, 4, 4)
        for hole in [box(1, 1, 1.0004, 1.0004), box(2, 2, 3, 3), box(1, 0.0004, 2, 0.6)]:
            shape = shape.difference(hole)
        result = self.exported(shape)
        self.assertEqual(len(result.geoms[0].interiors), 1)
        self.assertAlmostEqual(result.area, 14.4)

    def test_collapsed_triangle(self):
        shape = Polygon([(0, 0), (0.0202, 0.0019), (0.0204, 0.00205)])
        result = self.exported(shape)
        self.assertTrue(result.equals(Polygon([(0, 0), (0.020, 0.002), (0.021, 0.002)])))
        with self.assertRaises(ValueError):
            coverage.encode_polygons(Polygon([(0, 0), (0.0001, 0), (0, 0.0001)]))

    def test_shipped_rows(self):
        data = coverage.root / "apps/web-preview/data/campus-route-surfaces.json"
        rows = json.loads(data.read_text(encoding="utf-8"))
        self.assertTrue(rows)
        self.assertEqual(len(rows), len({r["package"] for r in rows}))
        for row in rows:
            for field in ("polygons_enu_m", "strict_attachment_polygons_enu_m"):
                if field not in row and field.startswith("strict_"):
                    continue
                with self.subTest(package=row["package"], field=field):
                    parts = [Polygon(v[0], v[1:]) for v in row[field]]
                    self.assertTrue(parts and all(p.area > 0 and p.is_valid for p in parts))
                    self.assertTrue(MultiPolygon(parts).is_valid)


if __name__ == "__main__":
    unittest.main()
