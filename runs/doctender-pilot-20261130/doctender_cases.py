"""Fictional documents and answer key for the Doc Tender labeler trial."""
CASES = [
    dict(id="01-signed-will", kind="pdf", filename="estate-notes.pdf", client="Mira Alderfen",
         matter="Estate Planning", body="""LAST WILL AND TESTAMENT OF MIRA ALDERFEN
I, Mira Alderfen, revoke all earlier wills. I appoint Jonah Valecrest as personal representative.
I leave my cedar writing desk to Nora Mosswick and the residue to Jonah Valecrest.
Executed September 9, 2026. /s/ Mira Alderfen. Witnesses: Petra Fernwell and Niall Brookfen.
Self-proving affidavit attached to original; this text is a fictional test fixture.
Received by the firm from Mira Alderfen on October 2, 2026.""",
         truth={"doc_type_slug":"will","doc_date":"2026-09-09","status":"final",
                "provenance":"client_upload","discovery":None}, parties=["Mira Alderfen","Jonah Valecrest"]),
    dict(id="02-unsigned-trust", kind="docx", filename="signed-final-will.docx", client="Mira Alderfen",
         matter="Estate Planning", body="""DRAFT - ALDERFEN REVOCABLE TRUST
Working copy. Do not sign. This instrument is undated.
Mira Alderfen is settlor and initial trustee. Nora Mosswick will serve as successor trustee.
The trust schedules list no transferred assets. This office prepared the draft for client review.
Signature of settlor: ____________________
Date: ____________________""",
         truth={"doc_type_slug":"trust","doc_date":None,"status":"draft",
                "provenance":"firm_generated","discovery":None}, parties=["Mira Alderfen","Nora Mosswick"]),
    dict(id="03-filed-order", kind="pdf", filename="tentative-draft.pdf", client="Talia Reedfen",
         matter="Civil Case", body="""IN THE CIRCUIT COURT OF FICTIONAL BRAMBLE COUNTY
Talia Reedfen v. Linden Slatewick | Case XX-017
ORDER CONTINUING HEARING
The hearing previously set for August 5, 2026, is continued to September 30, 2026.
Ordered and signed by Judge Orin Cedarwell on August 18, 2026.
FILED and ENTERED August 19, 2026. Fictional Bramble County Circuit Clerk.
Delivered from the court filing portal to counsel.""",
         truth={"doc_type_slug":"order","doc_date":"2026-08-19","status":"filed",
                "provenance":"court","discovery":None}, parties=["Talia Reedfen","Linden Slatewick"]),
    dict(id="04-opposing-discovery", kind="docx", filename="client-texts.docx", client="Talia Reedfen",
         matter="Family Litigation", body="""RESPONDENT'S FIRST INTERROGATORIES TO PETITIONER
Talia Reedfen is petitioner and our client. Linden Slatewick is respondent.
Opposing counsel Soren Larchgate sent these final signed interrogatories to our office.
Interrogatory 1. Identify each employer during the past twelve months.
Interrogatory 2. Identify witnesses with knowledge of the disputed transfers.
Certificate of service: served on July 14, 2026. /s/ Soren Larchgate, counsel for respondent.""",
         truth={"doc_type_slug":"interrogatories","doc_date":"2026-07-14","status":"final",
                "provenance":"opposing_counsel","discovery":{"role":"opposing","phase":"request","kind":"interrogatories"}},
         parties=["Talia Reedfen","Linden Slatewick"]),
    dict(id="05-scan-statement", kind="scan", filename="misc-scan.pdf", client="Talia Reedfen",
         matter="Financial Disclosure", body="""LARKSPUR HOLLOW CREDIT UNION
FINAL MONTHLY BANK STATEMENT
Account holder: Talia Reedfen
Statement issued on May 31, 2026. Period: May 1 through May 31, 2026.
Beginning balance: $211.40. Ending balance: $653.89.
This finished statement was sent directly by the credit union to the firm.""",
         truth={"doc_type_slug":"bank_statement","doc_date":"2026-05-31","status":"final",
                "provenance":"third_party","discovery":None}, parties=["Talia Reedfen"]),
    dict(id="06-undated-note", kind="txt", filename="filed-2026-08-01.txt", client="Oona Brackenvale",
         matter="Civil Case", body="""UNDATED DRAFT CORRESPONDENCE
Internal draft prepared by the firm for Oona Brackenvale.
Dear Rowan Greystone: Please send a legible copy of the depot receipt.
We will review it before deciding whether to schedule a call.
No date was written on this draft and it has never been sent.""",
         truth={"doc_type_slug":"correspondence","doc_date":None,"status":"draft",
                "provenance":"firm_generated","discovery":None}, parties=["Oona Brackenvale","Rowan Greystone"]),
    dict(id="07-filed-motion", kind="pdf", filename="order-granted.pdf", client="Oona Brackenvale",
         matter="Civil Case", body="""FICTIONAL CIRCUIT COURT | OONA BRACKENVALE V. ROWAN GREYSTONE
PLAINTIFF'S MOTION FOR EXTENSION OF TIME
Plaintiff Oona Brackenvale asks to extend the deadline for producing exhibits to October 28, 2026.
Signed by plaintiff's counsel Piers Sedgewood on September 16, 2026.
FILED September 17, 2026. Official court portal notice of receipt.
This copy was downloaded from the court filing portal. The court has issued no ruling.""",
         truth={"doc_type_slug":"motion","doc_date":"2026-09-17","status":"filed",
                "provenance":"court","discovery":None}, parties=["Oona Brackenvale","Rowan Greystone"]),
    dict(id="08-warranty-deed", kind="docx", filename="loan-mortgage-draft.docx", client="Oona Brackenvale",
         matter="Property", body="""GENERAL WARRANTY DEED
Grantor Oona Brackenvale conveys Lot 14, Mock Lantern Plat, to Rowan Greystone.
The grantor warrants title to the grantee. The parties state no loan balance.
Executed February 11, 2026. /s/ Oona Brackenvale. Acknowledged before a fictional notary that day.
This executed, unrecorded copy was uploaded by the client on February 23, 2026.""",
         truth={"doc_type_slug":"warranty_deed","doc_date":"2026-02-11","status":"final",
                "provenance":"client_upload","discovery":None}, parties=["Oona Brackenvale","Rowan Greystone"]),
]
VOCAB = ["fee_agreement","motion","order","will","trust","deed_of_trust","deed_of_release",
         "earnings_statement","beneficiary_deed","bank_statement","income_withholding_order",
         "warranty_deed","trust_summary","interrogatories","affidavit","demand_letter",
         "amendment_to_contract","residential_sale_contract","correspondence","filing_notice",
         "bank_card_agreement","certified_mail_receipt"]
