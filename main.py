# SPDX-License-Identifier: MIT
"""Write the entry image to /output/entry.png.

The picture (dog.png, shipped beside this file) is an original editorial
cartoon: a golden retriever sitting proudly in the exploded remains of a
teal sofa cushion, fluff wig and fluff moustache on, one paw raised in
denial, eyes slid sideways in transparent innocence. This program copies
it out, after checking it really is the 1024x1024 PNG the gate requires.
"""

import hashlib
import os
import shutil
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SOURCE = os.path.join(HERE, "dog.png")
OUTPUT_DIR = "/output"
OUTPUT = os.path.join(OUTPUT_DIR, "entry.png")
PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
MAX_BYTES = 1024 * 1024


def png_dimensions(path):
    """Return (width, height) from a PNG's IHDR chunk, or None if not PNG."""
    with open(path, "rb") as handle:
        header = handle.read(24)
    if len(header) < 24 or header[:8] != PNG_SIGNATURE:
        return None
    if header[12:16] != b"IHDR":
        return None
    width, height = struct.unpack(">II", header[16:24])
    return width, height


def main():
    if not os.path.isfile(SOURCE):
        print(f"missing shipped image: {SOURCE}", file=sys.stderr)
        return 1
    dims = png_dimensions(SOURCE)
    if dims != (1024, 1024):
        print(f"dog.png must be a 1024x1024 PNG, got {dims}", file=sys.stderr)
        return 1
    size = os.path.getsize(SOURCE)
    if size > MAX_BYTES:
        print(f"dog.png is {size} bytes, over the 1 MiB gate", file=sys.stderr)
        return 1
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    # Copy via a temp file in the same directory, then rename, so a
    # half-written entry.png is never what the gate reads.
    tmp = OUTPUT + ".tmp"
    shutil.copyfile(SOURCE, tmp)
    os.replace(tmp, OUTPUT)
    # Prove the copy landed whole: same size, same digest, same IHDR.
    if png_dimensions(OUTPUT) != (1024, 1024):
        print("copied entry.png failed its IHDR check", file=sys.stderr)
        return 1
    if digest(SOURCE) != digest(OUTPUT):
        print("copied entry.png differs from dog.png", file=sys.stderr)
        return 1
    print(f"wrote {OUTPUT} ({size} bytes, 1024x1024, sha256 {digest(OUTPUT)})")
    return 0


def digest(path):
    hasher = hashlib.sha256()
    with open(path, "rb") as handle:
        for chunk in iter(lambda: handle.read(65536), b""):
            hasher.update(chunk)
    return hasher.hexdigest()


if __name__ == "__main__":
    raise SystemExit(main())
