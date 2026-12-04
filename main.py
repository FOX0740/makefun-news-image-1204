"""Copy the pre-built front-page image to the grader's output directory.

The entry image (entry.png) sits beside this file in the repository: a
1024x1024 newspaper front page summing up Friday 4 December 2026 —
Kyiv, the Nvidia Senate hearing, India's women's reservation bills,
Kim Jong Un's return from China, the UN hunger appeal for Africa, and
France's hottest year on record.

The program runs with no network and uses only the Python standard
library, so it copies the image to /output/entry.png (or the directory
named by MAKEFUN_OUTPUT_DIR). Copying the same file twice makes both
runs byte-identical by construction. Before copying it checks the gate
limits the kit states: a PNG of at most 1 MiB and at most 1024x1024
pixels, read from the PNG signature and IHDR chunk.
"""
import os
import shutil
import struct

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "entry.png")

OUT_DIR = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
DST = os.path.join(OUT_DIR, "entry.png")

MAX_BYTES = 1_048_576
MAX_WIDTH = 1024
MAX_HEIGHT = 1024


def check_gate(path):
    """Refuse (loudly) an image past the kit's gate limits."""
    size = os.path.getsize(path)
    if size > MAX_BYTES:
        raise RuntimeError(f"entry.png is {size} bytes (max {MAX_BYTES})")
    with open(path, "rb") as fh:
        head = fh.read(33)
    if head[:8] != b"\x89PNG\r\n\x1a\n" or head[12:16] != b"IHDR":
        raise RuntimeError("entry.png is not a PNG")
    width, height = struct.unpack(">II", head[16:24])
    if width > MAX_WIDTH or height > MAX_HEIGHT:
        raise RuntimeError(
            f"entry.png is {width}x{height} (max {MAX_WIDTH}x{MAX_HEIGHT})"
        )
    return size, width, height


size, width, height = check_gate(SRC)
os.makedirs(OUT_DIR, exist_ok=True)
shutil.copyfile(SRC, DST)
# Verify the copy itself, not just the source: re-read the destination
# and check its PNG signature, IHDR dimensions and byte size match.
dsize, dwidth, dheight = check_gate(DST)
if (dsize, dwidth, dheight) != (size, width, height):
    raise RuntimeError(
        f"copied entry.png mismatch: {dsize} bytes {dwidth}x{dheight} "
        f"(source {size} bytes {width}x{height})"
    )
print(f"wrote {DST} {size} bytes ({width}x{height})")
