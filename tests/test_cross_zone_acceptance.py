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

    def test_sp401a_efficiency_ramp_changes_recycle_and_load_without_trip(self):
        events = self.events("cement_separator_a_efficiency_loss")
        self.assertEqual([event["at_s"] for event in events], list(range(600, 1081, 60)))
        ramp = list(range(660, 1141, 60))
        baseline, incident = self.compare(60, 5400, {*ramp, 1500, 5400}, events)
        current = "SP-401A.separator_drive.current_a"
        self.assertGreaterEqual(self.reading(incident[720], current) - self.reading(baseline[720], current), 0.5)
        for time in ramp:
            with self.subTest(time=time):
                self.assertTrue(self.reading(incident[time], "SP-401A.run_feedback"))
                self.assertFalse(self.reading(incident[time], "SP-401A.trip_feedback"))
        self.assertGreaterEqual(len({self.equipment(incident[t])["SP-401A"]["fines_fraction"] for t in ramp}), 9)
        for tag, increase in (
            (current, 4),
            ("SP-401A.separator.differential_pressure_pa", 120),
            ("CM-401A.drive.current_a", 10),
            ("CM-401A.drive.power_kw", 60),
        ):
            with self.subTest(tag=tag):
                self.assertGreaterEqual(self.reading(incident[1140], tag) - self.reading(baseline[1140], tag), increase)

        control = self.equipment(baseline[1140])
        actual = self.equipment(incident[1140])
        separator = actual["SP-401A"]
        product = separator["outlet_tph"]
        recycle = separator["recycle_tph"]
        self.assertGreaterEqual(recycle - control["SP-401A"]["recycle_tph"], 5)
        self.assertGreaterEqual(control["SP-401A"]["outlet_tph"] - product, 1)
        self.assertEqual(separator["fines_fraction"], 0.5)
        self.assertAlmostEqual(recycle, product)
        self.assertAlmostEqual(actual["SP-401B"]["outlet_tph"], control["SP-401B"]["outlet_tph"],
                               delta=0.01 * control["SP-401B"]["outlet_tph"])
        opening_a = self.equipment(incident[1080])["SL-401"]["grades"]["A"]
        closing_a = actual["SL-401"]["grades"]["A"]
        self.assertAlmostEqual(closing_a, opening_a + (product - actual["LD-501"]["outlet_tph"]) / 60,
                               delta=self.BALANCE_TOLERANCE_T)
        lab = "SP-401A.lab.blaine_m2_kg"
        control_sample, = baseline[1500]["lab"]["SP-401A"][lab]
        incident_sample, = incident[1500]["lab"]["SP-401A"][lab]
        self.assertEqual(control_sample["sampled_at_s"], 1200)
        self.assertEqual(incident_sample["sampled_at_s"], control_sample["sampled_at_s"])
        self.assertAlmostEqual(incident_sample["value"], control_sample["value"], delta=2)

    def test_pk501_jam_stops_bags_and_preserves_bulk_dispatch(self):
        events = self.events("bag_packer_jam")
        checkpoints = {*range(600, 626), 665, 1081}
        baseline, incident = self.compare(1, 1081, checkpoints, events)
        fault = "PK-501.fault_feedback"
        current = "PK-501.rotor_drive.current_a"
        bag_rate = "PK-501.bags_per_min"
        packer_counter = "PK-501.bags_count"
        conveyor_counter = "BC-501.discharge.bags_count"
        self.assertFalse(self.reading(incident[600], fault))
        self.assertTrue(self.reading(incident[601], fault))
        self.assertGreater(self.reading(baseline[601], current), 1)
        self.assertLessEqual(self.reading(incident[601], current), 1)
        last_packed_count = self.reading(incident[600], packer_counter)
        for time in checkpoints:
            self.assertEqual(self.reading(incident[time], packer_counter), last_packed_count)
            self.assertLessEqual(self.reading(incident[time], conveyor_counter), last_packed_count)
        self.assertEqual(self.reading(incident[625], conveyor_counter), last_packed_count)
        self.assertEqual(self.reading(incident[665], conveyor_counter), last_packed_count)
        self.assertGreater(self.reading(incident[601], bag_rate), 0)
        self.assertEqual(self.reading(incident[665], bag_rate), 0)
        control = self.equipment(baseline[1081])
        actual = self.equipment(incident[1081])
        self.assertGreaterEqual(actual["SL-401"]["grades"]["A"] - control["SL-401"]["grades"]["A"], 4)
        bulk_feed = control["FD-502"]["outlet_tph"]
        self.assertGreater(bulk_feed, 0)
        self.assertAlmostEqual(actual["FD-502"]["outlet_tph"], bulk_feed, delta=0.01 * bulk_feed)
        self.compare(60, 5400, {5400}, events)

    def test_successive_faults_preserve_state_and_keep_bulk_route_supplied(self):
        schedule = (
            (600, "kiln_id_fan_trip", "CF-301.fan_drive.current_a", "CF-301.trip_feedback"),
            (1500, "cement_separator_a_trip", "SP-401A.separator_drive.current_a", "SP-401A.trip_feedback"),
            (2400, "bag_packer_jam", "PK-501.rotor_drive.current_a", "PK-501.fault_feedback"),
        )
        events = [{**event, "at_s": time} for time, name, _, _ in schedule for event in self.events(name)]
        checkpoints = {time + offset for time, _, _, _ in schedule for offset in (0, 1, 5)} | {2465}
        baseline, incident = self.compare(1, 2465, checkpoints, events)
        applied = [(event["at_s"], event["target"]) for frame in incident.values()
                   for event in frame["ground_truth"]["events"]]
        self.assertEqual(applied, [(event["at_s"], event["target"]) for event in events])
        for time, _, current, feedback in schedule:
            with self.subTest(time=time):
                self.assertFalse(self.reading(incident[time], feedback))
                before = self.reading(baseline[time + 1], current)
                self.assertGreater(before, 1)
                self.assertAlmostEqual(self.reading(incident[time], current), self.reading(baseline[time], current),
                                       delta=0.05 * before)
                self.assertLessEqual(self.reading(incident[time + 1], current), 1)
                self.assertTrue(self.reading(incident[time + 5], feedback))
                self.assertTrue(self.reading(incident[2465], feedback))
        self.assertTrue(self.reading(incident[1505], "CF-301.trip_feedback"))
        self.assertTrue(self.reading(incident[2405], "CF-301.trip_feedback"))
        self.assertTrue(self.reading(incident[2405], "SP-401A.trip_feedback"))
        self.assertLessEqual(self.equipment(incident[1501])["SP-401A"]["outlet_tph"], 0.1)
        self.assertEqual(self.reading(incident[2465], "PK-501.bags_per_min"), 0)

        baseline, incident = self.compare(60, 7200, {4800, 6000, 7200}, events)
        for time in (4800, 6000, 7200):
            with self.subTest(time=time):
                self.assertLessEqual(self.equipment(incident[time])["CM-401A"]["fresh_inlet_tph"], 0.1)
                self.assert_cement_mill_b_has_feed(baseline, incident, time)
        for time in (6000, 7200):
            self.assert_bulk_dispatch(baseline, incident, time)
