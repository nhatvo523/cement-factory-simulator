"""Forward public Explorer snapshots through MQTT into TDengine."""

import json
from base64 import b64encode
from http.client import HTTPException
from math import isfinite
from os import getenv
from pathlib import Path
from queue import SimpleQueue
from re import fullmatch
from threading import Event, Thread
from time import monotonic, sleep, time_ns
from urllib.error import HTTPError
from urllib.request import Request, urlopen

import paho.mqtt.client as mqtt


LAYOUT = json.loads(Path(__file__).with_name("equipment-topics.json").read_text(encoding="utf-8"))
MACHINES = LAYOUT["machines"]
FACTORY = "/".join((LAYOUT["enterprise"], LAYOUT["site"], LAYOUT["factories"]["demo-01"]))
CLONE_FACTORY = "/".join((LAYOUT["enterprise"], LAYOUT["site"], LAYOUT["factories"]["demo-02"]))
TOPIC_FILTER = f"{FACTORY}/#"
CHANNELS = ("measurements", "alarms", "lab")
TOPICS = {device: "/".join((FACTORY, location["zone"], *([location["line"]] if location["line"] else []), device))
          for device, location in MACHINES.items()}
DEVICES = {topic: device for device, topic in TOPICS.items()}
NETWORK_ERRORS = (OSError, HTTPException, RuntimeError)


def equipment_table(device):
    return f"cement.{device.lower().replace('-', '_')}"


def alarm_table(device):
    zone, line, _ = archive_location(device)
    return f"cement.alarm_{zone.lower()}_{line.lower()}_{device.lower().replace('-', '_')}"


def archive_location(device):
    # Preserve the existing local Grafana archive table names and history.
    location = MACHINES[device]
    return location["zone"], location["line"] or "L00", location["process"] or "P01"


def create_schema():
    sql("CREATE DATABASE IF NOT EXISTS cement KEEP 30")
    sql("CREATE STABLE IF NOT EXISTS cement.alarms "
        "(ts TIMESTAMP, tag_id VARCHAR(160) COMPOSITE KEY, active BOOL, sim_time_s INT, "
        "session_id VARCHAR(32)) TAGS (zone_id VARCHAR(8), line_id VARCHAR(8), "
        "process_id VARCHAR(16), device_id VARCHAR(24))")
    for zone, line in sorted({archive_location(device)[:2] for device in MACHINES}):
        stable = f"cement.{zone.lower()}_{line.lower()}"
        sql(f"CREATE STABLE IF NOT EXISTS {stable} "
            "(ts TIMESTAMP, tag_id VARCHAR(160) COMPOSITE KEY, reading DOUBLE, "
            "sim_time_s INT, session_id VARCHAR(32), channel VARCHAR(16), "
            "reading_text VARCHAR(128), sampled_at_s INT, reported_at_s INT) "
            "TAGS (device_id VARCHAR(24), process_id VARCHAR(16))")
        fields = {row[0] for row in sql(f"DESCRIBE {stable}")}
        for field, kind in (("reading_text", "VARCHAR(128)"), ("sampled_at_s", "INT"), ("reported_at_s", "INT")):
            if field not in fields:
                sql(f"ALTER STABLE {stable} ADD COLUMN {field} {kind}")
    for device, topic in TOPICS.items():
        zone, line, process = archive_location(device)
        sql(f"CREATE TABLE IF NOT EXISTS {equipment_table(device)} "
            f"USING cement.{zone.lower()}_{line.lower()} TAGS ('{device}','{process}')")
        sql(f"CREATE TABLE IF NOT EXISTS {alarm_table(device)} "
            f"USING cement.alarms TAGS ('{zone}','{line}','{process}','{device}')")


def sql(statement):
    authorization = b64encode(b"root:taosdata").decode("ascii")
    request = Request("http://tdengine:6041/rest/sql", statement.encode("utf-8"),
                      {"Authorization": f"Basic {authorization}"})
    with urlopen(request, timeout=5) as response:
        result = json.load(response)
    if result["code"] != 0:
        raise RuntimeError(result.get("desc", str(result["code"])))
    return result.get("data") or []


def equipment_messages(frame, captured_ms, prefix=FACTORY):
    for device, topic in TOPICS.items():
        signals = {channel: {tag.removeprefix(device + "."): value
                             for tag, value in frame[channel][device].items()}
                   for channel in CHANNELS if device in frame.get(channel, {})}
        if signals:
            yield prefix + topic[len(FACTORY):], {"session": frame["session"], "time_s": frame["time_s"],
                          "session_started_ms": frame["session_started_ms"],
                          "captured_ms": captured_ms, **signals}


def store(device, sample, alarm_states, lab_seen):
    timestamp = int(sample["captured_ms"])
    sim_time = int(sample["time_s"])
    session = sample["session"]
    if not fullmatch(r"[0-9a-f]{32}", session):
        raise ValueError("Invalid session identifier")

    def device_tags(channel):
        return {f"{device}.{tag}": value for tag, value in sample.get(channel, {}).items()
                if fullmatch(r"[A-Za-z0-9_.-]{1,160}", tag)}

    rows = []
    measurements = device_tags("measurements")
    for tag, value in measurements.items():
        number = "NULL"
        label = "NULL"
        if isinstance(value, (int, float)) and isfinite(value):
            number = repr(float(value))
        if isinstance(value, str):
            label = "'" + value.replace("\\", "\\\\").replace("'", "\\'") + "'"
            if value in ("GOOD", "BAD"):
                number = str(int(value == "GOOD"))
        rows.append(f"({timestamp},'{tag}',{number},{sim_time},'{session}','measurements',{label},NULL,NULL)")

    recorded = {}
    for tag, reports in device_tags("lab").items():
        for report in reports:
            taken = int(report["sampled_at_s"])
            reported = int(report["reported_at_s"])
            if taken <= lab_seen.get(tag, -1):
                continue
            value = float(report["value"])
            if not isfinite(value):
                continue
            lab_ts = int(sample["session_started_ms"]) + 1000 * reported
            rows.append(f"({lab_ts},'{tag}',{value!r},{reported},'{session}','lab',NULL,{taken},{reported})")
            recorded[tag] = max(taken, recorded.get(tag, -1))
    if rows:
        sql(f"INSERT INTO {equipment_table(device)} "
            "(ts,tag_id,reading,sim_time_s,session_id,channel,reading_text,sampled_at_s,reported_at_s) VALUES "
            + " ".join(rows))
    lab_seen.update(recorded)

    alarms = device_tags("alarms")
    trip_tag = f"{device}.trip_feedback"
    if trip_tag in measurements:
        alarms[trip_tag] = measurements[trip_tag]
    if not alarms:
        return
    if device not in alarm_states:
        # Compare against the last recorded state across resets and bridge restarts.
        previous = sql(f"SELECT tag_id,LAST_ROW(active) FROM {alarm_table(device)} GROUP BY tag_id")
        alarm_states[device] = dict(previous)
    previous = alarm_states[device]
    changes = {tag: value for tag, value in alarms.items()
               if type(value) is bool and value != previous.get(tag, False)}
    if changes:
        rows = [f"({timestamp},'{tag}',{str(value).upper()},{sim_time},'{session}')"
                for tag, value in changes.items()]
        sql(f"INSERT INTO {alarm_table(device)} VALUES " + " ".join(rows))
        previous.update(changes)


def archive_messages(client, messages):
    stored_session = None
    alarm_states = {}
    lab_seen = {}
    while True:
        message = messages.get()
        while True:
            try:
                if device := DEVICES.get(message.topic):
                    payload = json.loads(message.payload)
                    if payload["session"] != stored_session:
                        stored_session = payload["session"]
                        alarm_states.clear()
                        lab_seen.clear()
                    store(device, payload, alarm_states, lab_seen)
                client.ack(message.mid, message.qos)
                break
            except (KeyError, TypeError, ValueError, AttributeError) as error:
                print(f"Invalid MQTT payload on {message.topic}: {error}")
                client.ack(message.mid, message.qos)
                break
            except NETWORK_ERRORS as error:
                print(f"TDengine write: {error}")
                sleep(3)


def publish_snapshots(client, subscribed, explorer, prefix):
    last_error = None
    while True:
        subscribed.wait()
        started = monotonic()
        try:
            with urlopen(f"{explorer}/api/live-telemetry?advance=1", timeout=5) as response:
                sample = json.load(response)
            for topic, payload in equipment_messages(sample, time_ns() // 1_000_000, prefix):
                result = client.publish(topic, json.dumps(payload), qos=1)
                if result.rc != mqtt.MQTT_ERR_SUCCESS:
                    print(f"MQTT publish {topic}: {mqtt.error_string(result.rc)}")
            last_error = None
        except HTTPError as error:
            if error.code != 404:
                print(f"Explorer telemetry ({prefix}): {error}")
        except NETWORK_ERRORS as error:
            if str(error) != last_error:
                last_error = str(error)
                print(f"Explorer telemetry ({prefix}): {error}")

        sleep(max(0, 1 - (monotonic() - started)))


def main():
    if getenv("MQTT_PUBLISH_ONLY") == "1":
        connected = Event()
        client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
        client.on_connect = lambda _client, _data, _flags, reason, _props: (
            connected.set() if not reason.is_failure else None
        )
        client.on_disconnect = lambda *_: connected.clear()
        client.connect_async(getenv("MQTT_HOST", "mosquitto"), 1883)
        client.loop_start()
        try:
            publish_snapshots(
                client, connected, getenv("TELEMETRY_EXPLORER_URL", "http://demo:8000"),
                getenv("TELEMETRY_TOPIC_PREFIX", FACTORY),
            )
        finally:
            client.loop_stop()
        return

    while True:
        try:
            create_schema()
            break
        except NETWORK_ERRORS as error:
            print(f"Waiting for TDengine: {error}")
            sleep(3)

    messages = SimpleQueue()
    subscribed = Event()
    client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2, manual_ack=True)
    client.on_connect = lambda connection, *_: connection.subscribe(TOPIC_FILTER, qos=1)
    client.on_disconnect = lambda *_: subscribed.clear()
    client.on_subscribe = lambda _client, _data, _mid, codes, _properties: (
        subscribed.set() if all(not code.is_failure for code in codes) else None
    )
    client.on_message = lambda _client, _data, message: messages.put(message)
    client.connect_async("mosquitto", 1883)
    client.loop_start()
    Thread(target=archive_messages, args=(client, messages), daemon=True).start()
    if clone_url := getenv("CLONE_EXPLORER_URL"):
        Thread(target=publish_snapshots, args=(client, subscribed, clone_url, CLONE_FACTORY), daemon=True).start()
    publish_snapshots(client, subscribed, "http://demo:8000", FACTORY)


if __name__ == "__main__":
    main()
