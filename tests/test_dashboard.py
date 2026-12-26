import json
import unittest
from pathlib import Path

from gasinsight.dashboard import build, point

DRAFT = Path(__file__).parents[1] / "dashboards/gasinsight.lvdash.json"


class DashboardTest(unittest.TestCase):
    def test_point_avoids_hole(self):
        outer = [[0, 0], [8, 0], [8, 8], [0, 8], [0, 0]]
        hole = [[1, 1], [7, 1], [7, 7], [1, 7], [1, 1]]
        x, y = point(dict(type="Polygon", coordinates=[outer, hole]))
        self.assertFalse(1 < x < 7 and 1 < y < 7)

    def test_generated_layout(self):
        draft = json.loads(DRAFT.read_text())
        self.assertEqual(draft["pages"], build([])["pages"])
        self.assertEqual(len(draft["pages"]), 5)
        names = {d["name"] for d in draft["datasets"]}
        used = set()
        for page in draft["pages"]:
            occupied = set()
            for item in page["layout"]:
                w, p = item["widget"], item["position"]
                query = w["queries"][0]["query"]
                used.add(query["datasetName"])
                for x in range(p["x"], p["x"] + p["width"]):
                    self.assertIn(x, range(6))
                    for y in range(p["y"], p["y"] + p["height"]):
                        self.assertNotIn((x, y), occupied)
                        occupied.add((x, y))
        self.assertEqual(used, names)
