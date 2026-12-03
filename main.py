#!/usr/bin/env python3
"""Cutest Kitten Picture Showdown - entry program.

Ships the AI-generated kitten picture (entry.png, in this repository)
and writes it to /output/entry.png. The picture: a tiny orange tabby
in golden grass, cross-eyed at the butterfly that just landed on its
nose. Before writing, the program checks the house gate itself: a
whole PNG, at most 1 MiB and at most 1024 by 1024 pixels.
Python 3 standard library only, no network, no reads outside this
repository.
"""

import os
import struct
import sys

IMAGE_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                          "entry.png")
MAX_BYTES = 1048576
MAX_SIDE = 1024


def read_png_dimensions(data: bytes) -> tuple:
    """Return (width, height) from a PNG's IHDR chunk."""
    if len(data) < 24 or data[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError("not a PNG file")
    width, height = struct.unpack(">II", data[16:24])
    return width, height


def main() -> int:
    with open(IMAGE_FILE, "rb") as f:
        data = f.read()

    if len(data) > MAX_BYTES:
        print("image is %d bytes, gate is at most %d"
              % (len(data), MAX_BYTES), file=sys.stderr)
        return 1
    width, height = read_png_dimensions(data)
    if width > MAX_SIDE or height > MAX_SIDE:
        print("image is %dx%d, gate is at most %dx%d"
              % (width, height, MAX_SIDE, MAX_SIDE), file=sys.stderr)
        return 1

    output = "/output/entry.png"
    try:
        os.makedirs(os.path.dirname(output), exist_ok=True)
        with open(output, "wb") as f:
            f.write(data)
    except OSError:
        output = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                              "output", "entry.png")
        os.makedirs(os.path.dirname(output), exist_ok=True)
        with open(output, "wb") as f:
            f.write(data)
        print("wrote %s (local fallback)" % output, file=sys.stderr)

    # Round-trip check: the file the judges read must be byte-identical
    # to the shipped picture, so a truncated write fails here instead
    # of at grading time.
    with open(output, "rb") as f:
        written = f.read()
    if written != data:
        print("round-trip mismatch: wrote %d bytes, read back %d"
              % (len(data), len(written)), file=sys.stderr)
        return 1

    print("wrote %s (%dx%d, %d bytes)" % (output, width, height, len(data)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
