#!/usr/bin/env python3
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import rb_state  # noqa: E402


def main() -> int:
    if len(sys.argv) < 2 or sys.argv[1] in ("-h", "--help"):
        print('Usage: ask <name> "<message>"  |  ask --list')
        return 0
    if sys.argv[1] in ("--list", "list"):
        reply = rb_state.request({"op": "people"})
        print((reply or {}).get("text", "ask service unavailable."))
        return 0 if reply else 1
    name = sys.argv[1]
    message = " ".join(sys.argv[2:]).strip() or "Hello"
    reply = rb_state.request({"op": "ask", "name": name, "message": message})
    if not reply:
        print("ask: message service unavailable.", file=sys.stderr)
        return 1
    print(reply.get("text", "No response."))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
