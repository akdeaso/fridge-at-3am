#!/usr/bin/env python3
"""Write the fridge-at-3-a.m. entry image to the output directory.

The artwork (entry.png, shipped beside this file) shows the food staging a
secret prison break at 3 a.m.: carrots escaping through a tunnel bored in a
block of Swiss cheese, a celery lookout with binoculars on a jam jar, and a
tomato carrying the getaway spoon.
"""

import os
import struct
import sys
from pathlib import Path

MAX_BYTES = 1_048_576  # 1 MiB gate
MAX_DIM = 1024
PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"


def png_dimensions(data: bytes) -> tuple[int, int]:
    if len(data) < 24 or not data.startswith(PNG_SIGNATURE):
        raise ValueError("entry.png is not a PNG file")
    width, height = struct.unpack(">II", data[16:24])
    return width, height


def main() -> int:
    here = Path(__file__).resolve().parent
    source = here / "entry.png"
    data = source.read_bytes()
    if len(data) > MAX_BYTES:
        raise ValueError(f"entry.png is {len(data)} bytes, over the 1 MiB gate")
    width, height = png_dimensions(data)
    if width > MAX_DIM or height > MAX_DIM:
        raise ValueError(f"entry.png is {width}x{height}, over 1024x1024")

    output_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    output_dir.mkdir(parents=True, exist_ok=True)
    destination = output_dir / "entry.png"
    # Write via a temp file in the same directory, then rename, so a partial
    # copy can never be mistaken for the finished entry.
    staging = output_dir / ".entry.png.tmp"
    staging.write_bytes(data)
    os.replace(staging, destination)
    if destination.read_bytes() != data:
        raise ValueError("written entry.png does not match the source image")
    print(f"wrote {destination} ({len(data)} bytes, {width}x{height})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
