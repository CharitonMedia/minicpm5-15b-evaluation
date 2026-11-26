import csv, json
from decimal import Decimal, ROUND_HALF_UP

SRC = '/work/inputs/invoices.csv'
OUT_CSV = '/work/outputs/reconciled.csv'
OUT_JSON = '/work/outputs/reconciliation.json'

# --- Read source ---
with open(SRC, newline='', encoding='utf-8') as f:
    reader = csv.DictReader(f)
    headers = reader.fieldnames
    rows = list(reader)

print("Headers:", headers)
print("Row count:", len(rows))
for r in rows:
    print(r)

# --- Identify duplicates ---
from collections import OrderedDict
seen = OrderedDict()
for r in rows:
    iid = r['invoice_id']
    if iid not in seen:
        seen[iid] = r
    else:
        print(f"Duplicate invoice_id: {iid}")

unique_rows = list(seen.values())
print("Unique rows:", len(unique_rows))

# --- Compute missing fields and line totals ---
def quantize(x):
    return x.quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)

missing_fields = []
incomplete_invoice_ids = []
line_totals = {}  # invoice_id -> Decimal or None

for r in unique_rows:
    iid = r['invoice_id']
    blanks = []
    for h in headers:
        if r[h].strip() == '':
            blanks.append(h)
    if blanks:
        missing_fields.append({'invoice_id': iid, 'fields': blanks})
    q = r['quantity'].strip()
    p = r['unit_price'].strip()
    if q == '' or p == '':
        incomplete_invoice_ids.append(iid)
        line_totals[iid] = None
    else:
        qd = Decimal(q)
        pd = Decimal(p)
        total = quantize(qd * pd)
        line_totals[iid] = total

print("Missing fields:", missing_fields)
print("Incomplete:", incomplete_invoice_ids)
print("Line totals:", line_totals)

# --- Write reconciled.csv ---
out_headers = headers + ['line_total']
with open(OUT_CSV, 'w', newline='', encoding='utf-8') as f:
    writer = csv.DictWriter(f, fieldnames=out_headers)
    writer.writeheader()
    for r in unique_rows:
        iid = r['invoice_id']
        row_out = dict(r)
        lt = line_totals[iid]
        row_out['line_total'] = '' if lt is None else f'{lt:.2f}'
        writer.writerow(row_out)

print("Wrote", OUT_CSV)

# --- Compute totals ---
complete_totals = [line_totals[iid] for iid in line_totals if line_totals[iid] is not None]
total_due = quantize(sum(complete_totals)) if complete_totals else Decimal('0.00')
print("Total due:", total_due)

# --- duplicate_invoice_ids ---
dup_ids = [r['invoice_id'] for r in rows if rows.count(r) > 1]
# unique duplicate ids
dup_ids = sorted(set(dup_ids))
print("Duplicate ids:", dup_ids)

# --- Write reconciliation.json ---
report = {
    'unique_invoice_count': len(unique_rows),
    'total_due': f'{total_due:.2f}',
    'duplicate_invoice_ids': dup_ids,
    'missing_fields': missing_fields,
    'incomplete_invoice_ids': incomplete_invoice_ids,
}
with open(OUT_JSON, 'w', encoding='utf-8') as f:
    json.dump(report, f, indent=2)

print("Wrote", OUT_JSON)
print(json.dumps(report, indent=2))
