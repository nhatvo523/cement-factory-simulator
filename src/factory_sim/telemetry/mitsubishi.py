"""Publish live telemetry through read-only Mitsubishi 3E Binary endpoints."""

import logging
import os
import signal
import struct
from socketserver import StreamRequestHandler, ThreadingTCPServer
from threading import Event, Lock, Thread

from virtual_plc.codec import HEADER_SIZE, decode_request, encode_response, frame_size
from virtual_plc.commands import EndCode
from virtual_plc.profiles import PROFILES

from .live_snapshot import load_mapping, poll_snapshots


LOG = logging.getLogger(__name__)
REGISTER_STRIDE = 100
READ_CPU_MODEL = 0x0101
READ_WORDS = 0x0401
D_DEVICE = 0xA8
Q_PROFILE = PROFILES["Q"]
# Space-pad the 16-byte model name so both pymcprotocol and strip()-based SLMP clients parse it cleanly.
CPU_MODEL_PAYLOAD = Q_PROFILE.cpu_name.encode("ascii").ljust(16) + struct.pack("<H", Q_PROFILE.cpu_code)


def load_register_mapping(path):
    blocks = load_mapping(path)
    starts = set()
    for block in blocks:
        start = block["start_register"]
        if (start % REGISTER_STRIDE or start < 0 or start in starts
                or block["word_count"] != block["size"] // 2
                or block["word_count"] > REGISTER_STRIDE or start + block["word_count"] > 12288):
            raise ValueError(f"Invalid register range for block {block['db']}")
        starts.add(start)
        for tag in block["tags"]:
            offset = tag["offset"] // 2
            if tag["word_offset"] != offset or tag["address"] != f"D{start + offset}":
                raise ValueError(f"Invalid register address for {tag['tag_id']}")
    return blocks


class RegisterImages:
    def __init__(self, blocks):
        self.blocks = blocks
        self.lock = Lock()
        self.images = {b["start_register"]: bytes(b["size"]) for b in blocks}

    def publish(self, snapshots):
        if snapshots is None:
            with self.lock:
                self.images = {start: b"\x00\x00" + value[2:] for start, value in self.images.items()}
            return
        images = {}
        for block in self.blocks:
            raw = snapshots[block["db"]]
            fresh, time_s, valid = struct.unpack_from(">B3xiI", raw)
            image = bytearray(len(raw))
            struct.pack_into("<H2xiI", image, 0, fresh, time_s, valid)
            for tag in block["tags"]:
                offset = tag["offset"]
                if tag["type"] == "REAL":
                    image[offset:offset + 4] = raw[offset:offset + 4][::-1]
                else:
                    image[offset] = raw[offset]
            images[block["start_register"]] = bytes(image)
        with self.lock:
            self.images = images

    def read(self, address, count):
        start = address - address % REGISTER_STRIDE
        with self.lock:
            image = self.images.get(start)
        offset = (address - start) * 2
        end = offset + count * 2
        if image is None or end > len(image):
            return None
        return image[offset:end]


class MitsubishiHandler(StreamRequestHandler):
    timeout = 30

    def handle(self):
        try:
            while header := self.rfile.read(HEADER_SIZE):
                if len(header) != HEADER_SIZE or header[:2] != b"\x50\x00":
                    return
                size = frame_size(header)
                if size < HEADER_SIZE + 6:
                    return
                request = decode_request(header + self.rfile.read(size - HEADER_SIZE))
                code, payload = self.respond(request)
                self.wfile.write(encode_response(request, code, payload))
        except (OSError, ValueError):
            return

    def respond(self, request):
        if request.command == READ_CPU_MODEL:
            if request.subcommand != 0:
                return EndCode.UNSUPPORTED_COMMAND, b""
            if request.data:
                return EndCode.DATA_LENGTH_MISMATCH, b""
            return EndCode.OK, CPU_MODEL_PAYLOAD
        if request.command != READ_WORDS or request.subcommand != 0:
            return EndCode.UNSUPPORTED_COMMAND, b""
        if len(request.data) != 6:
            return EndCode.DATA_LENGTH_MISMATCH, b""
        address = int.from_bytes(request.data[:3], "little")
        device, count = struct.unpack_from("<BH", request.data, 3)
        if device != D_DEVICE:
            return EndCode.REQUEST_DATA_ERROR, b""
        if not 1 <= count <= REGISTER_STRIDE:
            return EndCode.POINTS_OUT_OF_RANGE, b""
        data = self.server.registers.read(address, count)
        if data is None:
            return EndCode.ADDRESS_OUT_OF_RANGE, b""
        return EndCode.OK, data


class MitsubishiServer(ThreadingTCPServer):
    allow_reuse_address = True
    daemon_threads = True

    def __init__(self, address, registers):
        self.registers = registers
        super().__init__(address, MitsubishiHandler)


def main():
    logging.basicConfig(level=logging.INFO)
    blocks = load_register_mapping(os.environ["MITSUBISHI_MAPPING"])
    explorer = os.environ["MITSUBISHI_EXPLORER_URL"].rstrip("/")
    bind = os.getenv("MITSUBISHI_BIND", "127.0.0.1")
    port = int(os.getenv("MITSUBISHI_PORT", "5000"))
    stop = Event()
    for signum in (signal.SIGINT, signal.SIGTERM):
        signal.signal(signum, lambda *_: stop.set())
    registers = RegisterImages(blocks)
    with MitsubishiServer((bind, port), registers) as server:
        listener = Thread(target=server.serve_forever)
        listener.start()
        LOG.info("Mitsubishi 3E Binary listening on %s:%d with %d blocks", bind, port, len(blocks))
        try:
            poll_snapshots(blocks, registers.publish, explorer, os.getenv("MITSUBISHI_SESSION"), stop)
        finally:
            server.shutdown()
            listener.join()


if __name__ == "__main__":
    main()
