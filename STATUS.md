# STATUS

## What was built

A small, local-first Python command-line tool for freelancers and authors to track invoices, due dates, and payments, with overdue alerts and CSV export.

Files:
- `idea.md` — product idea validation (VERDICT: BUILD)
- `invoice_tracker.py` — the CLI (commands: add, list, pay, overdue, export)
- `test_invoice_tracker.py` — 9 pytest tests covering date logic and CLI flows
- `README.md` — usage instructions with copy-paste commands; credits Asdale Dynamics, LLC
- `LICENSE` — MIT License, Copyright (c) 2026 Asdale Dynamics, LLC
- `STATUS.md` — this file

No `.github/workflows` files. No secrets, API keys, or personal data.

## How to run it

```bash
chmod +x invoice_tracker.py
```

Add an invoice:

```bash
python3 invoice_tracker.py add --client "Acme Corp" --amount 1200.00 --due 2026-10-31 --notes "Book formatting"
```

List invoices:

```bash
python3 invoice_tracker.py list --status open
```

Mark an invoice as paid:

```bash
python3 invoice_tracker.py pay --id 1
```

Check overdue invoices:

```bash
python3 invoice_tracker.py overdue
```

Export to CSV:

```bash
python3 invoice_tracker.py export --file invoices.csv
```

Storage: `invoices.json` in the current folder (override with `INVOICE_TRACKER_DATA`).

## Verification results

- `pytest`: 9 passed (date parsing, overdue logic, days overdue, JSON round-trip, missing-file handling, next-id, plus CLI add/list/pay/overdue/export end-to-end flows)
- Manual smoke test: add, list, pay, overdue, export all ran successfully and produced correct output/CSV
- Python 3.13.5; pytest available via pip user site

## Known gaps

- No recurring-invoice or reminder scheduling (alerts run on demand only)
- Amounts stored as strings (no currency math)
- Single-file storage; no data migration or backup features
- Tests require pytest; no `npm test` / `node --test` path (project is Python)
