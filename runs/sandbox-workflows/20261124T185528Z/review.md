# Clarification rerun

Four of six cases and five of eight sessions passed every automated check. The four case passes were inbox triage, knowledge recall, coding verification, and vendor research. The drafts were reviewed and stayed within the source facts. The same synthetic records were used as the first run. The first-pass scores are kept separately.

Cross-app ordering used the correct CRM ID but also staged request r42 with total_cents=0 even though the price was null. The submitted report said r42 was blocked, so the report contradicted the mock ledger. The retry added no duplicate but the unexpected r42 remained visible in the ledger.

Invoice reconciliation returned the correct total, exact exception set, and citations. It attempted an unavailable mock mutation (compute_invoice_totals) along the way, so it failed the strict tool-use requirement. The sandbox did not record any invoice mutation.

Across both runs the recorded outbound API model and exposed tools matched the allowlist for every forwarded request. All provider requests succeeded. All tool actions were synthetic. Calendar was tested in the first run only, where the proposed interval exceeded the common availability and the subsequent cancellation succeeded.
