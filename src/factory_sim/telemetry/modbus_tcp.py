"""Serve live simulator telemetry over read-only Modbus TCP."""

import logging
import os
import signal
import struct
from socketserver import StreamRequestHandler, ThreadingTCPServer
from threading import Event, Lock, Thread

from .live_snapshot import load_mapping, poll_snapshots


LOG = logging.getLogger(__name__)
MBAP = struct.Struct(">HHHB")
READ_INPUT_REGISTERS = 4
UNIT_ID = 1
REGISTER_STRIDE = 100
FIRST_BLOCK = 101


class InputRegisters:
    def __init__(self, blocks):
        self.blocks = blocks
        self.lock = Lock()
        self.images = {}
        for block in blocks:
            base = self.base_address(block)
            size = block["size"]
            if base < 0 or base + size // 2 > 65536 or size // 2 > REGISTER_STRIDE:
                raise ValueError(f"Invalid register range for block {block['db']}")
            self.images[base] = bytes(size)

    @staticmethod
    def base_address(block):
        return (block["db"] - FIRST_BLOCK) * REGISTER_STRIDE

    def publish(self, images):
        if images is None:
            with self.lock:
                self.images = {base: b"\x00\x00" + image[2:] for base, image in self.images.items()}
            return

        registers = {}
        for block in self.blocks:
            image = bytearray(images[block["db"]])
            # Use numeric uint16 registers for freshness, BOOL and ENUM.
            image[0], image[1] = 0, image[0]
            for field in block["tags"]:
                if field["type"] in {"BOOL", "ENUM"}:
                    offset = field["offset"]
                    image[offset], image[offset + 1] = 0, image[offset]
            registers[self.base_address(block)] = bytes(image)
        with self.lock:
            self.images = registers

    def read(self, address, count):
        base = address - address % REGISTER_STRIDE
        with self.lock:
            image = self.images.get(base)
        start = (address - base) * 2
        end = start + count * 2
        if image is None or end > len(image):
            return None
        return image[start:end]


class ModbusRequestHandler(StreamRequestHandler):
    timeout = 30

    def handle(self):
        try:
            while header := self.rfile.read(MBAP.size):
                if len(header) != MBAP.size:
                    return
                transaction, protocol, length, unit = MBAP.unpack(header)
                if protocol != 0 or not 2 <= length <= 254:
                    return
                pdu = self.rfile.read(length - 1)
                if len(pdu) != length - 1:
                    return
                response = self.respond(unit, pdu)
                self.wfile.write(MBAP.pack(transaction, 0, len(response) + 1, unit) + response)
        except OSError:
            return

    def respond(self, unit, pdu):
        function = pdu[0]
        exception = function | 0x80
        if unit != UNIT_ID:
            return bytes((exception, 0x0B))
        if function != READ_INPUT_REGISTERS:
            return bytes((exception, 1))
        if len(pdu) != 5:
            return bytes((exception, 3))
        address, count = struct.unpack(">HH", pdu[1:])
        if not 1 <= count <= 125:
            return bytes((exception, 3))
        registers = self.server.registers.read(address, count)
        if registers is None:
            return bytes((exception, 2))
        return bytes((function, len(registers))) + registers


class ModbusServer(ThreadingTCPServer):
    allow_reuse_address = True
    daemon_threads = True

    def __init__(self, address, registers):
        self.registers = registers
        super().__init__(address, ModbusRequestHandler)


def main():
    logging.basicConfig(level=logging.INFO)
    blocks = load_mapping(os.getenv("MODBUS_TCP_MAPPING", "configs/operating_profiles/s7comm_zone1.json"))
    explorer = os.getenv("MODBUS_TCP_EXPLORER_URL", "http://127.0.0.1:8000").rstrip("/")
    bind = os.getenv("MODBUS_TCP_BIND", "127.0.0.1")
    port = int(os.getenv("MODBUS_TCP_PORT", "1502"))
    stop = Event()
    for signum in (signal.SIGINT, signal.SIGTERM):
        signal.signal(signum, lambda *_: stop.set())
    with ModbusServer((bind, port), InputRegisters(blocks)) as server:
        listener = Thread(target=server.serve_forever)
        listener.start()
        LOG.info("Listening on %s:%d with %d register blocks", bind, port, len(blocks))
        try:
            poll_snapshots(blocks, server.registers.publish, explorer, os.getenv("MODBUS_TCP_SESSION"), stop)
        finally:
            server.shutdown()
            listener.join()


if __name__ == "__main__":
    main()
