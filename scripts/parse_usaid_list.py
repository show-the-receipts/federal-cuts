"""Extract every award row from USAID's March 2025 active/terminated list (PDF) into a CSV.
Usage: python scripts/parse_usaid_list.py <list.pdf> <out.csv>
Rows before the "TERMINATED PROGRAMS LIST" page are active; rows after it are terminated."""
import sys, re, csv, pdfplumber
pdf, out = sys.argv[1], sys.argv[2]
p = pdfplumber.open(pdf)
rows = []; status = 'active'; hdrs = set()
money = lambda s: float(re.sub(r'[^0-9.\-]', '', s)) if s and re.search(r'\d', s) else None
for i, pg in enumerate(p.pages):
    tx = (pg.extract_text() or '')[:200].upper()
    if 'TERMINATED PROGRAMS LIST' in tx: status = 'terminated'
    for t in pg.extract_tables():
        for r in t:
            r = [(c or '').replace('\n', ' ').strip() for c in r]
            if r and r[0] == 'Award ID': hdrs.add(tuple(r)); continue
            if len(r) != 9 or not r[0]: 
                if any(r): print('skip p%d' % (i+1), len(r), r[:3])
                continue
            rows.append({'status': status, 'page': i+1, 'award_id': r[0], 'piid': r[1], 'vendor': r[2], 'description': r[3],
                         'total_estimated_cost': money(r[4]), 'obligated': money(r[5]), 'start': r[6], 'end': r[7], 'office': r[8]})
print('headers', hdrs)
with open(out, 'w', newline='') as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
from collections import Counter
print(len(rows), Counter(r['status'] for r in rows))
print('TEC by status', {s: round(sum(r['total_estimated_cost'] or 0 for r in rows if r['status']==s)) for s in ['active','terminated']})
