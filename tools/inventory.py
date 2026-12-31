"""Read-only inventory of relevant executable files in a user-selected game copy.

No networking, registry access, game execution, or game-file writes.
This is a generic diagnostic starting point, not edition detection or a patch.
"""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import struct
import sys
from typing import Any, BinaryIO

BINARY_SUFFIXES = {".exe", ".dll", ".ocx", ".asi"}
PE_MACHINES = {0x014C: "x86", 0x8664: "x64", 0xAA64: "arm64"}
PE_SUBSYSTEMS = {1: "native", 2: "windows_gui", 3: "windows_cui"}
# Upper bounds keep damaged or hostile files from causing long loops or large reads.
MAX_SECTIONS = 96
MAX_IMPORT_DLLS = 512
MAX_IMPORT_SYMBOLS = 8192
MAX_RESOURCE_ENTRIES = 4096
MAX_VERSION_BYTES = 256 * 1024
RT_VERSION = 16


def is_link(path: Path) -> bool:
    # Path.is_junction is available on Python 3.12+; skip other reparse points
    # on Windows as well, so an inventory does not traverse outside the root.
    if path.is_symlink() or getattr(path, "is_junction", lambda: False)():
        return True
    stat = path.lstat()
    return bool(getattr(stat, "st_file_attributes", 0) & 0x400)


def pe_machine(path: Path) -> str | None:
    with path.open("rb") as stream:
        header = stream.read(64)
        if len(header) < 64 or header[:2] != b"MZ":
            return None
        offset = struct.unpack_from("<I", header, 60)[0]
        if offset < 64 or offset > 64 * 1024 * 1024:
            return None
        stream.seek(offset)
        pe = stream.read(6)
        if len(pe) != 6 or pe[:4] != b"PE\0\0":
            return None
        machine = struct.unpack_from("<H", pe, 4)[0]
        return PE_MACHINES.get(machine, f"unknown-0x{machine:04x}")


class PeFormatError(ValueError):
    """The file claims to be a PE image but a structure is out of bounds."""


class PeReader:
    """Bounds-checked access to the few PE structures used by the report."""

    def __init__(self, stream: BinaryIO) -> None:
        self.stream = stream
        self.size = stream.seek(0, os.SEEK_END)
        pe_offset = struct.unpack_from("<I", self.at(0, 64), 60)[0]
        if self.at(pe_offset, 4) != b"PE\0\0":
            raise PeFormatError("signature")
        (self.machine, section_count, self.timestamp, _, _, optional_size,
         _) = struct.unpack("<HHIIIHH", self.at(pe_offset + 4, 20))
        if section_count > MAX_SECTIONS:
            raise PeFormatError("section count")
        optional = self.at(pe_offset + 24, optional_size)
        if len(optional) < 96:
            raise PeFormatError("optional header")
        magic = struct.unpack_from("<H", optional)[0]
        if magic not in (0x10B, 0x20B):
            raise PeFormatError("optional header magic")
        self.is_pe32_plus = magic == 0x20B
        self.linker = f"{optional[2]}.{optional[3]}"
        self.subsystem = struct.unpack_from("<H", optional, 68)[0]
        self.header_size = struct.unpack_from("<I", optional, 60)[0]
        directory_start = 112 if self.is_pe32_plus else 96
        self.directories = [struct.unpack_from("<II", optional, offset)
                            for offset in range(directory_start, len(optional) - 7, 8)][:16]
        self.sections = []
        table = self.at(pe_offset + 24 + optional_size, section_count * 40)
        for index in range(section_count):
            name, virtual_size, rva, raw_size, raw_offset = struct.unpack_from("<8sIIII", table, index * 40)
            self.sections.append((name.rstrip(b"\0").decode("latin-1"), virtual_size, rva, raw_size, raw_offset))

    def at(self, offset: int, length: int) -> bytes:
        if offset < 0 or length < 0 or offset + length > self.size:
            raise PeFormatError("file range")
        self.stream.seek(offset)
        return self.stream.read(length)

    def offset(self, rva: int) -> int:
        for _, _, start, raw_size, raw_offset in self.sections:
            if start <= rva < start + raw_size:
                return raw_offset + rva - start
        if rva < self.header_size:
            return rva
        raise PeFormatError("unmapped address")

    def rva(self, rva: int, length: int) -> bytes:
        return self.at(self.offset(rva), length)

    def text(self, rva: int, limit: int = 512) -> str:
        offset = self.offset(rva)
        raw = self.at(offset, min(limit, self.size - offset))
        end = raw.find(b"\0")
        if end < 0:
            raise PeFormatError("unterminated string")
        return raw[:end].decode("latin-1")

    def directory(self, index: int) -> tuple[int, int]:
        return self.directories[index] if index < len(self.directories) else (0, 0)

    def imports(self) -> list[dict[str, Any]]:
        start = self.directory(1)[0]
        if not start:
            return []
        result, symbols_left = [], MAX_IMPORT_SYMBOLS
        width, code = (8, "<Q") if self.is_pe32_plus else (4, "<I")
        for index in range(MAX_IMPORT_DLLS):
            lookup, _, _, name, bound = struct.unpack("<5I", self.rva(start + index * 20, 20))
            if not name:
                return result
            symbols, thunk = [], lookup or bound
            while thunk:
                value = struct.unpack(code, self.rva(thunk, width))[0]
                if not value:
                    break
                if not symbols_left:
                    raise PeFormatError("import symbol count")
                symbols_left -= 1
                by_ordinal = value >> (width * 8 - 1)
                symbols.append(f"#{value & 0xFFFF}" if by_ordinal else self.text((value & 0x7FFFFFFF) + 2))
                thunk += width
            result.append({"dll": self.text(name), "symbols": sorted(symbols)})
        raise PeFormatError("import DLL count")

    def resources(self) -> list[tuple[int | None, int, int, int]]:
        """Return (type id, language id, data RVA, data size) for every resource."""
        root = self.directory(2)[0]
        if not root:
            return []
        found: list[tuple[int | None, int, int, int]] = []
        seen = 0

        def walk(relative: int, level: int, kind: int | None) -> None:
            nonlocal seen
            named, numbered = struct.unpack("<HH", self.rva(root + relative + 12, 4))
            for index in range(named + numbered):
                seen += 1
                if seen > MAX_RESOURCE_ENTRIES:
                    raise PeFormatError("resource count")
                ident, target = struct.unpack("<II", self.rva(root + relative + 16 + index * 8, 8))
                if level == 0:
                    kind = None if ident & 0x80000000 else ident
                if target & 0x80000000:
                    if level >= 2:
                        raise PeFormatError("resource depth")
                    walk(target & 0x7FFFFFFF, level + 1, kind)
                elif level == 2:
                    data, size = struct.unpack("<II", self.rva(root + target, 8))
                    found.append((kind, ident & 0xFFFF, data, size))

        walk(0, 0, None)
        return found


def version_strings(blob: bytes) -> dict[str, dict[str, str]]:
    """Parse StringFileInfo tables; keys are the 8-digit language/code-page IDs."""
    tables: dict[str, dict[str, str]] = {}

    def align(value: int) -> int:
        return (value + 3) & ~3

    def walk(position: int, limit: int, level: int, table: str) -> None:
        while position + 6 <= limit:
            length, value_length, value_type = struct.unpack_from("<HHH", blob, position)
            end = position + length
            if length < 6 or end > limit:
                raise PeFormatError("version block")
            cursor = position + 6
            while blob[cursor:cursor + 2] != b"\0\0":
                cursor += 2
                if cursor + 2 > end:
                    raise PeFormatError("version key")
            key = blob[position + 6:cursor].decode("utf-16-le", "replace")
            body = align(cursor + 2)
            if level == 0:
                walk(align(body + value_length), end, 1, "")
            elif level == 1 and key == "StringFileInfo":
                walk(body, end, 2, "")
            elif level == 2:
                tables[key.lower()] = {}
                walk(body, end, 3, key.lower())
            elif level == 3:
                size = value_length * 2 if value_type == 1 else value_length
                raw = blob[body:min(body + size, end)]
                tables[table][key] = raw[:len(raw) & ~1].decode("utf-16-le", "replace").split("\0")[0].strip()
            position = align(end)

    walk(0, len(blob), 0, "")
    return tables


def pe_details(stream: BinaryIO) -> dict[str, Any] | None:
    """Static metadata for a PE image; None if the file has no MZ header.

    Every part is parsed independently. Damaged parts are listed in "invalid"
    and stay null instead of being guessed.
    """
    stream.seek(0)
    if stream.read(2) != b"MZ":
        return None
    try:
        reader = PeReader(stream)
    except PeFormatError:
        return {"invalid": ["headers"]}
    details: dict[str, Any] = {
        "timestamp_raw": reader.timestamp,
        "timestamp_utc": datetime.fromtimestamp(reader.timestamp, timezone.utc).isoformat(),
        "linker": reader.linker,
        "subsystem": PE_SUBSYSTEMS.get(reader.subsystem, f"unknown-{reader.subsystem}"),
        "sections": [section[0] for section in reader.sections],
        "imports": None, "resource_languages": None, "version_strings": None, "invalid": [],
    }
    try:
        details["imports"] = reader.imports()
    except PeFormatError:
        details["invalid"].append("imports")
    try:
        resources = reader.resources()
        details["resource_languages"] = sorted({f"0x{item[1]:04x}" for item in resources})
    except PeFormatError:
        details["invalid"].append("resources")
        return details
    try:
        merged: dict[str, dict[str, str]] = {}
        for kind, _, data, size in resources:
            if kind == RT_VERSION:
                if size > MAX_VERSION_BYTES:
                    raise PeFormatError("version size")
                merged.update(version_strings(reader.rva(data, size)))
        details["version_strings"] = merged
    except PeFormatError:
        details["invalid"].append("version_strings")
    return details


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def inventory(root: Path) -> dict[str, Any]:
    root = root.resolve(strict=True)
    if not root.is_dir():
        raise ValueError("Selected game copy must be a directory")
    records, errors = [], []

    def rel(path: Path) -> str:
        return path.relative_to(root).as_posix()

    def walk_error(exc: OSError) -> None:
        # Do not expose absolute paths or exception strings in a shareable report.
        try:
            path = rel(Path(exc.filename)) if exc.filename else None
        except ValueError:
            path = None
        errors.append({"path": path, "error": type(exc).__name__})

    for directory, dirs, names in os.walk(root, followlinks=False, onerror=walk_error):
        base = Path(directory)
        kept = []
        for name in sorted(dirs):
            path = base / name
            try:
                if not is_link(path):
                    kept.append(name)
            except OSError as exc:
                errors.append({"path": rel(path), "error": type(exc).__name__})
        dirs[:] = kept
        for name in sorted(names):
            path = base / name
            if path.suffix.lower() not in BINARY_SUFFIXES:
                continue
            try:
                if is_link(path) or not path.is_file():
                    continue
                before = path.stat()
                machine = pe_machine(path)
                with path.open("rb") as stream:
                    details = pe_details(stream)
                digest = sha256_file(path)
                after = path.stat()
                if (before.st_size, before.st_mtime_ns) != (after.st_size, after.st_mtime_ns):
                    errors.append({"path": rel(path), "error": "FileChangedDuringRead"})
                    continue
                records.append({"path": rel(path), "size_bytes": after.st_size,
                                "sha256": digest, "pe_machine": machine, "pe": details})
            except OSError as exc:
                errors.append({"path": rel(path), "error": type(exc).__name__})
    records.sort(key=lambda item: item["path"])
    return {"schema_version": 2, "scope": "binary_metadata_only",
            "edition": None, "game_locale": None, "files": records, "errors": errors}


def write_report(root: Path, output: Path, report: dict[str, Any]) -> None:
    root = root.resolve(strict=True)
    output = output.resolve()
    if output.is_relative_to(root):
        raise ValueError("Output must be outside the selected game folder")
    # Exclusive creation; never overwrite another file.
    with output.open("x", encoding="utf-8") as stream:
        json.dump(report, stream, indent=2, ensure_ascii=False)
        stream.write("\n")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("game_copy", type=Path, help="Approved local game-copy directory")
    parser.add_argument("--output", type=Path, help="New JSON file outside game folder (default stdout)")
    args = parser.parse_args(argv)
    try:
        report = inventory(args.game_copy)
        if args.output:
            write_report(args.game_copy, args.output, report)
        else:
            print(json.dumps(report, indent=2, ensure_ascii=True))
    except (OSError, ValueError) as exc:
        print(f"Inventory failed: {type(exc).__name__}. Check paths/permissions; no game files were changed.",
              file=sys.stderr)
        return 2
    return 1 if report["errors"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
