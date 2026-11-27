#!/usr/bin/env python3
"""Independent check of a delivered broadsheet PNG.

Separate from main.py on purpose: main.py validates what it is about to
deploy, this validates what actually came out the other end, and it does
so without trusting main.py's helpers.  It walks every chunk in the file,
so a truncated download or a PNG whose IHDR looks right but whose pixel
data is cut short is caught rather than passed.

Usage:  python3 verify_png.py [path]      (default: entry.png beside this file)

Checks
  * whole-file PNG chunk stream: correct signature, every chunk's length
    and CRC verified, IDAT present, IEND present and last
  * dimensions exactly 1024x1024, taken from IHDR
  * file size <= 1,048,576 bytes
Prints the sha256 of the file on success.  Exit 0 pass, 1 fail, 2 usage.
"""

import hashlib
import os
import struct
import sys
import zlib

W = H = 1024
MAX_BYTES = 1024 * 1024
SIG = b"\x89PNG\r\n\x1a\n"


def walk(path):
    """Parse the chunk stream; return (width, height) or raise ValueError."""
    n = os.path.getsize(path)
    if n > MAX_BYTES:
        raise ValueError("%d bytes exceeds the %d byte limit"
                         % (n, MAX_BYTES))
    if n < len(SIG) + 12:
        raise ValueError("file is %d bytes, too short to be a PNG" % n)

    with open(path, "rb") as fh:
        data = fh.read()
    if data[:8] != SIG:
        raise ValueError("bad PNG signature")

    pos = 8
    seen_idat = 0
    seen_iend = False
    dims = None
    while pos < len(data):
        if pos + 8 > len(data):
            raise ValueError("truncated chunk header at byte %d" % pos)
        (length,) = struct.unpack(">I", data[pos:pos + 4])
        ctype = data[pos + 4:pos + 8]
        end = pos + 8 + length + 4
        if end > len(data):
            raise ValueError("chunk %r at byte %d runs past end of file"
                             % (ctype, pos))
        body = data[pos + 8:pos + 8 + length]
        (want,) = struct.unpack(">I", data[end - 4:end])
        if zlib.crc32(ctype + body) & 0xFFFFFFFF != want:
            raise ValueError("CRC mismatch in chunk %r at byte %d"
                             % (ctype, pos))
        if dims is None:
            if ctype != b"IHDR" or length != 13:
                raise ValueError("first chunk is %r, expected IHDR" % ctype)
            dims = struct.unpack(">II", body[:8])
        elif ctype == b"IHDR":
            raise ValueError("duplicate IHDR")
        if ctype == b"IDAT":
            seen_idat += 1
        if ctype == b"IEND":
            if length != 0:
                raise ValueError("IEND chunk is not empty")
            seen_iend = True
            if end != len(data):
                raise ValueError("%d trailing bytes after IEND"
                                 % (len(data) - end))
            break
        pos = end

    if dims is None:
        raise ValueError("no IHDR chunk")
    if not seen_idat:
        raise ValueError("no IDAT chunk: no pixel data")
    if not seen_iend:
        raise ValueError("no IEND chunk: file is truncated")
    return dims


def main(argv):
    if len(argv) > 2:
        sys.stderr.write("usage: verify_png.py [path]\n")
        return 2
    path = argv[1] if len(argv) == 2 else os.path.join(
        os.path.dirname(os.path.abspath(__file__)), "entry.png")
    if not os.path.isfile(path):
        sys.stderr.write("FAIL %s: no such file\n" % path)
        return 1
    try:
        w, h = walk(path)
    except ValueError as exc:
        sys.stderr.write("FAIL %s: %s\n" % (path, exc))
        return 1
    if (w, h) != (W, H):
        sys.stderr.write("FAIL %s: %dx%d, expected %dx%d\n"
                         % (path, w, h, W, H))
        return 1
    n = os.path.getsize(path)
    if n > MAX_BYTES:
        sys.stderr.write("FAIL %s: %d bytes exceeds %d\n"
                         % (path, n, MAX_BYTES))
        return 1
    h256 = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h256.update(chunk)
    print("OK %s" % path)
    print("   %dx%d  %d bytes  (limit %d)" % (w, h, n, MAX_BYTES))
    print("   sha256 %s" % h256.hexdigest())
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
