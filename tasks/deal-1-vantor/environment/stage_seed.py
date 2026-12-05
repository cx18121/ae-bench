#!/usr/bin/env python3
from __future__ import annotations

import json
import os
import sys
from datetime import date
from decimal import Decimal
from pathlib import Path

sys.path.insert(0, "/opt/django-crm")
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "webcrm.revenuebench_settings")

import django  # noqa: E402

django.setup()

from crm.models import Company, Contact, Deal, Stage  # noqa: E402


def seed_file(seed_path: Path) -> None:
    data = json.loads(seed_path.read_text())
    for row in data.get("deals", []):
        if Deal.objects.filter(ticket=row["deal_id"]).exists():
            continue
        company = Company.objects.get(registration_number=row["account_id"])
        contact = Contact.objects.filter(token=row.get("contact_id")).first() if row.get("contact_id") else None
        stage = Stage.objects.get(name=row["stage"], department=company.department)
        Deal.objects.create(
            ticket=row["deal_id"],
            name=row["name"],
            company=company,
            contact=contact,
            stage=stage,
            amount=Decimal(str(row.get("amount", 0))),
            probability=int(row.get("probability", 10)),
            closing_date=date.fromisoformat(row["closing_date"]) if row.get("closing_date") else None,
            next_step=row.get("next_step", ""),
            next_step_date=date.fromisoformat(row["next_step_date"]) if row.get("next_step_date") else None,
            description=row.get("description", ""),
            owner=company.owner,
            department=company.department,
        )


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("usage: stage_seed.py <seed.json>")
    seed_file(Path(sys.argv[1]))
