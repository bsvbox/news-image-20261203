#!/usr/bin/env python3
"""Write the 3 December 2026 world-news image to /output/entry.png.

Standard library only. The image is drawn by generate_image.py from
stories.json and stored in this repository as entry.png; this program
copies it, byte for byte, to the output directory the grader provides.
No network, no clock, no randomness: two runs write identical bytes.

Run:  python3 main.py        (uses MAKEFUN_OUTPUT_DIR, else ./out)
"""
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SOURCE = os.path.join(HERE, "entry.png")


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or os.path.join(HERE, "out")
    os.makedirs(out_dir, exist_ok=True)
    dest = os.path.join(out_dir, "entry.png")
    shutil.copyfile(SOURCE, dest)
    size = os.path.getsize(dest)
    if size > 1048576:
        sys.exit("entry.png is over 1 MiB: %d bytes" % size)
    with open(SOURCE, "rb") as fh:
        src = fh.read()
    with open(dest, "rb") as fh:
        copied = fh.read()
    if copied != src:
        sys.exit("copy differs from source")
    print("wrote %s (%d bytes)" % (dest, size))


if __name__ == "__main__":
    main()
