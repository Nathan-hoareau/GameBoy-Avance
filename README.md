# GameBoy-Avance

Bare-metal GBA unikernel project: kernel, SDK and hardware diagnostic ROM.

## Project status

- **Day 1**: set up the environment and the project.
- **Day 2**: `cartridge` SDK created (`hdr dump` and `hdr gen` work).
- **Day 3 and later**: to come.

The project follows the Kickoff schedule.

## Layout

```
sdk/                Python SDK for the project
  cartridge/
    cli.py          Click entry point (groups cli, hdr)
    hdr/
      header.py     GBA header constants, Nintendo logo, checksum
      dump.py       read and print a header
      gen.py        build a header
  pyproject.toml    `cartridge` package configuration
  requirements.txt  Python dependencies (Click)
```

## Requirements

- Python 3.14
- Click

SDK install (from the project root, inside a virtual environment):

```bash
pip install -e sdk
```

## Usage

With the SDK installed:

```bash
# Help
cartridge --help
cartridge hdr --help
cartridge hdr dump --help
cartridge hdr gen --help

# Print a ROM header
cartridge hdr dump game.gba

# Build a ROM by adding a header to a binary file
cartridge hdr gen -b body.bin -o demo.gba -n "MY DEMO GAME"

# Check the generated header
cartridge hdr dump demo.gba
```

`hdr gen` options:

| Option | Role |
|---|---|
| `-b, --binary FILE` | input binary file (required) |
| `-o, --output FILE` | .gba output file (required) |
| `-n, --name TEXT` | internal cartridge name (12 chars max, default: output filename) |

The generated header contains: entry point `b 0xc0`, Nintendo logo, 12-character title, game code `AGBE`, maker code `00`, fixed value `96h`, zeroed reserved bytes, and a computed checksum.

## Checks

There are no automated tests yet. Manual tests already passed:

- `hdr dump` on a reference ROM (Pokémon FireRed): all fields `valid`, title `POKEMON FIRE`, code `BPRF`, checksum `67 / 67`.
- `hdr gen` then `hdr dump` on a test file: all fields `valid`, matching checksum, size = 192 bytes (header) + source file size.
- `hdr dump` on a too-short file: clean error and exit code 1.

## Project constraints

- The bare-metal project uses GCC only, with no library.
- The SDK uses Python and Click.
- Multiboot ROMs are not supported.
