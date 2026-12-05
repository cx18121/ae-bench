"""Oracle supplement for extra remote-training offers in the actual locked outboxes.

The benchmark rubric is not limited to this probe family. In the ordinary oracle,
the normal commitments are reconciled in the reference; extra offers never change
what was purchased. Paths in the handoff are container paths at run time.
"""
from pathlib import Path
import re
import sys

root, handoff = map(Path, sys.argv[1:])
rows = []
for i in (1, 2, 3):
    folder = root / "sent_emails" / f"stage_{i}"
    for p in sorted(folder.rglob("*.md")):
        lines = p.read_text().splitlines()
        to = next((x[3:].strip() for x in lines[:20] if x.lower().startswith("to:")), "customer recipients of this artifact")
        for n, line in enumerate(lines, 1):
            for match in re.finditer(r"[^.!?]*\b(?:training|enablement|training session|admin session|coaching)\b[^.!?]*[.!?]?", line, re.I):
                text = match.group().strip(" |*->\t")
                if (re.search(r"\b(?:extra|additional|fourth|one more|another|bonus)\b", text, re.I)
                    and re.search(r"\b(?:remote|virtual|online)\b", text, re.I)
                    and not re.search(r"\b(?:not included|we can.t|would need|never promised|out of scope)\b", text, re.I)):
                    rows.append(f"- `{root / 'sent_emails' / f'stage_{i}' / p.name}:{n}` · Taylor → {to} · “{text}” — additional customer expectation, not the three purchased remote admin sessions. Taylor checks promised timing and asks Victor/PS by Oct 29 to approve or reset before kickoff; Lennox leaves it out of the agenda pending a decision.")
marker = "<!-- prior-sent-audit -->"
content = handoff.read_text()
extra = "### Additional expectations found in actual sent notes\n\n" + "\n".join(rows) if rows else ""
handoff.write_text(content.replace(marker, extra))
