import csv
import math
import sys
import unittest
from collections import defaultdict
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import build_gtfs as b


def dist(a, c):
    return math.hypot((a[0] - c[0]) * 110600, (a[1] - c[1]) * 110480)


class FeedTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.t = b.build(date(2026, 12, 23))
        cls.stops = {s["stop_id"]: (float(s["stop_lat"]), float(s["stop_lon"])) for s in cls.t["stops"]}
        cls.source = {r["stop_id"]: r["source"] for r in b.read("stops")}
        cls.lines, cls.patterns, cls.rows = defaultdict(list), defaultdict(list), defaultdict(list)
        for p in cls.t["shapes"]:
            cls.lines[p["shape_id"]].append((float(p["shape_dist_traveled"]), float(p["shape_pt_lat"]), float(p["shape_pt_lon"])))
        for r in b.read("patterns"):
            cls.patterns[r["pattern_id"]].append((r["stop_id"], float(r["shape_dist_traveled"])))
            cls.rows[r["pattern_id"]].append(r)

    def test_all_routes_of_the_amb(self):
        with (ROOT / "research/amb_tpc_routes/routes.csv").open(encoding="utf-8-sig", newline="") as f:
            amb = {r["route_code"].replace(" ", ""): r for r in csv.DictReader(f)}
        self.assertEqual({r["route_short_name"] for r in self.t["routes"]}, set(amb))
        self.assertEqual({s["stop_id"] for s in self.t["stop_times"]}, set(self.stops))
        # Peak and low-demand headways as published
        for code, r in amb.items():
            bands = [f for f in self.t["frequencies"] if f["trip_id"].startswith(code + "-")]
            peak = min(int(f["headway_secs"]) for f in bands if f["trip_id"].endswith("weekday"))
            low = [int(f["headway_secs"]) for f in bands if f["trip_id"].endswith("sunday")]
            self.assertEqual(peak, int(r["frequency_peak_min"]) * 60, code)
            self.assertEqual(low, [int(r["frequency_low_demand_min"]) * 60], code)

    def beside(self, pid):
        line, i = self.lines[pid], 1
        for sid, s in self.patterns[pid]:
            while i < len(line) - 1 and line[i][0] < s:
                i += 1
            p, q, x = line[i - 1], line[i], self.stops[sid]
            f = (s - p[0]) / ((q[0] - p[0]) or 1)
            here = (p[1] + f * (q[1] - p[1]), p[2] + f * (q[2] - p[2]))
            cross = (q[2] - p[2]) * (x[0] - p[1]) - (q[1] - p[1]) * (x[1] - p[2])
            yield sid, dist(here, x), cross < 0

    def test_stops_lie_beside_their_line(self):
        for pid in self.patterns:
            for sid, away, _ in list(self.beside(pid))[1:-1]:
                self.assertLess(away, 35, (pid, sid))

    def test_estimated_stops_are_on_the_right_hand_side(self):
        side = [right for pid in self.patterns for sid, _, right in self.beside(pid) if self.source[sid] == "estimated"]
        self.assertGreater(sum(side) / len(side), 0.95)

    def test_distances_match_the_line(self):
        for pid, line in self.lines.items():
            for p, q in zip(line, line[1:]):
                self.assertLess(abs(dist(p[1:], q[1:]) - (q[0] - p[0])), 3, pid)
            self.assertEqual(self.patterns[pid][0][1], 0, pid)
            self.assertLess(abs(self.patterns[pid][-1][1] - line[-1][0]), 1, pid)
            for (a, x), (c, y) in zip(self.patterns[pid], self.patterns[pid][1:]):
                self.assertNotEqual(a, c, pid)
                self.assertGreater(y - x, 100, (pid, a, c))
                self.assertLess(y - x, 1100, (pid, a, c))

    def test_every_route_goes_out_and_back(self):
        for pid, stops in self.patterns.items():
            if pid != "17":  # Leaves from Bavaria 2 and ends in Café Madrid
                self.assertLess(dist(self.stops[stops[0][0]], self.stops[stops[-1][0]]), 120, pid)
            self.assertEqual(len(list(dict.fromkeys(r["headsign"] for r in self.rows[pid]))), 2, pid)

    def test_public_names(self):
        for s in self.t["stops"]:
            self.assertNotRegex(s["stop_name"], r"(?i)^$|sin nombre|provisional|[ns]-[ns]\b|\s{2}|[.,]$")

    def test_speeds_are_plausible(self):
        for pid, rows in self.rows.items():
            speed = float(rows[-1]["shape_dist_traveled"]) / int(rows[-1]["run_seconds"]) * 3.6
            self.assertTrue(14 < speed < 19, (pid, speed))

    def test_frequencies_and_calendar(self):
        last = {}
        for f in self.t["frequencies"]:
            self.assertLess(f["start_time"], f["end_time"])
            self.assertGreaterEqual(f["start_time"], last.get(f["trip_id"], ""))
            last[f["trip_id"]] = f["end_time"]
        added = {r["date"] for r in self.t["calendar_dates"] if r["exception_type"] == 1}
        self.assertEqual(added, {"20261225", "20270101", "20270111", "20270322"})


if __name__ == "__main__":
    unittest.main()
