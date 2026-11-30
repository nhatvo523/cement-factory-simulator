"""Generate regression reference series using the solver on PYTHONPATH."""

import argparse
import json
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

from factory_sim.core.config import load_plant, load_scenario
from factory_sim.core.engine import simulate
from factory_sim.server import AVAILABLE_SCENARIOS, CONFIGS, SCENARIOS
from solver_fingerprint import phase_a_series, release_stockpile_assets, solver_series


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    plant, assets = load_plant(CONFIGS / "model_types", CONFIGS / "plants/bulk_material_line.json")
    assets = release_stockpile_assets(assets)
    phase_a = {**plant, "thermal_coupling": {**plant["thermal_coupling"], "enabled": False}}
    with ZipFile(args.output, "w") as archive:
        for group, configuration, cases, project in (
            ("current", plant, AVAILABLE_SCENARIOS, solver_series),
            ("phase_a", phase_a, SCENARIOS, phase_a_series),
        ):
            for name in sorted(cases):
                scenario = load_scenario(CONFIGS / "scenarios" / f"{name}.json", assets)
                series = project(simulate(configuration, assets, scenario))
                payload = json.dumps(series, sort_keys=True, separators=(",", ":"), allow_nan=False)
                member = ZipInfo(f"{group}/{name}.json")
                archive.writestr(member, payload, compress_type=ZIP_DEFLATED, compresslevel=9)


if __name__ == "__main__":
    main()
