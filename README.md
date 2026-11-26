# Invoice Due Date Tracker CLI

A small, local-first Python command-line tool for freelancers and authors to track invoices, due dates, and payments, with overdue alerts and CSV export. Built and published by Asdale Dynamics, LLC.

## Who this is for

Freelancers, indie authors, and one-person small businesses who invoice clients directly and want due-date tracking without a full accounting suite, monthly fees, online accounts, or API keys.

## Features

- Add invoices with client, amount, due date, currency, and notes
- List open, paid, or all invoices
- Mark invoices as paid (with optional payment date)
- See which invoices are overdue and by how many days
- Export all invoices to CSV (handy for tax prep or bookkeeping)
- Local JSON storage on your machine — no cloud, no keys, no sign-up

## Usage

Make the script executable and run it with Python 3:

```bash
chmod +x invoice_tracker.py
```

Add an invoice (due date in YYYY-MM-DD format):

```bash
python3 invoice_tracker.py add --client "Acme Corp" --amount 1200.00 --due 2026-10-31 --notes "Book formatting"
```

List all invoices:

```bash
python3 invoice_tracker.py list
```

List only open invoices:

```bash
python3 invoice_tracker.py list --status open
```

Mark an invoice as paid:

```bash
python3 invoice_tracker.py pay --id 1
```

Mark an invoice as paid with a specific payment date:

```bash
python3 invoice_tracker.py pay --id 1 --paid 2026-11-05
```

Check for overdue invoices (defaults to today):

```bash
python3 invoice_tracker.py overdue
```

Check overdue status as of a specific date:

```bash
python3 invoice_tracker.py overdue --asof 2026-11-01
```

Export invoices to CSV:

```bash
python3 invoice_tracker.py export --file invoices.csv
```

Storage lives in `invoices.json` in the current folder. Set `INVOICE_TRACKER_DATA` to use a different path:

```bash
INVOICE_TRACKER_DATA=/path/to/my_invoices.json python3 invoice_tracker.py list
```

## Tests

Run the test suite with pytest:

```bash
pytest
```

## License

MIT License. Copyright (c) 2026 Asdale Dynamics, LLC.

## About

Built by Asdale Dynamics, LLC (Indiana, formed October 2026) — beginner-friendly AI education, books, guides, and practical tools for freelancers and authors. See also The Massive AI Manual and dylanasdale.github.io.
