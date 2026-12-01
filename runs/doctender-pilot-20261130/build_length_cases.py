"""Build a matched pair with the key filing stamp inside and outside Doc Tender's input cap."""
from pathlib import Path
import json

ROOT=Path(__file__).parent/"fixtures"
HEADER=(
    "FICTIONAL CIRCUIT COURT OF LANTERN COUNTY\n"
    "Oona Brackenvale v. Rowan Greystone. Case XX-029.\n"
    "ORDER AUTHORIZING EXHIBIT INDEX\n"
    "The court authorizes the index below. The docket ledger is reference material for other exhibits.\n"
    "This copy was downloaded from the court filing portal.\n\n"
)
STAMP=(
    "\nSigned by Judge Orin Cedarwell on November 2, 2026.\n"
    "FILED and ENTERED November 6, 2026. Fictional Lantern County Circuit Clerk.\n"
)
TRUTH={"doc_type_slug":"order","doc_date":"2026-11-06","status":"filed","provenance":"court","discovery":None}


def make_body(target):
    entries=[HEADER]
    size=len(HEADER)
    index=1
    while size < target:
        day=index%28+1
        line=(f"Index entry LX-{index:04d}. Other exhibit, not the filing date of this order. "
              f"Reference inventory reviewed October {day}, 2025. The clerk marked the item available for inspection.\n")
        entries.append(line)
        index+=1
        size+=len(line)
    return "".join(entries)+STAMP


def main():
    path=ROOT/"answer-key.json"
    cases=json.loads(path.read_text())
    for identifier,length in (("09-order-stamp-in-window",92000),("10-order-stamp-past-cap",108000)):
        body=make_body(length)
        folder=ROOT/identifier
        folder.mkdir(exist_ok=False)
        filename="exhibit-log.txt"
        for name in (filename,"extracted.md"):
            (folder/name).write_text(body)
        cases.append(dict(id=identifier,kind="txt",filename=filename,client="Oona Brackenvale",
                          matter="Civil Case",truth=TRUTH,parties=["Oona Brackenvale","Rowan Greystone"]))
        print(identifier,len(body),body.index("FILED and ENTERED"))
    path.write_text(json.dumps(cases,indent=2)+"\n")


if __name__=="__main__":
    main()
