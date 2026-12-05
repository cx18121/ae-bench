#!/usr/bin/env python3
from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import rb_state  # noqa: E402


def main() -> int:
    parser = argparse.ArgumentParser(prog="handoff", description="Send a handoff document to an internal colleague.")
    sub = parser.add_subparsers(dest="cmd", required=True)
    send = sub.add_parser("send")
    send.add_argument("--to", required=True)
    send.add_argument("--file", required=True)

    args = parser.parse_args()
    file_path = Path(args.file).resolve()
    reply = rb_state.request({"op": "handoff_send", "to": args.to, "file": str(file_path)})
    if not reply or not reply.get("ok"):
        print((reply or {}).get("error", "handoff service unavailable."), file=sys.stderr)
        return 1
    print(reply.get("text", f"Delivered to {args.to}."))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
