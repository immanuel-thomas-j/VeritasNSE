"""SQLite database initialization, indexing, and persistence helpers."""

from __future__ import annotations

import json
import sqlite3
from collections.abc import Iterator
from contextlib import contextmanager
from datetime import UTC
from pathlib import Path
from typing import Any

from app.config import get_settings


def _ensure_parent_dir(db_path: str) -> None:
    if db_path != ":memory:":
        Path(db_path).parent.mkdir(parents=True, exist_ok=True)


def get_connection(db_path: str | None = None) -> sqlite3.Connection:
    path = db_path or get_settings().database_path
    _ensure_parent_dir(path)
    conn = sqlite3.connect(path, check_same_thread=False, timeout=15.0)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL;")
    conn.execute("PRAGMA foreign_keys=ON;")
    return conn


@contextmanager
def db_session(db_path: str | None = None) -> Iterator[sqlite3.Connection]:
    conn = get_connection(db_path)
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def init_db(db_path: str | None = None) -> None:
    """Create all tables and indexes deterministically on startup."""
    with db_session(db_path) as conn:
        conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS research_runs (
                run_id TEXT PRIMARY KEY,
                ticker TEXT NOT NULL,
                horizon TEXT NOT NULL,
                direction TEXT NOT NULL,
                probability REAL NOT NULL,
                abstained INTEGER NOT NULL DEFAULT 0,
                data_status TEXT NOT NULL,
                total_duration_ms REAL NOT NULL,
                payload_json TEXT NOT NULL,
                created_at TEXT NOT NULL
            );
            CREATE INDEX IF NOT EXISTS idx_research_runs_ticker_created
                ON research_runs(ticker, created_at DESC);

            CREATE TABLE IF NOT EXISTS portfolios (
                portfolio_id TEXT PRIMARY KEY,
                name TEXT NOT NULL,
                cash_inr REAL NOT NULL,
                realised_pnl_inr REAL NOT NULL DEFAULT 0.0,
                created_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS holdings (
                portfolio_id TEXT NOT NULL,
                ticker TEXT NOT NULL,
                quantity INTEGER NOT NULL,
                avg_entry_price_inr REAL NOT NULL,
                PRIMARY KEY (portfolio_id, ticker),
                FOREIGN KEY (portfolio_id) REFERENCES portfolios(portfolio_id) ON DELETE CASCADE
            );

            CREATE TABLE IF NOT EXISTS transactions (
                tx_id TEXT PRIMARY KEY,
                portfolio_id TEXT NOT NULL,
                ticker TEXT NOT NULL,
                side TEXT NOT NULL,
                quantity INTEGER NOT NULL,
                price_inr REAL NOT NULL,
                total_inr REAL NOT NULL,
                rationale TEXT NOT NULL,
                timestamp TEXT NOT NULL,
                FOREIGN KEY (portfolio_id) REFERENCES portfolios(portfolio_id) ON DELETE CASCADE
            );
            CREATE INDEX IF NOT EXISTS idx_transactions_portfolio_ts
                ON transactions(portfolio_id, timestamp DESC);

            CREATE TABLE IF NOT EXISTS market_shocks (
                shock_id TEXT PRIMARY KEY,
                ticker TEXT NOT NULL,
                shock_type TEXT NOT NULL,
                title TEXT NOT NULL,
                content TEXT NOT NULL,
                source_name TEXT NOT NULL,
                trust_status TEXT NOT NULL,
                injection_detected INTEGER NOT NULL DEFAULT 0,
                injection_flags_json TEXT NOT NULL,
                before_run_id TEXT NOT NULL,
                after_run_id TEXT NOT NULL,
                comparison_json TEXT NOT NULL,
                created_at TEXT NOT NULL
            );
            CREATE INDEX IF NOT EXISTS idx_market_shocks_ticker_ts
                ON market_shocks(ticker, created_at DESC);

            CREATE TABLE IF NOT EXISTS audit_logs (
                log_id TEXT PRIMARY KEY,
                event_type TEXT NOT NULL,
                actor TEXT NOT NULL,
                severity TEXT NOT NULL,
                ticker TEXT,
                details_json TEXT NOT NULL,
                created_at TEXT NOT NULL
            );
            CREATE INDEX IF NOT EXISTS idx_audit_logs_created
                ON audit_logs(created_at DESC);
            """
        )


def log_audit_event(
    event_type: str,
    actor: str,
    severity: str,
    details: dict[str, Any],
    ticker: str | None = None,
    db_path: str | None = None,
) -> None:
    """Persist an immutable audit log record."""
    import uuid
    from datetime import datetime

    with db_session(db_path) as conn:
        conn.execute(
            """
            INSERT INTO audit_logs (log_id, event_type, actor, severity, ticker, details_json, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (
                str(uuid.uuid4()),
                event_type,
                actor,
                severity,
                ticker,
                json.dumps(details),
                datetime.now(UTC).isoformat(),
            ),
        )
