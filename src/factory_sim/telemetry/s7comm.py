"""Expose mapped live telemetry as read-only Classic S7 data blocks."""

import logging
import os
import signal
from threading import Event

from s7 import Server
from snap7.type import SrvArea

from .live_snapshot import load_mapping, poll_snapshots


LOG = logging.getLogger(__name__)


class TelemetryServer(Server):
    # python-snap7 3.8 protects Write Var with read_only, but block downloads
    # and PLC control use separate handlers.
    def _handle_request_download(self, request, client_address):
        return self._build_error_response(request, 0x8104)

    _handle_plc_control = _handle_request_download
    _handle_plc_stop = _handle_request_download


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
    def publish(images):
        for number, buffer in buffers.items():
            write_image(server, number, buffer, images[number] if images is not None else None)

    poll_snapshots(blocks, publish, explorer, fixed_session, stop)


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
