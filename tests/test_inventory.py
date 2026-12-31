"""Synthetic fixtures only; tests do not establish game compatibility."""
import hashlib
import io
import json
from pathlib import Path
import struct
import tempfile
import unittest

from tools.inventory import inventory, pe_details, write_report


def version_block(key: str, value: bytes = b"", value_length: int = 0, kind: int = 1,
                  children: bytes = b"") -> bytes:
    def pad(data: bytes) -> bytes:
        return data + b"\0" * (-len(data) % 4)

    body = pad(b"\0" * 6 + key.encode("utf-16-le") + b"\0\0") + value
    if children:
        body = pad(body) + children
    return pad(struct.pack("<HHH", len(body), value_length, kind) + body[6:])


def synthetic_pe() -> bytearray:
    """Build a tiny x86 image with one import by name, one by ordinal and a version resource."""
    text = "Synthetic Fixture"
    string = version_block("ProductName", (text + "\0").encode("utf-16-le"), len(text) + 1)
    table = version_block("040704b0", children=string)
    version = version_block("VS_VERSION_INFO", b"\0" * 52, 52, 0,
                            version_block("StringFileInfo", children=table))
    section = bytearray(0x1000)  # Mapped at RVA 0x1000, stored at file offset 0x200.
    struct.pack_into("<5I", section, 0x000, 0x1040, 0, 0, 0x1060, 0x1040)
    struct.pack_into("<3I", section, 0x040, 0x1070, 0x80000007, 0)
    section[0x060:0x06A] = b"DDRAW.dll\0"
    section[0x072:0x083] = b"DirectDrawCreate\0"
    for level, (ident, target) in enumerate([(16, 0x80000020), (1, 0x80000040), (0x0407, 0x60)]):
        struct.pack_into("<HH", section, 0x200 + level * 0x20 + 12, 0, 1)
        struct.pack_into("<II", section, 0x200 + level * 0x20 + 16, ident, target)
    struct.pack_into("<II", section, 0x260, 0x1300, len(version))
    section[0x300:0x300 + len(version)] = version

    data = bytearray(0x200)
    data[:2] = b"MZ"
    struct.pack_into("<I", data, 60, 64)
    data[64:68] = b"PE\0\0"
    struct.pack_into("<HHIIIHH", data, 68, 0x014C, 1, 1_000_000_000, 0, 0, 224, 0x0102)
    struct.pack_into("<HBB", data, 88, 0x10B, 6, 0)
    struct.pack_into("<I", data, 88 + 60, 0x200)
    struct.pack_into("<H", data, 88 + 68, 2)
    struct.pack_into("<II", data, 88 + 96 + 8, 0x1000, 40)
    struct.pack_into("<II", data, 88 + 96 + 16, 0x1200, 0x100)
    struct.pack_into("<8sIIII", data, 312, b".fixture", 0x1000, 0x1000, 0x1000, 0x200)
    return data + section


class InventoryTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.workspace = Path(self.temp.name)
        self.game = self.workspace / "local_game"
        self.game.mkdir()

    def tearDown(self):
        self.temp.cleanup()

    def test_synthetic_pe_and_relative_paths(self):
        sub = self.game / "täst"
        sub.mkdir()
        data = bytearray(80)
        data[:2] = b"MZ"
        struct.pack_into("<I", data, 60, 64)
        data[64:68] = b"PE\0\0"
        struct.pack_into("<H", data, 68, 0x014C)
        exe = sub / "fixture.exe"
        exe.write_bytes(data)
        (sub / "private.txt").write_text("Not inventoried", encoding="utf-8")
        report = inventory(self.game)
        self.assertEqual(len(report["files"]), 1)
        result = report["files"][0]
        self.assertEqual(result["path"], "täst/fixture.exe")
        self.assertEqual(result["sha256"], hashlib.sha256(data).hexdigest())
        self.assertEqual(result["pe_machine"], "x86")
        self.assertIsNone(report["edition"])
        self.assertIsNone(report["game_locale"])
        self.assertFalse(report["errors"])
        self.assertEqual(exe.read_bytes(), data)
        self.assertNotIn(str(self.game), json.dumps(report))

    def test_non_pe_binary_unknown(self):
        (self.game / "fixture.dll").write_bytes(b"synthetic")
        record = inventory(self.game)["files"][0]
        self.assertIsNone(record["pe_machine"])
        self.assertIsNone(record["pe"])
        self.assertEqual(self.details_of(b"MZ"), {"invalid": ["headers"]})

    def details_of(self, data: bytes):
        return pe_details(io.BytesIO(data))

    def test_pe_details(self):
        details = self.details_of(synthetic_pe())
        self.assertEqual(details["invalid"], [])
        self.assertEqual(details["timestamp_utc"], "2001-09-09T01:46:40+00:00")
        self.assertEqual(details["linker"], "6.0")
        self.assertEqual(details["subsystem"], "windows_gui")
        self.assertEqual(details["sections"], [".fixture"])
        self.assertEqual(details["imports"], [{"dll": "DDRAW.dll", "symbols": ["#7", "DirectDrawCreate"]}])
        self.assertEqual(details["resource_languages"], ["0x0407"])
        self.assertEqual(details["version_strings"], {"040704b0": {"ProductName": "Synthetic Fixture"}})

    def test_damaged_parts_are_reported_not_guessed(self):
        data = synthetic_pe()
        struct.pack_into("<I", data, 88 + 96 + 8, 0x00F00000)
        details = self.details_of(data)
        self.assertEqual(details["invalid"], ["imports"])
        self.assertIsNone(details["imports"])
        self.assertEqual(details["resource_languages"], ["0x0407"])

    def test_resource_cycle_terminates(self):
        data = synthetic_pe()
        struct.pack_into("<I", data, 0x400 + 0x40 + 20, 0x80000000)
        self.assertEqual(self.details_of(data)["invalid"], ["resources"])

    def test_truncated_and_corrupted_images_never_raise(self):
        data = synthetic_pe()
        for length in range(0, len(data), 7):
            self.details_of(data[:length])
        for position in list(range(60, 360)) + list(range(0x200, 0x700, 3)):
            damaged = bytearray(data)
            damaged[position] ^= 0xFF
            self.details_of(damaged)

    def test_output_must_be_external_and_new(self):
        report = inventory(self.game)
        with self.assertRaises(ValueError):
            write_report(self.game, self.game / "report.json", report)
        target = self.workspace / "report.json"
        write_report(self.game, target, report)
        self.assertEqual(json.loads(target.read_text(encoding="utf-8")), report)
        with self.assertRaises(FileExistsError):
            write_report(self.game, target, report)

    def test_link_skipped(self):
        target = self.workspace / "outside.exe"
        target.write_bytes(b"external")
        try:
            (self.game / "outside.exe").symlink_to(target)
        except (OSError, NotImplementedError):
            self.skipTest("Symlinks not available")
        self.assertEqual(inventory(self.game)["files"], [])


if __name__ == "__main__":
    unittest.main()
