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
        cls.summary = re.search(r"^  Summary:\{\n(.*?)^  \},", data, re.MULTILINE | re.DOTALL)[1]
        cls.sheets = dict(re.findall(
            r"^  (P0[1-4]):\{\n(.*?)^  \},", data, re.MULTILINE | re.DOTALL
        ))
        config = ROOT / "configs/operating_profiles/equipment_tags.json"
        cls.catalog = {tag["tag_id"]: tag for tag in json.loads(config.read_bytes())["tags"]}

    def section(self, sheet, name):
        return sheet.split(f"    {name}:[", 1)[1].split("\n    ],", 1)[0]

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
                if "hold:true" in fields:
                    self.assertIsNone(tag_match, code)
                else:
                    self.assertIsNotNone(tag_match, code)
                    self.assertIn(tag_match[1], self.catalog, code)
        shared = {
            "1013": {"TT-1013A", "TT-1013B"}, "1015": {"IT-1015", "II-1015", "JI-1015"},
            "1051": {"LT-1051", "LI-1051"}, "1061": {"IT-1061", "JI-1061"},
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
            capacity = re.search(r"capacity:\['([^']+)'", sheet)
            if capacity:
                represented.add(capacity[1])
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

    def test_summary_keeps_the_process_chain_linked_to_rev_a(self):
        equipment = self.section(self.summary, "equipment")
        self.assertEqual(re.findall(r"^      \['([^']+)'", equipment, re.MULTILINE), [
            "AF-101", "CR-101", "CR-101-M1", "BC-101", "SK-101", "ST-101", "RC-101", "BC-102", "BN-101"
        ])
        links = dict(re.findall(r"^      \['([^']+)'.*,'(P0[1-4])',[^\]]+\]", equipment, re.MULTILINE))
        self.assertEqual(links, {
            "AF-101": "P01", "CR-101": "P01", "CR-101-M1": "P01", "BC-101": "P02",
            "SK-101": "P03", "ST-101": "P03", "RC-101": "P04", "BC-102": "P04", "BN-101": "P04",
        })
        self.assertEqual(set(re.findall(
            r"^      \['([^']+)','[^']+',\d+,\d+,true,", equipment, re.MULTILINE
        )), {"AF-101", "SK-101", "BC-102"})

    def test_summary_reuses_live_measurements_and_protection(self):
        points = self.section(self.summary, "points")
        bindings = dict(re.findall(r"\{code:'([^']+)'[^\n]+\btag:'([^']+)'", points))
        self.assertEqual(bindings, {
            "II-1015": "CR-101.main_motor.current_a", "WIT-1022": "BC-101.belt_scale.measured_flow_tph",
            "LI-1051": "ST-101.level_sensor.measured_level_fraction",
            "WIT-1062": "RC-101.reclaim_belt_scale.flow_tph", "LI-1081": "BN-101.level_sensor.measured_level_fraction",
        })
        for tag in [*bindings.values(), *re.findall(r"companionTag:'([^']+)'", points)]:
            self.assertIn(tag, self.catalog)
        self.assertIn("companionTag:'CR-101.main_motor.power_kw',companionCode:'JI-1015'", points)
        self.assertEqual(set(re.findall(r"\{code:'([^']+)'[^\n]+hold:true", points)), {"SIC-1001", "LIC-1086"})
        self.assertEqual(dict(re.findall(r"\{code:'(I-[^']+)'[^\n]+\btag:'([^']+)'", self.summary)), {
            "I-1010": "CR-101.trip_feedback", "I-1020": "BC-101.trip_feedback", "I-1060": "RC-101.trip_feedback",
        })
        routes = self.summary.split("    routes:[", 1)[1].split("    connectors:", 1)[0]
        for route in re.findall(r"\['\w+','([^']+)'", routes):
            self.assertRegex(route, r"^[\d .MHV-]+$")
