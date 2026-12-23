"""Parse and display a GBA cartridge header."""

import struct

import click

from .header import (
    CATEGORY_NAMES,
    FIXED_VALUE,
    HEADER_SIZE,
    LOGO_DEBUG_INDEX,
    LOGO_DEBUG_MASK,
    MAKER_CODES,
    NINTENDO_LOGO,
    NINTENDO_LOGO_SIZE,
    OFF_ENTRY,
    OFF_FIXED_VALUE,
    OFF_GAME_CODE,
    OFF_MAKER_CODE,
    OFF_NINTENDO_LOGO,
    OFF_RESERVED,
    OFF_SOFTWARE_VER,
    OFF_TITLE,
    OFF_CHECKSUM,
    OFF_UNIT_CODE,
    OFF_DEVICE_TYPE,
    REGIONS,
    RESERVED_SIZE,
    TITLE_SIZE,
    compute_checksum,
)


def _decode_ascii(raw: bytes) -> str:
    return raw.decode("ascii", errors="replace")


def _parse_entry(data: bytes) -> dict:
    raw = struct.unpack_from("<I", data, OFF_ENTRY)[0]
    cond = (raw >> 28) & 0x0F
    op = (raw >> 24) & 0x0F
    is_branch = cond == 0x0E and op == 0x0A  # ARM "b" (not "bl")
    opcode = None
    if is_branch:
        imm = raw & 0xFFFFFF
        if imm & 0x800000:
            imm -= 0x1000000
        target = 8 + imm * 4
        opcode = f"b 0x{target:x}"
    return {"valid": is_branch, "raw": raw, "opcode": opcode}


def _parse_logo(data: bytes) -> dict:
    logo = data[OFF_NINTENDO_LOGO:OFF_NINTENDO_LOGO + NINTENDO_LOGO_SIZE]
    valid = all(
        logo[i] == NINTENDO_LOGO[i]
        for i in range(NINTENDO_LOGO_SIZE)
        if i != LOGO_DEBUG_INDEX
    )
    debug_byte = logo[LOGO_DEBUG_INDEX]
    debugging = (debug_byte & LOGO_DEBUG_MASK) == LOGO_DEBUG_MASK
    return {"valid": valid, "debugging": debugging}


def _parse_game_code(data: bytes) -> dict:
    code = _decode_ascii(data[OFF_GAME_CODE:OFF_GAME_CODE + 4])
    return {
        "code": code,
        "category": CATEGORY_NAMES.get(code[0], "unknown"),
        "short_title": code[1:3],
        "language": REGIONS.get(code[3], "unknown"),
    }


def parse_header(data: bytes) -> dict:
    """Extract header fields from ROM bytes."""
    if len(data) < HEADER_SIZE:
        raise ValueError(f"file too short for a GBA header ({len(data)} bytes)")

    title_raw = data[OFF_TITLE:OFF_TITLE + TITLE_SIZE].split(b"\x00", 1)[0]
    maker = _decode_ascii(data[OFF_MAKER_CODE:OFF_MAKER_CODE + 2])
    fixed = data[OFF_FIXED_VALUE]
    reserved = (
        data[OFF_RESERVED:OFF_RESERVED + RESERVED_SIZE]
        + data[OFF_CHECKSUM + 1:HEADER_SIZE]
    )
    checksum_rom = data[OFF_CHECKSUM]
    checksum_our = compute_checksum(data)

    return {
        "entry": _parse_entry(data),
        "logo": _parse_logo(data),
        "title": _decode_ascii(title_raw),
        "game_code": _parse_game_code(data),
        "maker": {"id": maker, "developer": MAKER_CODES.get(maker, "Unknown")},
        "fixed_value": {"valid": fixed == FIXED_VALUE, "value": fixed},
        "unit_code": data[OFF_UNIT_CODE],
        "device_type": data[OFF_DEVICE_TYPE],
        "reserved_valid": all(b == 0 for b in reserved),
        "software_ver": data[OFF_SOFTWARE_VER],
        "checksum": {
            "valid": checksum_rom == checksum_our,
            "rom": checksum_rom,
            "our": checksum_our,
        },
    }


def format_header(path: str, header: dict) -> str:
    """Build the text output for one ROM header."""
    entry = header["entry"]
    logo = header["logo"]
    code = header["game_code"]
    maker = header["maker"]
    fixed = header["fixed_value"]
    checksum = header["checksum"]

    fixed_str = "valid" if fixed["valid"] else "invalid"
    lines = [
        f"{path}:",
        " entry",
        f"  valid: {'valid' if entry['valid'] else 'invalid'}",
        f"  raw: 0x{entry['raw']:08x}",
        f"  opcode: {entry['opcode'] or 'n/a'}",
        " nintendo logo:",
        f"  status: {'valid' if logo['valid'] else 'invalid'}",
        f"  debugging: {'enabled' if logo['debugging'] else 'disabled'}",
        f" game title: {header['title']}",
        " game code:",
        f"  code: {code['code']}",
        f"  category: {code['category']}",
        f"  short title: {code['short_title']}",
        f"  language: {code['language']}",
        " maker code:",
        f"  id: {maker['id']}",
        f"  developer: {maker['developer']}",
        f" fixed value: {fixed_str} ({fixed['value']:02x}h)",
        f" unit code: {header['unit_code']:02x}",
        f" device type: {header['device_type']:02x}h",
        f" reserved: {'valid' if header['reserved_valid'] else 'invalid'}",
        f" software_ver: {header['software_ver']:02x}h",
        " checksum:",
        f"  valid: {'valid' if checksum['valid'] else 'invalid'}",
        f"  rom: {checksum['rom']:02x}",
        f"  our: {checksum['our']:02x}",
    ]
    return "\n".join(lines)


def dump_header(path: str) -> None:
    """Print the header information of one ROM file."""
    with open(path, "rb") as f:
        data = f.read()
    try:
        header = parse_header(data)
    except ValueError as e:
        raise click.ClickException(f"{path}: {e}")
    click.echo(format_header(path, header))
