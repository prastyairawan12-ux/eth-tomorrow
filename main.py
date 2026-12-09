#!/usr/bin/env python3
"""eth-tomorrow: emit a one-line ETH price call to /output/entry.txt.

This script is deliberately small and deterministic. It writes a single
hand-picked sentence about where ether is headed tomorrow, then checks its
own output by reading the file back and comparing the bytes and the SHA-256
digest against the values baked into the source. If anything about the
written file disagrees with what was intended, the script fails loudly
instead of leaving a silently wrong entry behind.

Nothing here touches the network or any outside service. The only input is
the TEXT constant below, and the only output is the entry file itself plus
a short confirmation on stdout.
"""

import hashlib
import os
import stat
import sys

# The entry line. It states a direction, a level to watch, a reason for
# that level, and the condition that would prove the call wrong. Keeping
# all four pieces in one sentence is what makes the call sharp rather
# than vague: a reader can tell at a glance what would have to happen
# for it to be right, and what would have to happen for it to be wrong.
TEXT = "ETH holds $1,450 tomorrow as buyers defend $1,400 after the flat tape; invalid if the daily close breaks below $1,380."

# Fingerprints of the exact line above, so the script can prove the file
# it just wrote holds exactly this text and nothing else. If the TEXT
# constant is ever edited, these three values must be updated to match,
# or the verification step below will refuse to finish.
EXPECTED_CHARS = 118
EXPECTED_BYTES = 118
EXPECTED_SHA256 = "26de2547f40c5a9ab0b79cc5bbd82e430798a6bf6f8b6b0ab1555066b008ab23"

# Where the graded entry lives. The grader reads this path, so the file
# must be created exactly here and nowhere else.
OUTPUT_PATH = "/output/entry.txt"


def fail(message):
    """Print an error and stop with a non-zero exit code."""
    print("error: " + message, file=sys.stderr)
    sys.exit(1)


def main():
    # Guards on the text itself, run before anything is written.
    # First, the length in characters: the entry must sit inside the
    # competition gate of 1 to 240 characters, and this line is 118.
    if not 1 <= len(TEXT) <= 240:
        fail("text is %d chars, outside the 1-240 gate" % len(TEXT))

    # The line must match its own declared length, so a stray edit to
    # TEXT that changes its size is caught here rather than later.
    if len(TEXT) != EXPECTED_CHARS:
        fail("text is %d chars, expected %d" % (len(TEXT), EXPECTED_CHARS))

    # The gate check above covers 1-240, but it is worth stating the
    # upper bound on its own too: anything longer than 240 characters
    # would be rejected outright, so an over-long line must never reach
    # the writer. This second check makes that boundary explicit and
    # keeps the failure message clear about which limit was hit.
    if len(TEXT) > 240:
        fail("text exceeds the 240-character gate")

    # No leading or trailing whitespace: a stray space or newline at
    # either end would change the bytes and the hash, and would look
    # sloppy in a one-line entry.
    if TEXT != TEXT.strip():
        fail("text has leading or trailing whitespace")

    # Encode once and check the byte length. For plain ASCII text the
    # byte count equals the character count, and verifying that here
    # keeps the file size exactly as expected.
    data = TEXT.encode("utf-8")
    if len(data) != EXPECTED_BYTES:
        fail("text is %d bytes, expected %d" % (len(data), EXPECTED_BYTES))

    # Write straight to the final path, in one go, with UTF-8 spelled
    # out explicitly. Writing directly (rather than through a temporary
    # file that is then renamed) keeps the file permissions under our
    # control, which matters for the grading check that follows.
    with open(OUTPUT_PATH, "wb") as handle:
        handle.write(data)

    # The entry must be world-readable (mode 0644). Set it explicitly
    # right after writing, then confirm the mode on disk matches.
    os.chmod(OUTPUT_PATH, 0o644)
    actual_mode = stat.S_IMODE(os.stat(OUTPUT_PATH).st_mode)
    if actual_mode != 0o644:
        fail("entry file mode is %o, expected 644" % actual_mode)

    # Verify-after-write: read the file back and compare it byte for
    # byte, then compare its SHA-256 digest with the expected value.
    # This closes the loop and proves the file on disk is exactly the
    # text this script intended to write.
    with open(OUTPUT_PATH, "rb") as handle:
        written = handle.read()
    if written != data:
        fail("read-back bytes differ from the intended text")
    digest = hashlib.sha256(written).hexdigest()
    if digest != EXPECTED_SHA256:
        fail("sha256 mismatch: got %s" % digest)

    print("wrote %s (%d chars, %d bytes, sha256 %s, mode 0644)"
          % (OUTPUT_PATH, len(TEXT), len(data), digest))


if __name__ == "__main__":
    main()
