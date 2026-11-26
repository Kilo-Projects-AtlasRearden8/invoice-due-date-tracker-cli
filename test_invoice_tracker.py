import os
import subprocess
import sys
from datetime import date

from invoice_tracker import (
    parse_date,
    format_date,
    is_overdue,
    days_overdue,
    load_invoices,
    save_invoices,
    next_id,
)


def test_parse_date_roundtrip():
    d = parse_date("2026-10-31")
    assert d == date(2026, 10, 31)
    assert format_date(d) == "2026-10-31"


def test_is_overdue():
    due = date(2026, 10, 31)
    assert is_overdue(due, date(2026, 11, 1)) is True
    assert is_overdue(due, date(2026, 10, 31)) is False
    assert is_overdue(due, date(2026, 10, 30)) is False


def test_days_overdue():
    due = date(2026, 10, 31)
    assert days_overdue(due, date(2026, 11, 3)) == 3
    assert days_overdue(due, date(2026, 11, 1)) == 1
    assert days_overdue(due, date(2026, 10, 30)) == 0


def test_save_load_roundtrip(tmp_path):
    path = str(tmp_path / "invoices.json")
    invs = [{"id": 1, "client": "Acme", "amount": 100, "due_date": "2026-10-31", "status": "open"}]
    save_invoices(path, invs)
    assert load_invoices(path) == invs


def test_load_missing_file_returns_empty(tmp_path):
    assert load_invoices(str(tmp_path / "missing.json")) == []


def test_next_id():
    assert next_id([]) == 1
    assert next_id([{"id": 3}, {"id": 1}]) == 4


ROOT = os.path.dirname(os.path.abspath(__file__))


def run_cli(*args, env=None):
    return subprocess.run(
        [sys.executable, "invoice_tracker.py", *args],
        capture_output=True,
        text=True,
        env=env,
        cwd=ROOT,
    )


def test_cli_add_list_pay_overdue(tmp_path, monkeypatch):
    data_file = str(tmp_path / "invoices.json")
    env = dict(os.environ)
    env["INVOICE_TRACKER_DATA"] = data_file
    monkeypatch.chdir(tmp_path)

    r = run_cli("add", "--client", "Acme Corp", "--amount", "1200.00", "--due", "2026-10-31", env=env)
    assert r.returncode == 0, r.stderr

    r = run_cli("list", env=env)
    assert r.returncode == 0
    assert "Acme Corp" in r.stdout
    assert "1200.00" in r.stdout

    r = run_cli("pay", "--id", "1", env=env)
    assert r.returncode == 0, r.stderr
    assert "paid" in r.stdout.lower()

    r = run_cli("overdue", env=env)
    assert r.returncode == 0
    assert "No overdue invoices." in r.stdout


def test_cli_overdue_alert(tmp_path, monkeypatch):
    data_file = str(tmp_path / "invoices.json")
    env = dict(os.environ)
    env["INVOICE_TRACKER_DATA"] = data_file
    monkeypatch.chdir(tmp_path)

    run_cli("add", "--client", "Beta LLC", "--amount", "500.00", "--due", "2026-01-01", env=env)
    r = run_cli("overdue", "--asof", "2026-02-01", env=env)
    assert r.returncode == 0, r.stderr
    assert "Beta LLC" in r.stdout
    assert "31 days overdue" in r.stdout


def test_cli_export_csv(tmp_path, monkeypatch):
    data_file = str(tmp_path / "invoices.json")
    out_file = str(tmp_path / "invoices.csv")
    env = dict(os.environ)
    env["INVOICE_TRACKER_DATA"] = data_file
    monkeypatch.chdir(tmp_path)

    run_cli("add", "--client", "Gamma", "--amount", "75.00", "--due", "2026-12-01", env=env)
    r = run_cli("export", "--file", out_file, env=env)
    assert r.returncode == 0, r.stderr
    assert os.path.exists(out_file)
    with open(out_file, encoding="utf-8") as f:
        content = f.read()
    assert "Gamma" in content
    assert "75.00" in content
    assert "id,client,amount" in content.splitlines()[0]
