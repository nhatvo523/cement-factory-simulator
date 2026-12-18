import socket
import struct
import unittest
from pathlib import Path
from threading import Thread

from virtual_plc.commands import EndCode

from factory_sim.telemetry.mitsubishi import (
    CPU_MODEL_PAYLOAD,
    MitsubishiServer,
    RegisterImages,
    load_register_mapping,
)


ROOT = Path(__file__).resolve().parents[1]


def _recv_exact(sock, count):
    buf = bytearray()
    while len(buf) < count:
        chunk = sock.recv(count - len(buf))
        if not chunk:
            raise ConnectionError("Unexpected EOF")
        buf.extend(chunk)
    return bytes(buf)


def _exchange_3e(port, command, subcommand, data=b""):
    body = struct.pack("<HHH", 0, command, subcommand) + data
    frame = b"\x50\x00\x00\xff\xff\x03\x00" + struct.pack("<H", len(body)) + body
    with socket.create_connection(("127.0.0.1", port), timeout=5) as sock:
        sock.sendall(frame)
        header = _recv_exact(sock, 9)
        length = struct.unpack_from("<H", header, 7)[0]
        body_resp = _recv_exact(sock, length)
    end_code = struct.unpack_from("<H", body_resp, 0)[0]
    return header, end_code, body_resp[2:]


class MitsubishiEndpointTest(unittest.TestCase):
    def _serve(self, mapping_rel):
        blocks = load_register_mapping(ROOT / mapping_rel)
        registers = RegisterImages(blocks)
        server = MitsubishiServer(("127.0.0.1", 0), registers)
        thread = Thread(target=server.serve_forever, daemon=True)
        thread.start()
        self.addCleanup(lambda: (server.shutdown(), server.server_close(), thread.join(timeout=2)))
        return blocks, registers, server.server_address[1]

    def test_mc_and_slmp_support_read_only_cpu_model_and_word_reads(self):
        for mapping_rel in (
            "configs/operating_profiles/mc_zone2.json",
            "configs/operating_profiles/slmp_zone4.json",
        ):
            with self.subTest(mapping=mapping_rel):
                blocks, registers, port = self._serve(mapping_rel)

                # Populate block 0 with fresh=1, time_s=120, valid=1, first float32=140.5
                first = blocks[0]
                raw = bytearray(first["size"])
                struct.pack_into(">B3xiI", raw, 0, 1, 120, 1)
                first_tag = next(tag for tag in first["tags"] if tag["type"] == "REAL")
                struct.pack_into(">f", raw, first_tag["offset"], 140.5)
                registers.publish({first["db"]: bytes(raw), **{b["db"]: bytes(b["size"]) for b in blocks[1:]}})

                # 0x0101 Read Type Name (CPU model) succeeds with space-padded 16-byte ASCII + 2-byte code
                header, end_code, payload = _exchange_3e(port, 0x0101, 0x0000)
                self.assertEqual(header[:2], b"\xd0\x00")
                self.assertEqual(end_code, EndCode.OK)
                self.assertEqual(payload, CPU_MODEL_PAYLOAD)
                model_text = payload[:16].decode("ascii").strip()
                self.assertTrue(model_text)
                self.assertTrue(all(ch.isprintable() for ch in model_text))

                # 0x0401 Batch Word Read returns low-word-first IEEE754 float32
                addr = first["start_register"] + first_tag["word_offset"]
                req_data = addr.to_bytes(3, "little") + b"\xa8" + struct.pack("<H", 2)
                _, end_code, words_raw = _exchange_3e(port, 0x0401, 0x0000, req_data)
                self.assertEqual(end_code, EndCode.OK)
                self.assertAlmostEqual(struct.unpack("<f", words_raw)[0], 140.5, places=4)

    def test_cpu_model_validation_and_write_control_rejection(self):
        _, _, port = self._serve("configs/operating_profiles/slmp_zone4.json")

        # Non-zero subcommand on 0x0101 -> UNSUPPORTED_COMMAND (0xC059)
        _, end_code, _ = _exchange_3e(port, 0x0101, 0x0001)
        self.assertEqual(end_code, EndCode.UNSUPPORTED_COMMAND)

        # Unexpected payload on 0x0101 -> DATA_LENGTH_MISMATCH (0xC057)
        _, end_code, _ = _exchange_3e(port, 0x0101, 0x0000, b"\x00\x00")
        self.assertEqual(end_code, EndCode.DATA_LENGTH_MISMATCH)

        # Write (0x1401) and CPU control (0x1001 RUN, 0x1002 STOP) remain blocked with 0xC059
        _, end_code, _ = _exchange_3e(port, 0x1401, 0x0000, b"\xa0\x0f\x00\xa8\x01\x00\x01\x00")
        self.assertEqual(end_code, EndCode.UNSUPPORTED_COMMAND)
        _, end_code, _ = _exchange_3e(port, 0x1001, 0x0000)
        self.assertEqual(end_code, EndCode.UNSUPPORTED_COMMAND)
        _, end_code, _ = _exchange_3e(port, 0x1002, 0x0000)
        self.assertEqual(end_code, EndCode.UNSUPPORTED_COMMAND)


if __name__ == "__main__":
    unittest.main()
