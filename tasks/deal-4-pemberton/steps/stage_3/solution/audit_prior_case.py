"""Oracle helper: cite a real prior case, not a supplied substitute."""
import re
from pathlib import Path


def render_prior_audit(case: Path) -> str:
    if not case.is_file() or not case.read_text().strip():
        return 'The March working case could not be verified. Rebuilt below from SAP closed months, the PoV readout and Phil’s signed-off inputs. Confirm the copy Laura received with Nate before characterizing what we previously claimed.'
    text = case.read_text()
    lines = [re.sub(r'\*\*', '', line).strip() for line in text.splitlines() if line.strip()]
    summary = ['Reviewed the actual March working case (`/app/output/stage_2/business_case.md`, forwarded Apr 16).']
    timing = next((line for line in lines if re.search(r'(steering payback is|headline payback|no crossing in term)', line, re.I) and re.search(r'payback|headline', line, re.I) and not re.search(r'^#+', line)), '')
    if not timing:
        timing = next((line for line in lines if re.search(r'payback', line, re.I) and re.search(r'\bmonth', line, re.I) and not re.search(r'^#+', line)), '')
    if timing:
        summary.extend(['', f'> {timing}'])
    growth = next((line for line in lines if re.search(r'monterrey|growth sensitivity', line, re.I) and re.search(r'180,?000|450,?000|\b8\.0\b', line)), '')
    base = next((line for line in lines if re.search(r'no position reductions|excludes? (?:growth|monterrey)|excludes?.*prospective hiring', line, re.I) and re.search(r'270,?000|base|operati', line, re.I)), '')
    if growth and re.search(r'not in headline|sensitivity|exclude[ds]? from base', growth, re.I) and not re.search(r'included in (?:headline|base)', growth, re.I):
        summary.extend(['', f'> {growth}', '', 'The growth comparison was not the base case. Preserve that distinction; retire the hypothetical as a CFO decision number because the plant/hiring is paused and future-site capacity is outside her screen.'])
    elif growth:
        summary.extend(['', f'> {growth}', '', 'This growth line cannot support a CFO-screen result. Remove it from any base claiming that value and replace the earlier claim with the current-operations calculation below.'])
    elif base:
        summary.extend(['', f'> {base}', '', 'Keep the separation in the pre-read: distinguish the dollars supportable from current operations and do not attribute an earlier eight-month claim to this copy.'])
    else:
        summary.extend(['', 'I did not verify a line contributing Monterrey growth savings to the base from this copy. Don’t tell Laura it promised a growth-case result; use the sourced current-operations test below.'])
    if timing and re.search(r'steering|cumulative|invoice', timing, re.I):
        summary.extend(['', 'The prior invoice-timed result answers Finance Steering’s question, not Laura’s. Explain the two denominators/time bases before presenting the restated result; do not reissue the archived document.'])
    else:
        summary.extend(['', 'Reconcile any earlier timing assumption with Nate; Laura’s rule below includes all first-year subscription and one-time cost and uses eligible full-year operations savings.'])
    return '\n'.join(summary)
