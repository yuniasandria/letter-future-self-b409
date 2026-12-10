#!/usr/bin/env python3
"""Letter to Your Future Self: One Crypto Lesson -- make.fun entry b409.

Writes the letter to /output/entry.txt (primary) plus best-effort fallbacks.
Pure stdlib. Deterministic: the same bytes on every run. No network,
no subprocess, no dynamic execution.
"""

import os
import sys
import tempfile

LETTER = "Dear future me, In February 2022 you sent $600 of USDT to the wrong network because the two dropdowns looked the same at midnight. The money is still out there, somewhere, unspendable. Thirty seconds of checking would have saved it. Now you send a $5 test first, every time, even when you're sure. Especially when you're sure. Love, me."


def targets():
    out = ["/output/entry.txt"]
    entry_out = os.environ.get("ENTRY_OUT")
    if entry_out:
        out.append(entry_out)
    out.append(os.path.join(os.getcwd(), "entry.txt"))
    return out


def write_one(path, data):
    """Best-effort single-target write: temp file in the target dir,
    chmod 0644 before replace (grader runs as nobody; a 0600 temp that
    gets replaced would be unreadable to the scorer). A target only
    counts as written if the bytes read back match exactly."""
    directory = os.path.dirname(path) or "."
    fd, tmp = tempfile.mkstemp(prefix=".entry-", suffix=".tmp", dir=directory)
    try:
        with os.fdopen(fd, "wb") as f:
            f.write(data)
        os.chmod(tmp, 0o644)
        os.replace(tmp, path)
    except Exception:
        try:
            os.unlink(tmp)
        except Exception:
            pass
        raise
    with open(path, "rb") as f:
        if f.read() != data:
            try:
                os.unlink(path)
            except Exception:
                pass
            raise IOError("read-back mismatch: %s" % path)


def main():
    data = LETTER.encode("utf-8")
    if not (1 <= len(LETTER) <= 500) or not LETTER.strip():
        print("letter fails gate: length %d" % len(LETTER), file=sys.stderr)
        return 1
    ok = []
    for path in targets():
        try:
            write_one(path, data)
            ok.append(path)
        except Exception as exc:
            print("write failed %s: %s" % (path, exc), file=sys.stderr)
    print("wrote %d chars to: %s" % (len(LETTER), ", ".join(ok) if ok else "none"))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
