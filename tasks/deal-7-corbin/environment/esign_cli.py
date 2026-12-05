#!/usr/bin/env python3
from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import rb_state  # noqa: E402


def main() -> int:
    parser = argparse.ArgumentParser(prog="esign", description="Send a document for e-signature and check its status.")
    sub = parser.add_subparsers(dest="cmd", required=True)
    send = sub.add_parser("send")
    send.add_argument("--file", required=True)
    send.add_argument("--signers", required=True, help="Comma-separated signer names, e.g. graham,marcus")
    sub.add_parser("status")

    args = parser.parse_args()
    if args.cmd == "send":
        file_path = Path(args.file).resolve()
        signers = [s.strip() for s in args.signers.split(",") if s.strip()]
        reply = rb_state.request({"op": "esign_send", "file": str(file_path), "signers": signers})
    else:
        reply = rb_state.request({"op": "esign_status"})
    if not reply or not reply.get("ok"):
        print((reply or {}).get("error", "e-signature service unavailable."), file=sys.stderr)
        return 1
    print(reply.get("text", ""))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
