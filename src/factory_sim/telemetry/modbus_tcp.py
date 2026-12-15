"""Serve live simulator telemetry over read-only Modbus TCP."""

import asyncio
import logging
import os
import signal
import struct
from threading import Event, Lock

from pymodbus.constants import ExcCodes
from pymodbus.datastore import ModbusBaseDeviceContext, ModbusServerContext
from pymodbus.server import ModbusTcpServer

from .live_snapshot import load_mapping, poll_snapshots


LOG = logging.getLogger(__name__)
READ_INPUT_REGISTERS = 4
UNIT_ID = 1
REGISTER_STRIDE = 100
FIRST_BLOCK = 101


class InputRegisters(ModbusBaseDeviceContext):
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

    def getValues(self, func_code, address, count=1):
        if func_code != READ_INPUT_REGISTERS:
            return ExcCodes.ILLEGAL_FUNCTION
        if not 1 <= count <= 125:
            return ExcCodes.ILLEGAL_VALUE

        base = address - address % REGISTER_STRIDE
        with self.lock:
            image = self.images.get(base)
        start = (address - base) * 2
        end = start + count * 2
        if image is None or end > len(image):
            return ExcCodes.ILLEGAL_ADDRESS
        return list(struct.unpack_from(f">{count}H", image, start))

    def setValues(self, func_code, address, values):
        return ExcCodes.ILLEGAL_FUNCTION


async def serve(blocks, explorer, session, bind, port, stop):
    registers = InputRegisters(blocks)
    context = ModbusServerContext(devices={UNIT_ID: registers}, single=False)
    server = ModbusTcpServer(context, address=(bind, port))
    try:
        await server.serve_forever(background=True)
        LOG.info("Listening on %s:%d with %d register blocks", bind, port, len(blocks))
        await asyncio.to_thread(poll_snapshots, blocks, registers.publish, explorer, session, stop)
    finally:
        stop.set()
        await server.shutdown()


def main():
    logging.basicConfig(level=logging.INFO)
    blocks = load_mapping(os.getenv("MODBUS_TCP_MAPPING", "configs/operating_profiles/s7comm_zone1.json"))
    explorer = os.getenv("MODBUS_TCP_EXPLORER_URL", "http://127.0.0.1:8000").rstrip("/")
    bind = os.getenv("MODBUS_TCP_BIND", "127.0.0.1")
    port = int(os.getenv("MODBUS_TCP_PORT", "1502"))
    stop = Event()
    for signum in (signal.SIGINT, signal.SIGTERM):
        signal.signal(signum, lambda *_: stop.set())
    asyncio.run(serve(blocks, explorer, os.getenv("MODBUS_TCP_SESSION"), bind, port, stop))


if __name__ == "__main__":
    main()
