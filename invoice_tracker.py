#!/usr/bin/env python3
"""Invoice due-date tracker CLI for freelancers and authors. Local JSON storage, overdue alerts, CSV export."""

import argparse
import csv
import json
import os
import sys
from datetime import date, datetime

DEFAULT_STORAGE = os.environ.get("INVOICE_TRACKER_DATA", "invoices.json")


def current_today():
    return date.today()


def parse_date(value):
    return datetime.strptime(value, "%Y-%m-%d").date()


def format_date(d):
    return d.isoformat()


def is_overdue(due_date, current_date=None):
    if current_date is None:
        current_date = current_today()
    return due_date < current_date


def days_overdue(due_date, current_date=None):
    if current_date is None:
        current_date = current_today()
    delta = current_date - due_date
    return delta.days if delta.days > 0 else 0


def load_invoices(path):
    if not os.path.exists(path):
        return []
    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)
    return data if isinstance(data, list) else []


def save_invoices(path, invoices):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(invoices, f, indent=2)


def next_id(invoices):
    if not invoices:
        return 1
    return max(inv.get("id", 0) for inv in invoices) + 1


def cmd_add(args, invoices, path):
    due = parse_date(args.due)
    invoice = {
        "id": next_id(invoices),
        "client": args.client,
        "amount": args.amount,
        "currency": args.currency,
        "due_date": format_date(due),
        "status": "open",
        "paid_date": None,
        "notes": args.notes or "",
    }
    invoices.append(invoice)
    save_invoices(path, invoices)
    print("Added invoice {} for {} due {}".format(invoice["id"], args.client, format_date(due)))


def cmd_list(args, invoices, path):
    filtered = invoices
    if args.status != "all":
        filtered = [inv for inv in invoices if inv.get("status") == args.status]
    if not filtered:
        print("No invoices found.")
        return
    print("{:<4} {:<20} {:<12} {:<12} {:<8} {:<8}".format("ID", "Client", "Amount", "Due", "Status", "Overdue"))
    print("-" * 70)
    for inv in filtered:
        due = parse_date(inv["due_date"])
        overdue = ""
        if inv.get("status") == "open" and is_overdue(due):
            overdue = "{} days".format(days_overdue(due))
        print("{:<4} {:<20} {:<12} {:<12} {:<8} {:<8}".format(
            inv.get("id", ""), inv.get("client", ""), inv.get("amount", ""),
            inv.get("due_date", ""), inv.get("status", ""), overdue))


def cmd_pay(args, invoices, path):
    paid_date = parse_date(args.paid) if args.paid else current_today()
    for inv in invoices:
        if inv.get("id") == args.id:
            inv["status"] = "paid"
            inv["paid_date"] = format_date(paid_date)
            save_invoices(path, invoices)
            print("Marked invoice {} as paid on {}".format(args.id, format_date(paid_date)))
            return
    print("Invoice {} not found".format(args.id), file=sys.stderr)
    sys.exit(1)


def cmd_overdue(args, invoices, path):
    current = parse_date(args.asof) if args.asof else current_today()
    print("Overdue check as of {}:".format(format_date(current)))
    print("-" * 50)
    found = False
    for inv in invoices:
        if inv.get("status") != "open":
            continue
        due = parse_date(inv["due_date"])
        if is_overdue(due, current):
            found = True
            print("Invoice {}: {} — {} {} due {} ({} days overdue)".format(
                inv.get("id"), inv.get("client"), inv.get("amount"),
                inv.get("currency", ""), inv.get("due_date"), days_overdue(due, current)))
    if not found:
        print("No overdue invoices.")


def cmd_export(args, invoices, path):
    with open(args.file, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["id", "client", "amount", "currency", "due_date", "status", "paid_date", "notes"])
        for inv in invoices:
            writer.writerow([
                inv.get("id", ""), inv.get("client", ""), inv.get("amount", ""),
                inv.get("currency", ""), inv.get("due_date", ""), inv.get("status", ""),
                inv.get("paid_date", ""), inv.get("notes", ""),
            ])
    print("Exported {} invoices to {}".format(len(invoices), args.file))


def build_parser():
    parser = argparse.ArgumentParser(description="Track invoices, due dates, and payments locally.")
    sub = parser.add_subparsers(dest="command", required=True)

    p_add = sub.add_parser("add", help="Add a new invoice")
    p_add.add_argument("--client", required=True)
    p_add.add_argument("--amount", required=True)
    p_add.add_argument("--due", required=True, help="Due date YYYY-MM-DD")
    p_add.add_argument("--currency", default="USD")
    p_add.add_argument("--notes", default="")
    p_add.set_defaults(func=cmd_add)

    p_list = sub.add_parser("list", help="List invoices")
    p_list.add_argument("--status", choices=["open", "paid", "all"], default="all")
    p_list.set_defaults(func=cmd_list)

    p_pay = sub.add_parser("pay", help="Mark an invoice as paid")
    p_pay.add_argument("--id", type=int, required=True)
    p_pay.add_argument("--paid", help="Payment date YYYY-MM-DD (defaults to today)")
    p_pay.set_defaults(func=cmd_pay)

    p_overdue = sub.add_parser("overdue", help="Show overdue invoices")
    p_overdue.add_argument("--asof", help="Check as-of date YYYY-MM-DD (defaults to today)")
    p_overdue.set_defaults(func=cmd_overdue)

    p_export = sub.add_parser("export", help="Export invoices to CSV")
    p_export.add_argument("--file", default="invoices.csv")
    p_export.set_defaults(func=cmd_export)

    return parser


def main(argv=None):
    parser = build_parser()
    args = parser.parse_args(argv)
    path = DEFAULT_STORAGE
    invoices = load_invoices(path)
    args.func(args, invoices, path)


if __name__ == "__main__":
    main()
