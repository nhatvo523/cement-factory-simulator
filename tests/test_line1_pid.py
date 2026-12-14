import json
import re
import unittest
from pathlib import Path
from unittest.mock import patch

from factory_sim import server


ROOT = Path(__file__).resolve().parents[1]
LINE_DEVICES = {"CR-101", "BC-101", "ST-101", "RC-101", "BN-101"}


class LineOnePidTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        html = (ROOT / "UI/Explorer.html").read_text(encoding="utf-8")
        data = html.split("const linePidSheets = {", 1)[1].split("const pidShapes =", 1)[0]
        cls.summary = re.search(r"^  Zone1:\{\n(.*?)^  \},", data, re.MULTILINE | re.DOTALL)[1]
        cls.sheets = dict(re.findall(
            r"^  (P0[1-4]):\{\n(.*?)^  \},", data, re.MULTILINE | re.DOTALL
        ))
        cls.raw_milling_sheets = dict(re.findall(
            r"^  '(Z01-L02-P0[1-4])':\{\n(.*?)^  \},", data, re.MULTILINE | re.DOTALL
        ))
        config = ROOT / "configs/operating_profiles/equipment_tags.json"
        cls.catalog = {tag["tag_id"]: tag for tag in json.loads(config.read_bytes())["tags"]}

    def section(self, sheet, name):
        return sheet.split(f"    {name}:[", 1)[1].split("\n    ],", 1)[0]

    def test_raw_milling_drilldowns_and_readings_resolve(self):
        devices = ("WF-201", "RM-201", "SP-201", "FN-201")
        self.assertEqual(len(self.raw_milling_sheets), len(devices))
        for index, device in enumerate(devices, 1):
            key = f"Z01-L02-P0{index}"
            with self.subTest(sheet=key):
                self.assertRegex(self.summary, rf"\['{device}',[^\n]+,'{key}'")
                sheet = self.raw_milling_sheets[key]
                tags = re.findall(r"(?:tag|companionTag):'([^']+)'", sheet)
                self.assertTrue(tags)
                self.assertTrue(all(tag.startswith(device + ".") for tag in tags))
                self.assertLessEqual(set(tags), self.catalog.keys())

    def test_live_instruments_resolve_and_only_related_elements_share_a_loop(self):
        self.assertEqual(set(self.sheets), {"P01", "P02", "P03", "P04"})
        codes = set()
        loops = {}
        for sheet_id, sheet in self.sheets.items():
            for code, fields in re.findall(r"\{code:'([^']+)',([^\n]*)", self.section(sheet, "points")):
                self.assertNotIn(code, codes)
                codes.add(code)
                loop = re.fullmatch(r"[A-Z]+-(\d{4})[AB]?", code).group(1)
                loops.setdefault(loop, []).append((sheet_id, code))
                tag_match = re.search(r"tag:'([^']+)'", fields)
                self.assertNotIn("hold:true", fields)
                self.assertIsNotNone(tag_match, code)
                self.assertIn(tag_match[1], self.catalog, code)
        shared = {
            "1013": {"TT-1013A", "TT-1013B"}, "1051": {"LT-1051", "LI-1051"},
            "1081": {"LT-1081", "LI-1081"},
        }
        self.assertEqual(
            {loop: {code for _, code in elements} for loop, elements in loops.items() if len(elements) > 1},
            shared,
        )
        self.assertTrue(all(len({sheet for sheet, _ in elements}) == 1 for elements in loops.values()))

    def test_line_equipment_and_off_page_connectors(self):
        represented = set()
        connections = {}
        for sheet_id, sheet in self.sheets.items():
            represented.update(re.findall(r"^      \['([^']+)'", self.section(sheet, "equipment"), re.MULTILINE))
            connectors = sheet.split("    connectors:[", 1)[1].split("\n", 1)[0]
            for key, destination in re.findall(r"\['(L1-\d+)'\s*,\s*'(P\d+)'", connectors):
                connections.setdefault(key, set()).add((sheet_id, destination))
        self.assertEqual({tag["device_id"] for tag in self.catalog.values()} & LINE_DEVICES,
                         represented & LINE_DEVICES)
        self.assertEqual(connections, {
            "L1-12": {("P01", "P02"), ("P02", "P01")},
            "L1-23": {("P02", "P03"), ("P03", "P02")},
            "L1-34": {("P03", "P04"), ("P04", "P03")},
        })

    def test_solid_interlocks_reference_trip_feedback_and_solver_reasons(self):
        expected = {
            "CR-101": {"motor_overcurrent", "low_oil_pressure", "motor_overtemperature", "bearing_overtemperature"},
            "BC-101": {"belt_misalignment"},
            "RC-101": {"reclaimer_overload", "reclaimer_travel_stall"},
        }
        found = {}
        for sheet in self.sheets.values():
            for device, reasons in re.findall(r"tag:'([\w-]+)\.trip_feedback',\s*reasons:\[([^]]+)\]", sheet):
                self.assertNotIn(device, found)
                self.assertIn(device + ".trip_feedback", self.catalog)
                found[device] = set(re.findall(r"'([^']+)'", reasons))
            routes = sheet.split("    routes:[", 1)[1].split("    connectors:", 1)[0]
            for route in re.findall(r"\['\w+','([^']+)'", routes):
                self.assertRegex(route, r"^[\d .MHV-]+$")
        self.assertEqual(found, expected)
        for device, reasons in found.items():
            path = "crusher.py" if device == "CR-101" else "bulk_components.py"
            source = (ROOT / "src/factory_sim" / path).read_text(encoding="utf-8")
            for reason in reasons:
                self.assertIn(f'"{reason}"', source)

    def test_capacity_metadata_uses_selected_plant(self):
        for filename, expected in (
            ("bulk_material_line.json", {"ST-101": 240, "BN-101": 40}),
            ("bulk_material_line_x120.json", {"ST-101": 288, "BN-101": 48}),
        ):
            with self.subTest(plant=filename), patch.object(server, "DEFAULT_PLANT_PATH", Path("configs/plants") / filename):
                handler = server.ExplorerHandler.__new__(server.ExplorerHandler)
                handler.path = "/api/pid/line-1"
                handler.send_json = lambda status, payload: self.assertEqual(
                    (status, payload["capacities_t"]), (200, expected)
                )
                handler.do_GET()

    def test_zone_summary_links_both_lines_without_hold_equipment(self):
        equipment = self.section(self.summary, "equipment")
        self.assertEqual(re.findall(r"^      \['([^']+)'", equipment, re.MULTILINE), [
            "CR-101", "CR-101-M1", "BC-101", "ST-101", "RC-101", "BN-101",
            "WF-201", "RM-201", "SP-201", "FN-201",
        ])
        links = dict(re.findall(r"^      \['([^']+)'.*,'(P0[1-4])',[^\]]+\]", equipment, re.MULTILINE))
        self.assertEqual(links, {
            "CR-101": "P01", "BC-101": "P02", "ST-101": "P03", "RC-101": "P04", "BN-101": "P04",
        })
        self.assertIn("['outlet','Z01-L02-P01'", self.sheets["P04"])
        expected = {
            "P01": ["CR-101", "CR-101-M1"], "P02": ["BC-101"],
            "P03": ["ST-101"], "P04": ["RC-101", "BN-101"],
        }
        for sheet_id, codes in expected.items():
            self.assertEqual(re.findall(
                r"^      \['([^']+)'", self.section(self.sheets[sheet_id], "equipment"), re.MULTILINE
            ), codes)

    def test_summary_reuses_live_measurements_and_protection(self):
        points = self.section(self.summary, "points")
        bindings = dict(re.findall(r"\{code:'([^']+)'[^\n]+\btag:'([^']+)'", points))
        self.assertEqual(bindings, {
            "ST-1012": "CR-101.rotor.speed_rpm", "WIT-1022": "BC-101.belt_scale.measured_flow_tph",
            "LI-1051": "ST-101.level_sensor.measured_level_fraction",
            "WIT-1062": "RC-101.reclaim_belt_scale.flow_tph", "LI-1081": "BN-101.level_sensor.measured_level_fraction",
            "WIT-2011": "WF-201.outlet_tph", "TT-2021": "RM-201.gas_outlet_temperature_c",
            "ST-2031": "SP-201.separator_drive.speed_rpm", "FIT-2041": "FN-201.airflow_m3_s",
        })
        for tag in [*bindings.values(), *re.findall(r"companionTag:'([^']+)'", points)]:
            self.assertIn(tag, self.catalog)
        self.assertNotIn("hold:true", points)
        routes = self.summary.split("    routes:[", 1)[1].split("    connectors:", 1)[0]
        for kind in ("material", "gas", "heat", "recycle"):
            self.assertIn(f"['{kind}',", routes)
        for route in re.findall(r"\['\w+','([^']+)'", routes):
            self.assertRegex(route, r"^[\d .MHV-]+$")
