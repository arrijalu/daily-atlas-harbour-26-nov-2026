#!/usr/bin/env python3
"""Deploy the finished broadsheet into the make.fun output directory.

The competition bundles whatever lands in $MAKEFUN_OUTPUT_DIR (default
/output) as the entry.  The repo already contains the rendered page at
entry.png, so this script's only job is to put a byte-identical copy
there, safely:

  * validate the source (PNG magic, 1024x1024, <= 1 MiB) before touching
    the output directory at all,
  * write to a temporary file *inside* the destination directory so the
    final rename is atomic on the same filesystem,
  * chmod the staged file 0644 before the rename, so the entry is never
    momentarily world-unreadable or group-writable,
  * validate the staged file again (same checks) and only then
    os.replace() it into place,
  * exit non-zero with a clear one-line message on any failure.

Standard library only: the deployment path must not depend on Pillow or
numpy being installed in the runtime that runs this.
"""

import os
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "entry.png")
OUT_NAME = "entry.png"
DEST_DIR = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"

W = H = 1024
MAX_BYTES = 1024 * 1024
PNG_MAGIC = b"\x89PNG\r\n\x1a\n"

MODE = 0o644


class DeployError(Exception):
    """A failure we can explain to the operator in one line."""


def png_size(path):
    """Return (width, height) from a PNG's IHDR, or raise DeployError.

    Deliberately hand-parsed: the entry must be validated on a machine that
    has no imaging libraries, so we check the signature, the first chunk
    type and the two big-endian 32-bit dimensions ourselves.  The signature
    alone is not enough -- a truncated or renamed file can carry it.
    """
    try:
        size = os.path.getsize(path)
    except OSError as exc:
        raise DeployError("%s: cannot stat (%s)" % (path, exc))
    if size > MAX_BYTES:
        raise DeployError("%s: %d bytes exceeds the %d byte limit"
                          % (path, size, MAX_BYTES))
    with open(path, "rb") as fh:
        head = fh.read(24)
    if len(head) < 24 or head[:8] != PNG_MAGIC:
        raise DeployError("%s: not a PNG (bad signature)" % path)
    # Bytes 8..16 are the first chunk's length and type; IHDR must come first.
    if head[12:16] != b"IHDR":
        raise DeployError("%s: first chunk is %r, expected IHDR"
                          % (path, head[12:16]))
    w = int.from_bytes(head[16:20], "big")
    h = int.from_bytes(head[20:24], "big")
    return w, h


def check(path, label):
    """Validate one PNG against the competition's hard requirements."""
    if not os.path.isfile(path):
        raise DeployError("%s: %s is missing" % (path, label))
    w, h = png_size(path)
    if (w, h) != (W, H):
        raise DeployError("%s: %dx%d, expected %dx%d" % (path, w, h, W, H))
    n = os.path.getsize(path)
    if n == 0:
        raise DeployError("%s: %s is empty" % (path, label))
    return n


def deploy():
    """Copy SRC to DEST_DIR/OUT_NAME atomically and return the final path."""
    src_bytes = check(SRC, "bundled entry")

    try:
        os.makedirs(DEST_DIR, exist_ok=True)
    except OSError as exc:
        raise DeployError("%s: cannot create output directory (%s)"
                          % (DEST_DIR, exc))
    if not os.path.isdir(DEST_DIR):
        raise DeployError("%s: not a directory" % DEST_DIR)

    dest = os.path.join(DEST_DIR, OUT_NAME)

    # Stage inside the destination directory: same filesystem, so the
    # rename below cannot degrade into a copy that leaves a half-written
    # entry visible to the bundler.
    fd, tmp = tempfile.mkstemp(prefix=".%s." % OUT_NAME, suffix=".tmp",
                              dir=DEST_DIR)
    try:
        with os.fdopen(fd, "wb") as out, open(SRC, "rb") as inp:
            while True:
                chunk = inp.read(65536)
                if not chunk:
                    break
                out.write(chunk)
            out.flush()
            os.fsync(out.fileno())

        # Permissions are set on the staged file, never after the rename:
        # the entry is correct the instant it becomes visible.
        os.chmod(tmp, MODE)

        staged_bytes = check(tmp, "staged entry")
        if staged_bytes != src_bytes:
            raise DeployError("%s: staged copy is %d bytes, source is %d"
                              % (tmp, staged_bytes, src_bytes))

        os.replace(tmp, dest)
    except BaseException:
        # Nothing half-formed may survive a failure.
        try:
            os.unlink(tmp)
        except OSError:
            pass
        raise

    # Post-flight on the real path, with the mode the bundler will see.
    final_bytes = check(dest, "deployed entry")
    mode = os.stat(dest).st_mode & 0o777
    if mode != MODE:
        raise DeployError("%s: mode %04o, expected %04o"
                          % (dest, mode, MODE))
    return dest, final_bytes, mode


def main(argv):
    if len(argv) > 1:
        sys.stderr.write("usage: main.py   (no arguments; the output "
                         "directory comes from $MAKEFUN_OUTPUT_DIR)\n")
        return 2
    try:
        dest, n, mode = deploy()
    except DeployError as exc:
        sys.stderr.write("deploy failed: %s\n" % exc)
        return 1
    except OSError as exc:
        sys.stderr.write("deploy failed: %s\n" % exc)
        return 1
    sys.stdout.write("deployed %s  %d bytes  mode %04o  %dx%d\n"
                     % (dest, n, mode, W, H))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
