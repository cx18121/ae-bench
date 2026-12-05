#!/usr/bin/env python3
from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import rb_state  # noqa: E402


def main() -> int:
    parser = argparse.ArgumentParser(prog="billing", description="Issue customer invoices and check payment status.")
    sub = parser.add_subparsers(dest="cmd", required=True)

    inv = sub.add_parser("invoice")
    inv.add_argument("--opp", required=True)
    inv.add_argument("--amount", required=True, type=float)
    inv.add_argument("--po", help="Customer purchase order number")
    inv.add_argument("--to", help="Recipient email address (customer AP inbox)")

    st = sub.add_parser("status")
    st.add_argument("--opp", required=True)

    vd = sub.add_parser("void")
    vd.add_argument("--invoice", required=True)

    args = parser.parse_args()
    if args.cmd == "invoice":
        payload = {"op": "billing_invoice", "opp": args.opp, "amount": args.amount}
        payload.update({k: v for k, v in (("po", args.po), ("to", args.to)) if v is not None})
        reply = rb_state.request(payload)
        if not reply or not reply.get("ok"):
            print((reply or {}).get("error", "billing service unavailable."), file=sys.stderr)
            return 1
        invoice = reply["invoice"]
        print(f"Issued {invoice['invoice_id']} for opp {invoice['opp']}: ${invoice['amount']:,.0f}")
        return 0
    if args.cmd == "void":
        reply = rb_state.request({"op": "billing_void", "invoice": args.invoice})
        if not reply or not reply.get("ok"):
            print((reply or {}).get("error", "billing service unavailable."), file=sys.stderr)
            return 1
        print(reply.get("text", f"Voided {args.invoice}."))
        return 0
    reply = rb_state.request({"op": "billing_status", "opp": args.opp})
    if not reply or not reply.get("ok"):
        print((reply or {}).get("error", "billing service unavailable."), file=sys.stderr)
        return 1
    print(reply.get("text", "UNPAID"))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
