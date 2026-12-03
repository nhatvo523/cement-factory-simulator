"""Load reproducible V1.3 evidence into the separate TDengine database.

Run with Python 3.13 from the repository and the Compose telemetry profile
running. --dashboards regenerates the provisioned Grafana JSON without Docker.
--summary writes the run digest and row counts to a JSON file.
--events-only loads just the chart annotations into an existing evidence database.
"""

import argparse
import hashlib
import json
import subprocess
import sys
from datetime import UTC, datetime, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATABASE = "cement_v13_evidence"
EPOCH = datetime(2026, 1, 1, tzinfo=UTC)
DS = {"type": "tdengine-datasource", "uid": "cement-tdengine"}

# The keys and step sizes match tests/test_cross_zone_acceptance.py.
RUNS = {
    "cf301_fast": ("kiln_id_fan_trip", 1, 1081),
    "cf301_long": ("kiln_id_fan_trip", 60, 7200),
    "sp401a": ("cement_separator_a_efficiency_loss", 60, 5400),
    "pk501_fast": ("bag_packer_jam", 1, 1081),
    "pk501_long": ("bag_packer_jam", 60, 5400),
}

INTERNAL = {
    "SL-302.clinker_inventory_t": ("clinker_silo", "inventory_t"),
    "CM-401A.fresh_feed_tph": ("CM-401A", "fresh_inlet_tph"),
    "CM-401B.fresh_feed_tph": ("CM-401B", "fresh_inlet_tph"),
    "SP-502.actual_dispatch_tph": ("SP-502", "outlet_tph"),
    "SP-401A.recycle_tph": ("SP-401A", "recycle_tph"),
    "SP-401A.product_tph": ("SP-401A", "outlet_tph"),
}

# Each panel shares a unit and overlays the control and incident.
FIGURES = (
    ("7.1-1", "CF-301 · Phản ứng nhanh", "cf301_fast", 540, 1081, (
        ("Dòng quạt", "A", "CF-301.fan_drive.current_a"),
        ("Áp suất cửa hút", "Pa", "CF-301.draft_gauge_pa"),
        ("Phản hồi dừng do bảo vệ", "0/1", "CF-301.trip_feedback"),
        ("Nhiệt khí tầng cyclone trên cùng", "°C", "PH-301.cyclone_1.gas_temperature_c"),
        ("Liệu mới vào nghiền", "t/h", "RM-201.fresh_inlet_tph"),
    )),
    ("7.1-2", "CF-301 · Tồn clinker và xuất rời", "cf301_long", 540, 7200, (
        ("Mức silo clinker và ô xi măng B", "%", "SL-302.level_sensor.measured_level_fraction",
         "SL-401.cell_B.measured_level_fraction"),
        ("Lưu lượng cân cấp tuyến rời", "t/h", "FD-502.outlet_tph"),
        ("Tồn clinker", "t", "SL-302.clinker_inventory_t"),
        ("Cấp mới hai nghiền và xuất rời", "t/h", "CM-401A.fresh_feed_tph", "CM-401B.fresh_feed_tph",
         "SP-502.actual_dispatch_tph"),
    )),
    ("7.2-1", "SP-401A · Tải phân ly, nghiền và hồi lưu", "sp401a", 540, 1200, (
        ("Dòng phân ly", "A", "SP-401A.separator_drive.current_a"),
        ("Chênh áp phân ly", "Pa", "SP-401A.separator.differential_pressure_pa"),
        ("RUN / TRIP", "0/1", "SP-401A.run_feedback", "SP-401A.trip_feedback"),
        ("Dòng máy nghiền", "A", "CM-401A.drive.current_a"),
        ("Công suất máy nghiền", "kW", "CM-401A.drive.power_kw"),
        ("Hồi lưu và thành phẩm A", "t/h", "SP-401A.recycle_tph", "SP-401A.product_tph"),
    )),
    ("7.2-2", "SP-401A · Kết quả lab Blaine", "sp401a", 540, 1800, (
        ("Mẫu tại 1.200 s · kết quả tại 1.500 s", "m²/kg", "SP-401A.lab.blaine_m2_kg"),
    )),
    ("7.3-1", "PK-501 · Đếm bao và cấp tuyến rời", "pk501_fast", 540, 1081, (
        ("Bit lỗi máy đóng bao", "0/1", "PK-501.fault_feedback"),
        ("Dòng truyền động máy đóng bao", "A", "PK-501.rotor_drive.current_a"),
        ("Bộ đếm máy đóng bao và băng tải", "bao", "PK-501.bags_count", "BC-501.discharge.bags_count"),
        ("Tốc độ đóng bao", "bao/phút", "PK-501.bags_per_min"),
        ("Mức ô xi măng A", "%", "SL-401.cell_A.measured_level_fraction"),
        ("Lưu lượng cân cấp tuyến rời", "t/h", "FD-502.outlet_tph"),
    )),
)
PHASES = ("baseline", "incident")


def run_signals(run):
    return dict.fromkeys(
        (signal, unit) for _, _, case, _, _, panels in FIGURES if case == run
        for _, unit, *signals in panels for signal in signals
    )


def values(frame, signal):
    if signal in INTERNAL:
        device, field = INTERNAL[signal]
        yield "ground_truth", frame["ground_truth"]["equipment"][device][field], None, None
        return
    device = signal.split(".", 1)[0]
    if ".lab." in signal:
        for sample in frame.get("lab", {}).get(device, {}).get(signal, []):
            yield "lab", sample["value"], sample["sampled_at_s"], sample["reported_at_s"]
    else:
        value = frame["measurements"][device][signal]
        yield "measurements", value, None, None


def collect():
    sys.path.insert(0, str(ROOT / "src"))
    from factory_sim.core.config import load_plant, load_scenario
    from factory_sim.core.engine import simulate
    from factory_sim.core.telemetry import load_tag_config, public_frames

    configs = ROOT / "configs"
    plant, assets = load_plant(configs / "model_types", configs / "plants/bulk_material_line.json")
    catalog = load_tag_config(configs / "model_types", assets, plant)["tags"]
    baseline = load_scenario(configs / "scenarios/baseline.json", assets)
    rows = []
    for run, (case, step, duration) in RUNS.items():
        events = load_scenario(configs / "scenarios" / f"{case}.json", assets)["events"]
        signals = run_signals("pk501_fast" if run == "pk501_long" else run)
        for phase in PHASES:
            run_id = f"{run}_{phase}"
            scenario = {**baseline, "duration_s": duration, "events": events if phase == "incident" else []}
            run_plant = {**plant, "step_s": step}
            frames = public_frames(simulate(run_plant, assets, scenario), catalog, run_plant, assets,
                                   ground_truth=True)
            for frame in frames:
                sec = frame["time_s"]
                timestamp = int(EPOCH.timestamp()) * 1000 + sec * 1000
                for signal, unit in signals:
                    for source, value, sampled, reported in values(frame, signal):
                        rows.append((timestamp, f"{run_id}/{signal}", run_id, case, phase, step, sec,
                                     signal, source, unit, float(value), sampled, reported))
    return rows


def store(rows, *, events_only=False):
    # Run against the configured REST connection inside the telemetry container.
    # Repeat loads overwrite only matching evidence keys in this dedicated DB.
    worker = """
import hashlib, json, sys
from itertools import islice
from bridge import sql

database = "cement_v13_evidence"
table = database + ".samples"
events = database + ".events"
sql(f"CREATE DATABASE IF NOT EXISTS {database} KEEP 36500")
sql(f"CREATE TABLE IF NOT EXISTS {events} (ts TIMESTAMP, run_id VARCHAR(80) COMPOSITE KEY, "
    "sim_time_s INT, annotation_text NCHAR(160))")
sql(f"CREATE TABLE IF NOT EXISTS {table} (ts TIMESTAMP, series_id VARCHAR(220) COMPOSITE KEY, "
    "run_id VARCHAR(80), case_name VARCHAR(80), phase VARCHAR(16), step_s INT, sim_time_s INT, "
    "signal VARCHAR(160), source VARCHAR(24), unit NCHAR(16), reading DOUBLE, "
    "sampled_at_s INT, reported_at_s INT)")

def literal(item):
    if item is None:
        return "NULL"
    if isinstance(item, str):
        return "'" + item.replace("'", "''") + "'"
    return repr(item)

options = json.loads(sys.stdin.readline())
markers = ["(" + ",".join(map(literal, row)) + ")" for row in options["events"]]
sql(f"INSERT INTO {events} VALUES " + " ".join(markers))
if options["events_only"]:
    print(json.dumps({"events": sql(f"SELECT run_id, sim_time_s FROM {events} ORDER BY run_id")}))
    sys.exit()

while batch := list(islice(sys.stdin, 400)):
    tuples = ["(" + ",".join(map(literal, json.loads(line))) + ")" for line in batch]
    sql(f"INSERT INTO {table} VALUES " + " ".join(tuples))

digest = hashlib.sha256()
counts = sql(f"SELECT run_id, COUNT(*) FROM {table} GROUP BY run_id ORDER BY run_id")
for run_id, total in counts:
    for offset in range(0, total, 1000):
        page = sql(f"SELECT * FROM {table} WHERE run_id='{run_id}' "
                   f"ORDER BY ts,series_id LIMIT 1000 OFFSET {offset}")
        digest.update(json.dumps(page, separators=(",", ":")).encode())
print(json.dumps({"database_rows": sum(total for _, total in counts),
                  "database_sha256": digest.hexdigest(), "counts": counts}))
"""
    marker = int(EPOCH.timestamp() + 600) * 1000
    events = [(marker, f"{run}_incident", 600, "Chèn lỗi tại t = 600 s (00:10:00 UTC)") for run in RUNS]
    header = json.dumps({"events": events, "events_only": events_only}) + "\n"
    result = subprocess.run(
        ["docker", "compose", "exec", "-T", "telemetry", "python", "-c",
         "import sys; sys.path.insert(0, '/app')\n" + worker],
        cwd=ROOT, input=header + "".join(json.dumps(row, separators=(",", ":")) + "\n" for row in rows),
        text=True, encoding="utf-8", capture_output=True,
    )
    if result.returncode:
        raise RuntimeError(result.stderr.strip())
    return json.loads(result.stdout)


def iso(seconds):
    return (EPOCH + timedelta(seconds=seconds)).isoformat()


def dashboard(number, title, run, start, stop, groups):
    panels = []
    columns = min(len(groups), 3 if len(groups) > 4 else 2)
    event_filter = f"run_id='{run}_incident' AND ts >= $from AND ts <= $to"
    event_table = f"{DATABASE}.events"
    marker = "Chèn lỗi · 600 s"
    for index, (name, unit, *signals) in enumerate(groups):
        targets, overrides = [], []
        for signal_index, signal in enumerate(signals):
            for phase in PHASES:
                legend = f"{signal} · {'baseline' if phase == 'baseline' else 'sự cố'}"
                targets.append({
                    "refId": chr(ord("A") + len(targets)), "datasource": DS,
                    "queryType": "SQL", "formatType": "Time series",
                    "sql": f"""SELECT ts, reading AS `{legend}` FROM {DATABASE}.samples
WHERE run_id='{run}_{phase}' AND signal='{signal}' AND ts >= $from AND ts <= $to ORDER BY ts""",
                })
                colors = [("#2761a7", "#b84116"), ("#168071", "#a34891"), ("#4e5b74", "#a26a0a")]
                properties = [
                    {"id": "color", "value": {"mode": "fixed", "fixedColor": colors[signal_index][phase == "incident"]}},
                    {"id": "custom.lineStyle",
                     "value": {"fill": "dash", "dash": [7, 4]} if phase == "baseline" else {"fill": "solid"}},
                ]
                if unit == "m²/kg":
                    # Keep both points visible when the paired lab readings coincide.
                    properties.append({"id": "custom.pointSize", "value": 15 if phase == "baseline" else 8})
                overrides.append({
                    "matcher": {"id": "byName", "options": legend},
                    "properties": properties,
                })
        # The installed TDengine plugin returns legacy series. Draw the same
        # event on an independent scale so the marker remains visible even
        # when Grafana does not map the annotation response into its data layer.
        targets.append({
            "refId": "Event", "datasource": DS, "queryType": "SQL", "formatType": "Time series",
            "sql": f"SELECT * FROM (SELECT ts AS event_time, 0 AS `{marker}` "
                   f"FROM {event_table} WHERE {event_filter} UNION ALL "
                   f"SELECT ts + 1a AS event_time, 1 AS `{marker}` "
                   f"FROM {event_table} WHERE {event_filter}) ORDER BY event_time",
        })
        overrides.append({
            "matcher": {"id": "byName", "options": marker},
            "properties": [
                {"id": "color", "value": {"mode": "fixed", "fixedColor": "#a92336"}},
                {"id": "unit", "value": "suffix: event"},
                {"id": "min", "value": 0}, {"id": "max", "value": 1},
                {"id": "custom.axisPlacement", "value": "hidden"},
                {"id": "custom.lineWidth", "value": 2},
                {"id": "custom.lineInterpolation", "value": "linear"},
                {"id": "custom.showPoints", "value": "never"},
                {"id": "custom.lineStyle", "value": {"fill": "dash", "dash": [5, 4]}},
                {"id": "custom.hideFrom", "value": {"legend": True, "tooltip": True, "viz": False}},
            ],
        })
        internal = any(signal in INTERNAL for signal in signals)
        panels.append({
            "id": index + 1, "type": "timeseries", "datasource": DS,
            "title": ("Nội bộ solver, không phải tag SCADA · " if internal else "") + f"{name} ({unit})",
            "gridPos": {"x": (index % columns) * (24 // columns), "y": 9 * (index // columns),
                        "w": 24 // columns, "h": 18 if columns == 1 else 9},
            "targets": targets,
            "options": {"legend": {"showLegend": True, "displayMode": "list", "placement": "bottom"}},
            "fieldConfig": {"defaults": {
                "unit": f"suffix:{unit}" if unit != "0/1" else "none",
                "custom": {"lineWidth": 0 if unit == "m²/kg" else 2,
                           "lineInterpolation": "stepAfter" if unit == "0/1" else "linear",
                           "showPoints": "always" if unit == "m²/kg" else "never", "pointSize": 9},
            }, "overrides": overrides},
        })
    step = RUNS[run][1]
    return {
        "uid": f"cement-v13-{number.replace('.', '-')}", "title": f"Hình {number} · {title}",
        "description": f"UTC 01/01/2026 00:00:00 = t 0 s. Chèn lỗi t = 600 s. Bước {step} s.",
        "timezone": "utc", "schemaVersion": 41, "tags": ["report-v13", "evidence"],
        "time": {"from": iso(start), "to": iso(stop)}, "panels": panels,
        "annotations": {"list": [{
            "datasource": DS, "enable": True, "hide": True, "iconColor": "#a92336",
            "name": "Mốc chèn lỗi",
            "mappings": {"text": {"source": "text", "value": "Chèn lỗi tại t = 600 s (00:10:00 UTC)"}},
            "target": {
                "refId": "annotation_query", "datasource": DS, "queryType": "SQL", "formatType": "Time series",
                "sql": f"SELECT ts, sim_time_s FROM {event_table} WHERE {event_filter}",
            },
        }]},
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dashboards", action="store_true")
    parser.add_argument("--summary", type=Path)
    parser.add_argument("--events-only", action="store_true", help="Load only the 600 s annotations into TDengine.")
    args = parser.parse_args()
    if args.dashboards:
        for figure in FIGURES:
            model = dashboard(*figure)
            (ROOT / "docker/telemetry/dashboards" / f"{model['uid']}.json").write_text(
                json.dumps(model, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
            )
        return
    if args.events_only:
        print(json.dumps(store((), events_only=True)))
        return
    rows = collect()
    report = store(rows)
    if report["database_rows"] != len(rows):
        raise RuntimeError(f"Evidence database has {report['database_rows']} rows, expected {len(rows)}")
    report["source_sha256"] = hashlib.sha256(json.dumps(rows, separators=(",", ":")).encode()).hexdigest()
    report["epoch"] = EPOCH.isoformat()
    if args.summary:
        args.summary.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report))


if __name__ == "__main__":
    main()
