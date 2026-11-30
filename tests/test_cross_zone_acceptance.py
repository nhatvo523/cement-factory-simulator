"""Slow cross-zone simulator acceptance tests with same-seed controls.

Thresholds characterize the simulator and have not been calibrated against plant data.
"""

import unittest
from functools import lru_cache

from factory_sim.core.config import load_plant, load_scenario
from factory_sim.core.engine import simulate
from factory_sim.core.telemetry import load_tag_config, public_frames
from factory_sim.server import CONFIGS


class SlowCrossZoneAcceptanceTest(unittest.TestCase):
    BALANCE_TOLERANCE_T = 1e-8
    MINIMUM_BASELINE_RATIO = 0.9

    @classmethod
    def setUpClass(cls):
        cls.plant, cls.assets = load_plant(CONFIGS / "model_types", CONFIGS / "plants/bulk_material_line.json")
        cls.tags = load_tag_config(CONFIGS / "model_types", cls.assets, cls.plant)["tags"]
        cls.baseline = lru_cache(maxsize=None)(cls.run_case)

    @classmethod
    def tearDownClass(cls):
        cls.baseline.cache_clear()

    def events(self, name):
        return load_scenario(CONFIGS / "scenarios" / f"{name}.json", self.assets)["events"]

    @staticmethod
    def equipment(frame):
        return frame["ground_truth"]["equipment"]

    @staticmethod
    def reading(frame, tag):
        return frame["measurements"][tag.split(".", 1)[0]][tag]

    @classmethod
    def run_case(cls, step, duration, checkpoints, events=()):
        plant = {**cls.plant, "step_s": step}
        baseline = load_scenario(CONFIGS / "scenarios/baseline.json", cls.assets)
        scenario = {**baseline, "duration_s": duration, "events": list(events)}
        opening = {cell["grade"]: cell["initial_t"] for cell in plant["cement_dispatch"]["compartments"].values()}
        selected = {}
        worst_balance = worst_negative_inventory = worst_overdraw = 0.0
        frames = simulate(plant, cls.assets, scenario)
        for frame in public_frames(frames, cls.tags, plant, cls.assets, ground_truth=True):
            truth = frame["ground_truth"]
            equipment = truth["equipment"]
            balance = truth["balance"]
            worst_balance = max(worst_balance, abs(balance["dry_residual_t"]), abs(balance["water_residual_t"]))
            closing = equipment["SL-401"]["grades"]
            worst_negative_inventory = max(worst_negative_inventory, -min(closing.values()))
            for asset in equipment.values():
                if "inventory_t" in asset:
                    worst_negative_inventory = max(worst_negative_inventory, -asset["inventory_t"])
            for grade, loader in (("A", "LD-501"), ("B", "SP-502")):
                shipped = equipment[loader]["outlet_tph"] * step / 3600
                worst_overdraw = max(worst_overdraw, shipped - opening[grade])
            opening = closing
            if frame["time_s"] in checkpoints:
                selected[frame["time_s"]] = frame
        return selected, worst_balance, worst_negative_inventory, worst_overdraw

    def compare(self, step, duration, checkpoints, events):
        self.assertLessEqual(duration, 7200)
        self.assertEqual(self.assets["stockpile"]["parameters"]["initial_t"], 48)
        checkpoints = frozenset(checkpoints)
        baseline = type(self).baseline(step, duration, checkpoints)
        incident = self.run_case(step, duration, checkpoints, events)
        for label, (frames, balance, negative_inventory, overdraw) in (("baseline", baseline), ("incident", incident)):
            with self.subTest(run=label, step=step):
                self.assertEqual(frames.keys(), checkpoints)
                self.assertLessEqual(balance, self.BALANCE_TOLERANCE_T, "material balance residual (t)")
                self.assertLessEqual(negative_inventory, self.BALANCE_TOLERANCE_T, "negative inventory (t)")
                self.assertLessEqual(overdraw, self.BALANCE_TOLERANCE_T, "dispatch from unavailable inventory (t)")
        return baseline[0], incident[0]

    def assert_bulk_dispatch(self, baseline, incident, time):
        control = self.equipment(baseline[time])
        actual = self.equipment(incident[time])
        normal_bulk = control["SP-502"]["outlet_tph"]
        self.assertGreater(normal_bulk, 0, "checkpoint must exercise bulk loading")
        self.assertGreaterEqual(actual["SP-502"]["outlet_tph"], self.MINIMUM_BASELINE_RATIO * normal_bulk)

    def assert_cement_mill_b_has_feed(self, baseline, incident, time):
        control = self.equipment(baseline[time])
        actual = self.equipment(incident[time])
        self.assertGreater(actual["clinker_silo"]["inventory_t"], self.BALANCE_TOLERANCE_T)
        self.assertGreaterEqual(actual["CM-401B"]["fresh_inlet_tph"],
                                self.MINIMUM_BASELINE_RATIO * control["CM-401B"]["fresh_inlet_tph"])

    def test_cf301_trip_propagates_through_kiln_raw_mill_and_clinker_buffer(self):
        events = self.events("kiln_id_fan_trip")
        baseline, incident = self.compare(1, 1081, {600, 601, 660, 1081}, events)
        current = "CF-301.fan_drive.current_a"
        draft = "CF-301.draft_gauge_pa"
        temperature = "PH-301.cyclone_1.gas_temperature_c"
        self.assertGreater(self.reading(incident[600], current), 1)
        self.assertGreater(abs(self.reading(incident[600], draft)), 100)
        self.assertEqual(self.equipment(incident[601])["kiln_id_fan"]["operating_state"], "TRIPPED")
        self.assertLessEqual(self.reading(incident[601], current), 1)
        self.assertLessEqual(abs(self.reading(incident[601], draft)), 100)
        self.assertLess(self.reading(baseline[601], temperature) - self.reading(incident[601], temperature), 20)
        self.assertGreaterEqual(self.reading(baseline[660], temperature) - self.reading(incident[660], temperature), 20)
        early = self.equipment(incident[601])["drying_mill"]["fresh_inlet_tph"]
        self.assertAlmostEqual(early, self.equipment(baseline[601])["drying_mill"]["fresh_inlet_tph"])
        self.assertLessEqual(self.equipment(incident[1081])["drying_mill"]["fresh_inlet_tph"],
                             0.8 * self.equipment(baseline[1081])["drying_mill"]["fresh_inlet_tph"])

        baseline, incident = self.compare(60, 7200, {4560, 4620, 4680, 4740, 4800, 6000, 7200}, events)
        self.assertGreater(self.equipment(incident[4560])["clinker_silo"]["inventory_t"], 0)
        self.assert_cement_mill_b_has_feed(baseline, incident, 4620)
        self.assertLessEqual(self.equipment(incident[4740])["clinker_silo"]["inventory_t"], self.BALANCE_TOLERANCE_T)
        for time in (4800, 6000, 7200):
            with self.subTest(time=time):
                actual = self.equipment(incident[time])
                self.assertLessEqual(actual["clinker_silo"]["inventory_t"], self.BALANCE_TOLERANCE_T)
                for mill in ("CM-401A", "CM-401B"):
                    self.assertLessEqual(actual[mill]["fresh_inlet_tph"], 0.1)
        for time in (6000, 7200):
            self.assert_bulk_dispatch(baseline, incident, time)
    def test_rm201_heat_shortage_changes_feed_and_internal_meal_moisture(self):
        gas_out = "RM-201.gas_outlet_temperature_c"
        for fraction in (0.75, 0.15):
            with self.subTest(heat_fraction=fraction):
                events = [{"at_s": 600, "target": "drying_mill.heat_availability_fraction", "value": fraction}]
                baseline, incident = self.compare(1, 660, {600, 601, 660}, events)
                initial_stock = self.equipment(incident[600])["product_silo"]
                self.assertAlmostEqual(initial_stock["inventory_t"], 34.94, delta=0.05)
                self.assertAlmostEqual(initial_stock["inventory_moisture_fraction"], 0.005)
                if fraction == 0.75:
                    control = self.equipment(baseline[660])["drying_mill"]
                    actual = self.equipment(incident[660])["drying_mill"]
                    feed_ratio = actual["fresh_inlet_tph"] / control["fresh_inlet_tph"]
                    self.assertGreaterEqual(feed_ratio, 0.75)
                    self.assertLessEqual(feed_ratio, 0.9)
                    self.assertGreaterEqual(self.reading(incident[660], gas_out) - self.reading(baseline[660], gas_out), 10)
                    self.assertAlmostEqual(actual["outlet_moisture_fraction"], 0.005, delta=0.0005)
                else:
                    first = self.equipment(incident[601])["drying_mill"]
                    self.assertAlmostEqual(first["fresh_inlet_tph"], 48, delta=0.1)
                    self.assertGreaterEqual(first["outlet_moisture_fraction"], 0.03)
                    self.assertTrue(first["wet_meal"])
                    for time, minimum in ((601, 0), (660, 0.0005)):
                        actual = self.equipment(incident[time])["product_silo"]["inventory_moisture_fraction"]
                        control = self.equipment(baseline[time])["product_silo"]["inventory_moisture_fraction"]
                        if time == 601:
                            self.assertLess(actual - control, 0.0005)
                        self.assertGreaterEqual(actual - control, minimum)
                self.compare(60, 5400, {5400}, events)
