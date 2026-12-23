import click

from .hdr.dump import dump_header
from .hdr.gen import gen_header


@click.group()
def cli():
    """Cartridge SDK CLI entry"""


@cli.group()
def hdr():
    """Cartridge header interface"""


@hdr.command()
@click.argument("gba_files", nargs=-1, type=click.Path(exists=True, dir_okay=False))
def dump(gba_files):
    """dump / display cartridge header information"""
    for path in gba_files:
        dump_header(path)


@hdr.command()
@click.option(
    "-b",
    "--binary",
    "binary",
    required=True,
    type=click.Path(exists=True, dir_okay=False),
    help="input binary file",
)
@click.option(
    "-o",
    "--output",
    "output",
    required=True,
    type=click.Path(dir_okay=False),
    help="output filename",
)
@click.option(
    "-n",
    "--name",
    "name",
    default=None,
    help="internal cartridge name (default: filename)",
)
def gen(binary, output, name):
    """header generation"""
    gen_header(binary, output, name)
