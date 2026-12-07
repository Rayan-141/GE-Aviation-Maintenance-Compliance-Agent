"""SQLite setup and small repository functions for the demo."""
import json
import sqlite3
from datetime import datetime
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[2]
DB_PATH = ROOT / "database" / "compliance_real_demo.db"
SEED_PATH = ROOT / "data" / "mock" / "demo_data.json"


def connect() -> sqlite3.Connection:
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def initialize_database() -> None:
    with connect() as db:
        db.executescript("""
        CREATE TABLE IF NOT EXISTS aircraft (
          aircraft_id TEXT PRIMARY KEY, aircraft_model TEXT NOT NULL,
          registration TEXT NOT NULL, engine_ids TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS engines (
          engine_id TEXT PRIMARY KEY, aircraft_id TEXT NOT NULL REFERENCES aircraft,
          engine_model TEXT NOT NULL, engine_serial TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS parts (
          part_id TEXT PRIMARY KEY, aircraft_id TEXT NOT NULL REFERENCES aircraft,
          part_number TEXT NOT NULL, serial_number TEXT, cycles_since_new INTEGER,
          piece_part_exposure_after_effective INTEGER
        );
        CREATE TABLE IF NOT EXISTS bulletins (
          bulletin_id TEXT PRIMARY KEY, document_type TEXT NOT NULL, issuer TEXT NOT NULL,
          revision TEXT NOT NULL, affected_engine_models TEXT NOT NULL,
          affected_parts TEXT NOT NULL, affected_serial_numbers TEXT NOT NULL, mandatory INTEGER NOT NULL,
          safety_critical INTEGER NOT NULL, source_file TEXT NOT NULL,
          source_section TEXT NOT NULL, regulation_citation TEXT NOT NULL DEFAULT '14 CFR 39.13', source_url TEXT, effective_date TEXT,
          due_cycles_since_new INTEGER, due_date TEXT, action_summary TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS maintenance_records (
          record_id TEXT PRIMARY KEY, aircraft_id TEXT NOT NULL REFERENCES aircraft,
          bulletin_id TEXT NOT NULL REFERENCES bulletins, action_status TEXT NOT NULL,
          completion_date TEXT, evidence_id TEXT, part_serial TEXT, notes TEXT
        );
        CREATE TABLE IF NOT EXISTS compliance_scans (
          scan_id TEXT PRIMARY KEY, aircraft_id TEXT NOT NULL, scanned_at TEXT NOT NULL,
          report_json TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS audit_logs (
          event_id INTEGER PRIMARY KEY AUTOINCREMENT, scan_id TEXT NOT NULL,
          aircraft_id TEXT NOT NULL, event_type TEXT NOT NULL, details TEXT NOT NULL,
          created_at TEXT NOT NULL
        );
        """)
        columns = {row[1] for row in db.execute("PRAGMA table_info(bulletins)")}
        if "regulation_citation" not in columns:
            db.execute("ALTER TABLE bulletins ADD COLUMN regulation_citation TEXT NOT NULL DEFAULT '14 CFR 39.13'")
        count = db.execute("SELECT COUNT(*) FROM aircraft").fetchone()[0]
        if count == 0:
            seed = json.loads(SEED_PATH.read_text(encoding="utf-8"))
            for a in seed["aircraft"]:
                db.execute("INSERT INTO aircraft VALUES (?, ?, ?, ?)",
                           (a["aircraft_id"], a["aircraft_model"], a["registration"], json.dumps(a["engine_ids"])))
            for e in seed["engines"]:
                db.execute("INSERT INTO engines VALUES (?, ?, ?, ?)",
                           (e["engine_id"], e["aircraft_id"], e["engine_model"], e["engine_serial"]))
            for p in seed["parts"]:
                db.execute("INSERT INTO parts VALUES (?, ?, ?, ?, ?, ?)",
                           (p["part_id"], p["aircraft_id"], p["part_number"], p.get("serial_number"),
                            p.get("cycles_since_new"), p.get("piece_part_exposure_after_effective")))
            for b in seed["bulletins"]:
                db.execute("INSERT INTO bulletins (bulletin_id, document_type, issuer, revision, affected_engine_models, affected_parts, affected_serial_numbers, mandatory, safety_critical, source_file, source_section, source_url, effective_date, due_cycles_since_new, due_date, action_summary, regulation_citation) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
                           (b["bulletin_id"], b["document_type"], b["issuer"], b["revision"],
                            json.dumps(b["affected_engine_models"]), json.dumps(b["affected_parts"]),
                            json.dumps(b.get("affected_serial_numbers", [])),
                            int(b["mandatory"]), int(b["safety_critical"]), b["source_file"],
                            b["source_section"], b.get("source_url"), b.get("effective_date"),
                            b.get("due_cycles_since_new"), b.get("due_date"), b["action_summary"], b.get("regulation_citation", "14 CFR 39.13")))
            for m in seed["maintenance_records"]:
                db.execute("INSERT INTO maintenance_records VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                           (m["record_id"], m["aircraft_id"], m["bulletin_id"], m["action_status"],
                            m.get("completion_date"), m.get("evidence_id"), m.get("part_serial"), m.get("notes")))
        # Keep public-source metadata aligned with the checked-in source summary on app restarts.
        seed = json.loads(SEED_PATH.read_text(encoding="utf-8"))
        for b in seed["bulletins"]:
            db.execute("""INSERT OR IGNORE INTO bulletins
                (bulletin_id, document_type, issuer, revision, affected_engine_models, affected_parts,
                 affected_serial_numbers, mandatory, safety_critical, source_file, source_section,
                 regulation_citation, source_url, effective_date, due_cycles_since_new, due_date, action_summary)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                (b["bulletin_id"], b["document_type"], b["issuer"], b["revision"],
                 json.dumps(b["affected_engine_models"]), json.dumps(b["affected_parts"]),
                 json.dumps(b.get("affected_serial_numbers", [])), int(b["mandatory"]),
                 int(b["safety_critical"]), b["source_file"], b["source_section"],
                 b.get("regulation_citation", "14 CFR 39.13"), b.get("source_url"),
                 b.get("effective_date"), b.get("due_cycles_since_new"), b.get("due_date"), b["action_summary"]))
            db.execute("""UPDATE bulletins SET issuer=?, revision=?, affected_engine_models=?,
                affected_parts=?, affected_serial_numbers=?, mandatory=?, safety_critical=?,
                source_file=?, source_section=?, regulation_citation=?, source_url=?, effective_date=?,
                due_cycles_since_new=?, due_date=?, action_summary=? WHERE bulletin_id=?""",
                (b["issuer"], b["revision"], json.dumps(b["affected_engine_models"]),
                 json.dumps(b["affected_parts"]), json.dumps(b.get("affected_serial_numbers", [])),
                 int(b["mandatory"]), int(b["safety_critical"]), b["source_file"],
                 b["source_section"], b.get("regulation_citation", "14 CFR 39.13"), b.get("source_url"), b.get("effective_date"),
                 b.get("due_cycles_since_new"), b.get("due_date"), b["action_summary"], b["bulletin_id"]))


def list_aircraft() -> list[dict[str, Any]]:
    with connect() as db:
        rows = db.execute("SELECT * FROM aircraft ORDER BY aircraft_id").fetchall()
    return [{**dict(r), "engine_ids": json.loads(r["engine_ids"])} for r in rows]


def get_aircraft(aircraft_id: str) -> dict[str, Any] | None:
    with connect() as db:
        row = db.execute("SELECT * FROM aircraft WHERE aircraft_id=?", (aircraft_id,)).fetchone()
    return {**dict(row), "engine_ids": json.loads(row["engine_ids"])} if row else None


def get_engines(aircraft_id: str) -> list[dict[str, Any]]:
    with connect() as db:
        return [dict(r) for r in db.execute("SELECT * FROM engines WHERE aircraft_id=?", (aircraft_id,))]


def get_parts(aircraft_id: str) -> list[dict[str, Any]]:
    with connect() as db:
        return [dict(r) for r in db.execute("SELECT * FROM parts WHERE aircraft_id=?", (aircraft_id,))]


def get_bulletins() -> list[dict[str, Any]]:
    with connect() as db:
        rows = db.execute("SELECT * FROM bulletins ORDER BY bulletin_id").fetchall()
    return [{**dict(r), "affected_engine_models": json.loads(r["affected_engine_models"]),
             "affected_parts": json.loads(r["affected_parts"]), "mandatory": bool(r["mandatory"]),
             "affected_serial_numbers": json.loads(r["affected_serial_numbers"]),
             "safety_critical": bool(r["safety_critical"])} for r in rows]


def get_maintenance_history(aircraft_id: str) -> list[dict[str, Any]]:
    with connect() as db:
        return [dict(r) for r in db.execute("SELECT * FROM maintenance_records WHERE aircraft_id=?", (aircraft_id,))]


def save_report(report: dict[str, Any]) -> None:
    with connect() as db:
        db.execute("INSERT INTO compliance_scans VALUES (?, ?, ?, ?)",
                   (report["scan_id"], report["aircraft_id"], report["scanned_at"], json.dumps(report)))
        db.execute("INSERT INTO audit_logs(scan_id, aircraft_id, event_type, details, created_at) VALUES (?, ?, ?, ?, ?)",
                   (report["scan_id"], report["aircraft_id"], "SCAN_CREATED", report["compliance_status"], report["scanned_at"]))


def list_reports(limit: int = 100) -> list[dict[str, Any]]:
    with connect() as db:
        rows = db.execute("SELECT report_json FROM compliance_scans ORDER BY scanned_at DESC LIMIT ?", (limit,)).fetchall()
    return [json.loads(r[0]) for r in rows]


def update_review(scan_id: str, decision: str, reviewer: str, note: str) -> None:
    if decision not in {"APPROVED", "REJECTED"}:
        raise ValueError("Review decision must be APPROVED or REJECTED")
    with connect() as db:
        row = db.execute("SELECT report_json FROM compliance_scans WHERE scan_id=?", (scan_id,)).fetchone()
        if not row:
            raise ValueError("Scan not found")
        report = json.loads(row[0])
        report.update(review_status=decision, review_by=reviewer, review_note=note)
        db.execute("UPDATE compliance_scans SET report_json=? WHERE scan_id=?", (json.dumps(report), scan_id))
        db.execute("INSERT INTO audit_logs(scan_id, aircraft_id, event_type, details, created_at) VALUES (?, ?, ?, ?, ?)",
                   (scan_id, report["aircraft_id"], "MAINTENANCE_LEAD_REVIEW", f"{decision}: {note}", datetime.now().astimezone().isoformat()))


def list_audit(limit: int = 200) -> list[dict[str, Any]]:
    with connect() as db:
        return [dict(r) for r in db.execute("SELECT * FROM audit_logs ORDER BY event_id DESC LIMIT ?", (limit,))]
