"""Expose the public MQTT telemetry as read-only OPC UA variables."""

import asyncio
import json
import logging
from collections import defaultdict
from datetime import UTC, datetime
from math import isfinite
from os import getenv
from pathlib import Path
from urllib.error import HTTPError
from urllib.request import urlopen

import paho.mqtt.client as mqtt
from asyncua import Server, ua


NAMESPACE = "urn:cement-factory-sim:telemetry"
CLONE_NAMESPACE = "urn:cement-factory-sim:telemetry:factory-02"
STALE_AFTER_S = 10
# Automatic lab profiles report every 600 simulation seconds; allow two minutes of grace.
LAB_MAX_AGE_S = 600 + 120
DEFAULTS = {ua.VariantType.Boolean: False, ua.VariantType.String: "", ua.VariantType.Double: 0.0}


def variant_type(tag):
    limits = tag.get("range") or []
    if limits and all(type(value) is bool for value in limits):
        return ua.VariantType.Boolean
    if limits and all(isinstance(value, str) for value in limits):
        return ua.VariantType.String
    return ua.VariantType.Double


async def write_sample(node, value, kind, timestamp=None, status=ua.StatusCodes.Good):
    numeric = kind == ua.VariantType.Double and type(value) in (int, float) and isfinite(value)
    valid = (numeric or kind == ua.VariantType.Boolean and type(value) is bool
             or kind == ua.VariantType.String and isinstance(value, str))
    if numeric:
        value = float(value)
    if not valid:
        value = DEFAULTS[kind]
        status = ua.StatusCodes.BadWaitingForInitialData
    await node.write_value(ua.DataValue(ua.Variant(value, kind), ua.StatusCode(status), timestamp))


async def build_nodes(server, topics, catalog, prefix=None, namespace_uri=NAMESPACE, objects=None):
    namespace = await server.register_namespace(namespace_uri)
    if objects is None:
        objects = {"": server.nodes.objects}
    if prefix is None:
        prefix = "/".join((topics["enterprise"], topics["site"], topics["factories"]["demo-01"]))
    equipment = {}
    tags = defaultdict(list)
    for tag in catalog["tags"]:
        if tag.get("visible"):
            tags[tag["device_id"]].append(tag)
    for device, location in topics["machines"].items():
        topic = "/".join((prefix, location["zone"], *([location["line"]] if location["line"] else []), device))
        parent = ""
        for name in topic.split("/"):
            branch = f"{parent}/{name}" if parent else name
            if branch not in objects:
                objects[branch] = await objects[parent].add_object(
                    ua.NodeId(branch, namespace), ua.QualifiedName(name, namespace)
                )
            parent = branch
        variables = {}
        for tag in tags[device]:
            tag_id = tag["tag_id"]
            kind = variant_type(tag)
            channel = {"alarm": "alarms", "lab": "lab"}.get(tag.get("channel"), "measurements")
            node = await objects[topic].add_variable(
                ua.NodeId(tag_id, namespace), ua.QualifiedName(tag_id.removeprefix(device + "."), namespace), DEFAULTS[kind], kind
            )
            await write_sample(node, None, kind)
            variables[tag_id.removeprefix(device + ".")] = (channel, node, kind)
        equipment[topic] = variables
    return equipment


async def update_device(variables, payload, status=ua.StatusCodes.Good, *, lab_cache=None):
    timestamp = datetime.fromtimestamp(payload["captured_ms"] / 1000, UTC)
    for tag_id, (channel, node, kind) in variables.items():
        value = payload.get(channel, {}).get(tag_id)
        source_time = timestamp
        sample_status = status
        if channel == "lab":


            if value:
                report = max(value, key=lambda item: item["reported_at_s"])
                value = report["value"]

                if "session_started_ms" in payload:
                    source_time = datetime.fromtimestamp(
                        payload["session_started_ms"] / 1000 + report["reported_at_s"], UTC)
                if lab_cache is not None:
                    if node not in lab_cache or source_time >= lab_cache[node][1]:
                        lab_cache[node] = (value, source_time)
            if lab_cache is not None and node in lab_cache:
                value, source_time = lab_cache[node]
            if value is not None and (timestamp - source_time).total_seconds() > LAB_MAX_AGE_S:
                sample_status = ua.StatusCodes.BadNoData
        await write_sample(node, value, kind, source_time, sample_status)


def read_snapshot(explorer):
    try:
        with urlopen(f"{explorer}/api/live-telemetry", timeout=5) as response:
            return json.load(response)
    except HTTPError as error:
        if error.code != 404:
            raise
        return None


async def seed_values(equipment, explorer, lab_cache=None):
    frame = await asyncio.to_thread(read_snapshot, explorer)
    if frame is None:
        return
    timestamp = frame["session_started_ms"] + max(0, frame["time_s"] - 1) * 1000
    for topic, variables in equipment.items():
        device = topic.rsplit("/", 1)[1]
        payload = {channel: {tag.removeprefix(device + "."): value for tag, value in frame.get(channel, {}).get(device, {}).items()}
                   for channel in ("measurements", "alarms", "lab")}
        payload["captured_ms"] = timestamp
        payload.update(session=frame["session"], session_started_ms=frame["session_started_ms"], time_s=frame["time_s"])
        await update_device(variables, payload, ua.StatusCodes.UncertainLastUsableValue, lab_cache=lab_cache)


async def main():
    logging.basicConfig(level=logging.WARNING)
    logger = logging.getLogger(__name__)
    logger.setLevel(logging.INFO)
    server = Server()
    await server.init()
    server.set_endpoint(getenv("OPCUA_ENDPOINT", "opc.tcp://0.0.0.0:4840/telemetry/"))
    server.set_server_name("Cement Factory Simulator Telemetry")
    server.set_security_policy([ua.SecurityPolicyType.NoSecurity])
    server.set_identity_tokens([ua.AnonymousIdentityToken])
    topics = json.loads(Path("equipment-topics.json").read_text(encoding="utf-8"))
    catalog = json.loads(Path("equipment_tags.json").read_text(encoding="utf-8"))
    base = "/".join((topics["enterprise"], topics["site"]))
    default_prefix = f"{base}/{topics['factories']['demo-01']}"
    clone_prefix = f"{base}/{topics['factories']['demo-02']}"
    prefix = getenv("TELEMETRY_TOPIC_PREFIX", default_prefix)
    namespace = CLONE_NAMESPACE if prefix == clone_prefix else NAMESPACE
    objects = {"": server.nodes.objects}
    equipment = await build_nodes(server, topics, catalog, prefix, namespace, objects)
    sources = [(getenv("TELEMETRY_EXPLORER_URL", "http://demo:8000"), equipment)]
    filters = [(f"{prefix}/#", 1)]
    if clone_url := getenv("CLONE_EXPLORER_URL"):
        clone_equipment = await build_nodes(server, topics, catalog, clone_prefix, CLONE_NAMESPACE, objects)
        sources.append((clone_url, clone_equipment))
        filters.append((f"{clone_prefix}/#", 1))
        equipment = {**equipment, **clone_equipment}

    loop = asyncio.get_running_loop()
    pending = asyncio.Queue()
    broker = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
    broker.on_connect = lambda client, *_: client.subscribe(filters)
    broker.on_message = lambda _client, _data, message: loop.call_soon_threadsafe(
        pending.put_nowait, (message.topic, message.payload)
    )

    last_sample = {}
    lab_cache = {}
    async with server:
        broker.connect_async(getenv("MQTT_HOST", "mosquitto"), 1883)
        broker.loop_start()
        logger.info("OPC UA ready with %d equipment and %d tags",
                    len(equipment), sum(map(len, equipment.values())))
        try:
            for explorer, devices in sources:
                try:
                    await seed_values(devices, explorer, lab_cache)
                except (OSError, ValueError, KeyError) as error:
                    logger.warning("Could not load the last Explorer snapshot from %s: %s", explorer, error)
            while True:
                try:
                    topic, raw = await asyncio.wait_for(pending.get(), timeout=1)
                except TimeoutError:
                    pass
                else:
                    if topic in equipment:
                        try:
                            payload = json.loads(raw)
                            marker = payload["captured_ms"]
                            if topic not in last_sample or marker > last_sample[topic][0]["captured_ms"]:
                                await update_device(equipment[topic], payload, lab_cache=lab_cache)
                                last_sample[topic] = (payload, loop.time())
                        except (KeyError, ValueError, TypeError, AttributeError) as error:
                            logger.warning("Invalid MQTT telemetry on %s: %s", topic, error)
                for topic, (payload, received) in last_sample.items():
                    if received is not None and loop.time() - received >= STALE_AFTER_S:
                        await update_device(equipment[topic], payload, ua.StatusCodes.UncertainLastUsableValue, lab_cache=lab_cache)
                        last_sample[topic] = (payload, None)
        finally:
            broker.disconnect()
            broker.loop_stop()


if __name__ == "__main__":
    asyncio.run(main())
