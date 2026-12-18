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
        data = html.split("const linePidSheets = {", 1)[1].split("\n};", 1)[0]
        cls.sheet_ids = re.findall(r"^  '([^']+)':\{", data, re.MULTILINE)
        cls.line = re.search(r"^  'Z01-L01':\{\n(.*?)^  \},", data, re.MULTILINE | re.DOTALL)[1]
        config = ROOT / "configs/operating_profiles/equipment_tags.json"
        cls.catalog = {tag["tag_id"]: tag for tag in json.loads(config.read_bytes())["tags"]}

    def section(self, sheet, name):
        return sheet.split(f"    {name}:[", 1)[1].split("\n    ],", 1)[0]

    def test_registered_pid_sheets_are_keyed_by_zone_and_line(self):
        self.assertEqual(self.sheet_ids, ["Z01-L01", "Z01-L02", "Z02-L01", "Z03-L01", "Z04-L01", "Z04-L02"])

    def test_bulk_loading_sheet_instruments_layout_and_boundary(self):
        html = (ROOT / "UI/Explorer.html").read_text(encoding="utf-8")
        data = html.split("const linePidSheets = {", 1)[1].split("\n};", 1)[0]
        bulk = re.search(r"^  'Z04-L02':\{\n(.*?)^  \},", data, re.MULTILINE | re.DOTALL)[1]
        points = self.section(bulk, "points")
        bindings = re.findall(r"\{code:'([^']+)'[^\n]+\btag:'([^']+)'", points)
        self.assertEqual(bindings, [
            ("LI-5061", "SL-401.cell_B.measured_level_fraction"),
            ("FI-5071", "FD-502.outlet_tph"),
            ("SI-5072", "FD-502.feeder_drive.speed_m_s"),
            ("WI-5091", "WS-502.truck_net_t"),
        ])
        for _, tag in bindings:
            self.assertIn(tag, self.catalog)
        equipment = self.section(bulk, "equipment")
        symbols = re.findall(r"^      \['([^']+)','([^']+)'", equipment, re.MULTILINE)
        self.assertEqual(symbols, [
            ("FD-502", "beltWeighFeeder"), ("FD-502-M1", "electricMotor"),
            ("SP-502", "bulkLoadingSpout"), ("WS-502", "truckScale"),
        ])
        routes = self.section(bulk, "routes")
        self.assertIn("['material','M731.85 221.6V317',true]", routes)
        self.assertIn("['boundary','M809.4 350H980',true]", routes)

    def test_line_instruments_use_catalog_and_levels_are_already_percent(self):
        points = self.section(self.line, "points")
        bindings = re.findall(r"\{code:'([^']+)'[^\n]+\btag:'([^']+)'", points)
        self.assertEqual(len({code for code, _ in bindings}), len(bindings))
        self.assertNotIn("hold:true", points)
        for code, tag in bindings:
            with self.subTest(instrument=code):
                self.assertIn(tag, self.catalog)
                self.assertIn(self.catalog[tag]["device_id"], LINE_DEVICES)
        for device in ("ST-101", "BN-101"):
            tag_id = device + ".level_sensor.measured_level_fraction"
            self.assertIn(tag_id, {tag for _, tag in bindings})
            self.assertEqual(self.catalog[tag_id]["unit"], "%")
            self.assertEqual(self.catalog[tag_id]["source"]["transform"], "percent")
            self.assertIn(f"['{device}',", self.line.split("capacityLabels:", 1)[1].split("\n", 1)[0])

    def test_single_line_sheet_material_path_and_connectors(self):
        equipment = self.section(self.line, "equipment")
        symbols = re.findall(r"^      \['([^']+)','([^']+)'", equipment, re.MULTILINE)
        self.assertEqual(symbols, [
            ("CR-101", "rotorCrusher"), ("CR-101-M1", "electricMotor"),
            ("BC-101", "beltConveyor"), ("BC-101-M1", "electricMotor"),
            ("ST-101", "stockpile"), ("RC-101", "bridgeScraper"), ("BN-101", "bufferBin"),
        ])
        routes = self.line.split("    routes:[", 1)[1].split("    connectors:", 1)[0]
        self.assertEqual(len(re.findall(r"\['material','[^']+',true\]", routes)), 6)
        for route in re.findall(r"\['\w+','([^']+)'", routes):
            self.assertRegex(route, r"^[\d .MHV-]+$")
        self.assertIn("['outlet',1158,459,'Đến WF-201|Z01–L02'", self.line)
        self.assertNotIn("L1-12", self.line)
        self.assertNotIn("L1-23", self.line)
        self.assertNotIn("L1-34", self.line)

    def test_capacity_metadata_uses_selected_plant(self):
        for filename, path, expected in (
            ("bulk_material_line.json", "/api/pid/line-1", {"ST-101": 240, "BN-101": 40}),
            ("bulk_material_line_x120.json", "/api/pid/line-1", {"ST-101": 288, "BN-101": 48}),
            ("bulk_material_line.json", "/api/pid/Z02-L01", {"SL-301": 55, "SL-302": 450}),
            ("bulk_material_line_x120.json", "/api/pid/Z02-L01", {"SL-301": 66, "SL-302": 540}),
        ):
            with self.subTest(plant=filename, endpoint=path), patch.object(server, "DEFAULT_PLANT_PATH", Path("configs/plants") / filename):
                handler = server.ExplorerHandler.__new__(server.ExplorerHandler)
                handler.path = path
                handler.send_json = lambda status, payload: self.assertEqual(
                    (status, payload["capacities_t"]), (200, expected)
                )
                handler.do_GET()
