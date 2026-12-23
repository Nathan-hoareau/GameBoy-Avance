"""Build a GBA cartridge header and prepend it to a binary file."""

import os
import struct

from .header import (
    FIXED_VALUE,
    HEADER_SIZE,
    NINTENDO_LOGO,
    OFF_CHECKSUM,
    OFF_ENTRY,
    OFF_FIXED_VALUE,
    OFF_GAME_CODE,
    OFF_MAKER_CODE,
    OFF_NINTENDO_LOGO,
    OFF_SOFTWARE_VER,
    OFF_TITLE,
    TITLE_SIZE,
    compute_checksum,
)

# ARM "b 0xC0": the entry point jumps right after the header.
ENTRY_POINT = 0xEA00002E
GAME_CODE = b"AGBE"  # A: cartridge only, "GB", E: USA/English
MAKER_CODE = b"00"  # no maker


def _format_title(name: str) -> bytes:
    """Uppercase ASCII title, truncated to 12 characters, zero padded."""
    cleaned = os.path.basename(name).upper().encode("ascii", errors="replace")
    return cleaned[:TITLE_SIZE].ljust(TITLE_SIZE, b"\x00")


def build_header(name: str) -> bytes:
    """Create a valid GBA header with the given internal cartridge name."""
    header = bytearray(HEADER_SIZE)
    struct.pack_into("<I", header, OFF_ENTRY, ENTRY_POINT)
    header[OFF_NINTENDO_LOGO:OFF_NINTENDO_LOGO + len(NINTENDO_LOGO)] = NINTENDO_LOGO
    header[OFF_TITLE:OFF_TITLE + TITLE_SIZE] = _format_title(name)
    header[OFF_GAME_CODE:OFF_GAME_CODE + 4] = GAME_CODE
    header[OFF_MAKER_CODE:OFF_MAKER_CODE + 2] = MAKER_CODE
    header[OFF_FIXED_VALUE] = FIXED_VALUE
    header[OFF_SOFTWARE_VER] = 0x00
    header[OFF_CHECKSUM] = compute_checksum(header)
    return bytes(header)


def gen_header(binary: str, output: str, name: str | None) -> None:
    """Write header + binary content to the output file."""
    with open(binary, "rb") as f:
        body = f.read()
    header = build_header(name or output)
    with open(output, "wb") as f:
        f.write(header + body)
