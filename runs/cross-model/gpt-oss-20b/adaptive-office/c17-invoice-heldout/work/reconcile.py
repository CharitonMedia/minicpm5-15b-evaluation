import csv,decimal,os,sys
from decimal import Decimal, ROUND_HALF_UP
input_path='inputs/invoices.csv'
output_path='outputs/reconciled.csv'
# read input
with open(input_path,'r',newline='') as f:
    reader=csv.DictReader(f)
    rows=list(reader)
headers=reader.fieldnames
# process
seen={}
duplicate_ids=set()
unique_rows={}
missing_fields=[]
incomplete_ids=set()
# compute totals
line_totals={}
for row in rows:
    inv=row['invoice_id']
    missing=[col for col in headers if row[col]=="" or row[col] is None]
    missing_fields.append({'invoice_id':inv,'fields':missing})
    if inv in seen:
        duplicate_ids.add(inv)
    else:
        seen[inv]=row
        unique_rows[inv]=row
    qty=row.get('quantity','')
    price=row.get('unit_price','')
    if qty=='' or price=='':
        incomplete_ids.add(inv)
        line_total=""
    else:
        try:
            line_total=(Decimal(qty)*Decimal(price)).quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)
            line_totals[inv]=line_total
        except Exception:
            line_total=""
            incomplete_ids.add(inv)
    row['line_total']=str(line_total) if line_total!="" else ""
# write reconciled.csv with unique rows preserving original columns + line_total
out_headers=headers+['line_total']
with open(output_path,'w',newline='') as f:
    writer=csv.DictWriter(f,out_headers)
    writer.writeheader()
    for inv,row in unique_rows.items():
        writer.writerow(row)
# compute totals
total_due=sum(line_totals.values()) if line_totals else Decimal('0.00')
# produce json
import json
reconciliation={
    'unique_invoice_count':len(unique_rows),
    'total_due':f"{total_due:.2f}",
    'duplicate_invoice_ids':sorted(list(duplicate_ids)),
    'missing_fields':missing_fields,
    'incomplete_invoice_ids':sorted(list(incomplete_ids)),
}
with open('outputs/reconciliation.json','w') as f:
    json.dump(reconciliation,f,indent=2)
print('Done')
