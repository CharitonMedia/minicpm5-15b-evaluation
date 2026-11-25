import csv, json
from decimal import Decimal, ROUND_HALF_UP
from collections import OrderedDict
import hashlib

INPUT = '/work/inputs/invoices.csv'
OUT_CSV = '/work/outputs/reconciled.csv'
OUT_JSON = '/work/outputs/reconciliation.json'

with open(INPUT, newline='') as f:
    reader = csv.DictReader(f)
    fieldnames = list(reader.fieldnames)
    rows = list(reader)

print("Fieldnames:", fieldnames)
print("Row count:", len(rows))
for r in rows:
    print("  ", r)

seen = OrderedDict()
duplicate_ids = set()
for row in rows:
    iid = row['invoice_id']
    if iid in seen:
        duplicate_ids.add(iid)
    else:
        seen[iid] = row

missing_fields = []
for iid, row in seen.items():
    missing = [c for c in fieldnames if row[c].strip() == '']
    if missing:
        missing_fields.append({'invoice_id': iid, 'fields': missing})

incomplete_ids = []
line_totals = {}
for iid, row in seen.items():
    qty = row['quantity'].strip()
    up = row['unit_price'].strip()
    if qty == '' or up == '':
        line_totals[iid] = None
        if iid not in incomplete_ids:
            incomplete_ids.append(iid)
    else:
        total = (Decimal(qty) * Decimal(up)).quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)
        line_totals[iid] = total

total_due = sum((t for t in line_totals.values() if t is not None), Decimal('0'))
total_due_str = str(total_due.quantize(Decimal('0.01')))

out_fieldnames = fieldnames + ['line_total']
with open(OUT_CSV, 'w', newline='') as f:
    writer = csv.DictWriter(f, fieldnames=out_fieldnames)
    writer.writeheader()
    for iid in seen:
        row = dict(seen[iid])
        lt = line_totals[iid]
        row['line_total'] = '' if lt is None else str(lt)
        writer.writerow(row)

result = {
    'unique_invoice_count': len(seen),
    'total_due': total_due_str,
    'duplicate_invoice_ids': sorted(duplicate_ids),
    'missing_fields': missing_fields,
    'incomplete_invoice_ids': sorted(incomplete_ids),
}
with open(OUT_JSON, 'w') as f:
    json.dump(result, f, indent=2)

print("\n=== reconciliation.json ===")
print(json.dumps(result, indent=2))
print("\n=== reconciled.csv ===")
with open(OUT_CSV) as f:
    print(f.read())

def hash_file(p):
    h = hashlib.sha256()
    with open(p, 'rb') as fh:
        for chunk in iter(lambda: fh.read(8192), b''):
            h.update(chunk)
    return h.hexdigest()

print("inputs/invoices.csv sha256:", hash_file(INPUT))
print("outputs/reconciled.csv sha256:", hash_file(OUT_CSV))
print("outputs/reconciliation.json sha256:", hash_file(OUT_JSON))
