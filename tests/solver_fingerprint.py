"""Separate regression surfaces for the material and thermal solver."""

import hashlib
import json
from math import isclose
from pathlib import Path
from zipfile import ZipFile


RELATIVE_TOLERANCE = 1e-9
ABSOLUTE_TOLERANCE = 1e-12
REFERENCE_PATH = Path(__file__).with_name("solver_reference.zip")


def release_stockpile_assets(assets):
    """Use the release initial stock for fixture replay without mutating the plant defaults."""
    stockpile = assets["stockpile"]
    return {**assets, "stockpile": {**stockpile, "parameters": {**stockpile["parameters"], "initial_t": 35}}}


MATERIAL_FIELDS = {
    "inlet_tph", "outlet_tph", "fresh_inlet_tph", "recycle_tph", "inventory_t", "grades",
    "evaporated_water_tph", "process_co2_tph", "operating_state", "trip_reason",
}
THERMAL_FIELDS = {
    "airflow_m3_s", "evaporation_limit_tph", "recovered_heat_kw", "gas_mode", "wet_meal",
    "bypass_position_fraction", "gas_pressure_factor", "recovered_drying_heat_kw", "clinker_residence_s",
}


def thermal_fields(values):
    result = {}
    for key, value in values.items():
        if key in THERMAL_FIELDS or key.endswith(("_temperature_c", "_internal_c", "_lime_pct", "_moisture_fraction")) or key in {
            "temperature_c", "draft_suction_pa", "differential_pressure_pa", "thermal_power_kw", "heat_fraction",
        }:
            result[key] = value
        elif key == "components":
            result[key] = {name: selected for name, group in value.items() if (selected := thermal_fields(group))}
    return result


def solver_series(frames):
    material, thermal = [], []
    for frame in frames:
        equipment = frame["equipment"]
        material.append({"time_s": frame["time_s"], "events": frame["events"], "balance": frame["balance"],
                         "equipment": {asset: {key: value for key, value in values.items() if key in MATERIAL_FIELDS}
                                       for asset, values in equipment.items()}})
        thermal.append({"time_s": frame["time_s"], "lab": frame.get("lab", {}),
                        "equipment": {asset: thermal_fields(values) for asset, values in equipment.items()}})
    return {"material": material, "thermal_quality": thermal}


def solver_fingerprints(frames):
    # Exact fingerprints still detect mutation of the same in-memory run.
    return {name: hashlib.sha256(json.dumps(rows, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
            for name, rows in solver_series(frames).items()}


def phase_a_series(frames):
    return [{key: frame[key] for key in ("time_s", "equipment", "balance", "events")} for frame in frames]


def reference_cases(group):
    with ZipFile(REFERENCE_PATH) as archive:
        return {Path(name).stem for name in archive.namelist() if name.startswith(group + "/")}


def assert_reference(scenario, actual, group="current"):
    with ZipFile(REFERENCE_PATH) as archive:
        with archive.open(f"{group}/{scenario}.json") as reference:
            expected = json.load(reference)
    assert_series_close(f"{group}/{scenario}", expected, actual)


def assert_series_close(scenario, expected, actual):
    first_exact = None
    worst_absolute = None
    worst_relative = None

    def compare(reference, value, path, exact=False):
        nonlocal first_exact, worst_absolute, worst_relative
        if type(reference) is not type(value):
            mismatch = f"{path}: expected {type(reference).__name__}, got {type(value).__name__}"
        elif isinstance(reference, dict):
            if reference.keys() == value.keys():
                for key, item in reference.items():
                    compare(item, value[key], f"{path}.{key}", exact or key == "events")
                return
            missing = sorted(reference.keys() - value.keys())
            extra = sorted(value.keys() - reference.keys())
            mismatch = f"{path}: missing fields {missing}, extra fields {extra}"
        elif isinstance(reference, list):
            if len(reference) == len(value):
                for index, (left, right) in enumerate(zip(reference, value, strict=True)):
                    compare(left, right, f"{path}[{index}]", exact)
                return
            mismatch = f"{path}: expected {len(reference)} entries, got {len(value)}"
        elif isinstance(reference, float) and not exact:
            if not isclose(reference, value, rel_tol=RELATIVE_TOLERANCE, abs_tol=ABSOLUTE_TOLERANCE):
                absolute = abs(reference - value)
                relative = absolute / max(abs(reference), abs(value))
                detail = f"{path}: expected {reference!r}, got {value!r}, abs={absolute:.6g}, rel={relative:.6g}"
                if worst_absolute is None or absolute > worst_absolute[0]:
                    worst_absolute = absolute, detail
                if worst_relative is None or relative > worst_relative[0]:
                    worst_relative = relative, detail
            return
        elif reference == value:
            return
        else:
            mismatch = f"{path}: expected {reference!r}, got {value!r}"
        if first_exact is None:
            first_exact = mismatch

    compare(expected, actual, "series")
    differences = []
    if first_exact:
        differences.append(f"exact mismatch at {first_exact}")
    if worst_absolute:
        differences.append(f"max absolute error outside tolerance at {worst_absolute[1]}")
        if worst_relative[1] != worst_absolute[1]:
            differences.append(f"max relative error outside tolerance at {worst_relative[1]}")
    if differences:
        raise AssertionError(f"{scenario}\n" + "\n".join(differences))
