"""Expose mapped live telemetry as read-only Classic S7 data blocks."""

import json
import logging
import os
import signal
import struct
from math import isfinite
from pathlib import Path
from threading import Event
from time import monotonic
from urllib.error import HTTPError
from urllib.parse import urlencode
from urllib.request import urlopen

from s7 import Server
from snap7.type import SrvArea


LOG = logging.getLogger(__name__)
POLL_SECONDS = 1
STALE_SECONDS = 5
HEADER = struct.Struct(">B3xiI")


class TelemetryServer(Server):
    # python-snap7 3.8 protects Write Var with read_only, but block downloads
    # and PLC control use separate handlers.
    def _handle_request_download(self, request, client_address):
        return self._build_error_response(request, 0x8104)

    _handle_plc_control = _handle_request_download
    _handle_plc_stop = _handle_request_download


def load_mapping(path):
    mapping = json.loads(Path(path).read_text(encoding="utf-8"))
    if mapping["layout_version"] != 1:
        raise ValueError("Unsupported S7 mapping version")
    numbers = set()
    for block in mapping["blocks"]:
        number, fields = block["db"], block["tags"]
        if not 1 <= number <= 65535 or number in numbers:
            raise ValueError(f"Invalid or duplicate DB number {number}")
        numbers.add(number)
        if not 1 <= len(fields) <= 32 or block["size"] != HEADER.size + 4 * len(fields):
            raise ValueError(f"Incorrect DB{number} size or tag count")
        ids = set()
        for index, field in enumerate(fields):
            if (field["offset"] != HEADER.size + 4 * index or field["valid_bit"] != index
                    or field["type"] not in {"BOOL", "ENUM", "REAL"}
                    or field["channel"] not in {"measurements", "alarms", "lab"}
                    or field["tag_id"] in ids):
                raise ValueError(f"Invalid mapping for {field['tag_id']} in DB{number}")
            if field["type"] == "ENUM":
                codes = list(field["codes"].values())
                if not codes or len(set(codes)) != len(codes) or any(
                    type(code) is not int or not 1 <= code <= 255 for code in codes
                ):
                    raise ValueError(f"Invalid enum codes for {field['tag_id']}")
            ids.add(field["tag_id"])
    return mapping["blocks"]


def encode_snapshot(block, frame):
    image = bytearray(block["size"])
    valid = 0
    for field in block["tags"]:
        value = frame.get(field["channel"], {}).get(block["device"], {}).get(field["tag_id"])
        if field["channel"] == "lab":
            value = max(value, key=lambda report: report["reported_at_s"])["value"] if value else None
        offset, kind = field["offset"], field["type"]
        if kind == "BOOL" and type(value) is bool:
            image[offset] = int(value)
        elif kind == "ENUM" and isinstance(value, str) and value in field["codes"]:
            image[offset] = field["codes"][value]
        elif kind == "REAL" and type(value) in (int, float) and isfinite(value):
            try:
                struct.pack_into(">f", image, offset, value)
            except OverflowError:
                continue
        else:
            continue
        valid |= 1 << field["valid_bit"]
    HEADER.pack_into(image, 0, 1, frame["time_s"], valid)
    return image


def fetch_snapshot(explorer, session):
    query = {"advance": 1}
    if session:
        query["session"] = session
    with urlopen(f"{explorer}/api/live-telemetry?{urlencode(query)}", timeout=2) as response:
        return json.load(response)


def write_image(server, number, buffer, image):
    server.lock_area(SrvArea.DB, number)
    try:
        if image is None:
            buffer[0] = 0
        else:
            buffer[:] = image
    finally:
        server.unlock_area(SrvArea.DB, number)


def serve_snapshots(server, blocks, buffers, explorer, fixed_session, stop):
    session = fixed_session
    marker = None
    last_update = None
    last_error = None
    while not stop.is_set():
        started = monotonic()
        try:
            frame = fetch_snapshot(explorer, session)
            identity = (frame["session"], frame["session_started_ms"])
            stamp = (*identity, frame["time_s"])
            if stamp != marker:
                images = [encode_snapshot(block, frame) for block in blocks]
                for block, image in zip(blocks, images):
                    number = block["db"]
                    write_image(server, number, buffers[number], image)
                if marker is None or marker[:2] != identity:
                    LOG.info("Serving Explorer live session %s", identity[0])
                marker = stamp
                last_update = monotonic()
            session = identity[0]
            last_error = None
        except (OSError, ValueError, TypeError, KeyError, struct.error) as error:
            if isinstance(error, HTTPError) and error.code == 404 and not fixed_session:
                session = None
            if str(error) != last_error:
                LOG.warning("Unable to refresh telemetry: %s", error)
                last_error = str(error)
        if last_update is not None and monotonic() - last_update >= STALE_SECONDS:
            for number, buffer in buffers.items():
                write_image(server, number, buffer, None)
            last_update = None
        stop.wait(max(0, POLL_SECONDS - (monotonic() - started)))


def main():
    logging.basicConfig(level=logging.INFO)
    blocks = load_mapping(os.getenv("S7COMM_MAPPING", "configs/operating_profiles/s7comm_zone1.json"))
    explorer = os.getenv("S7COMM_EXPLORER_URL", "http://127.0.0.1:8000").rstrip("/")
    port = int(os.getenv("S7COMM_PORT", "1102"))
    bind = os.getenv("S7COMM_BIND", "127.0.0.1")
    stop = Event()
    for signum in (signal.SIGINT, signal.SIGTERM):
        signal.signal(signum, lambda *_: stop.set())
    server = TelemetryServer(log=False)
    buffers = {block["db"]: bytearray(block["size"]) for block in blocks}
    for number, buffer in buffers.items():
        server.register_area(SrvArea.DB, number, buffer, read_only=True)
    server.start_to(bind, port)
    LOG.info("Listening on %s:%d with %d DBs", bind, port, len(buffers))
    try:
        serve_snapshots(server, blocks, buffers, explorer, os.getenv("S7COMM_SESSION"), stop)
    finally:
        server.stop()


if __name__ == "__main__":
    main()
