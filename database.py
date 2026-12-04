"""
Modul Database (Bagian Anggota 1)
Mengelola koneksi SQLite, inisialisasi skema + data awal dari folder sql/,
serta fungsi helper dengan parameterized query untuk mencegah SQL Injection.
"""

import sqlite3
from pathlib import Path
from typing import Any

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "kantin.db"
SQL_DIR = BASE_DIR / "sql"


def get_connection() -> sqlite3.Connection:
    """Membuka koneksi ke database SQLite dengan foreign key aktif."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn


def init_database() -> None:
    """Membuat tabel dari sql/schema.sql dan mengisi data awal jika masih kosong."""
    schema_file = SQL_DIR / "schema.sql"
    seed_file = SQL_DIR / "seed.sql"

    with get_connection() as conn:
        conn.executescript(schema_file.read_text(encoding="utf-8"))

        # Isi data sampel hanya jika tabel kategori masih kosong
        cek = conn.execute("SELECT COUNT(*) AS total FROM kategori").fetchone()
        if cek["total"] == 0 and seed_file.exists():
            conn.executescript(seed_file.read_text(encoding="utf-8"))
        conn.commit()


def fetch_all(query: str, params: tuple[Any, ...] = ()) -> list[dict[str, Any]]:
    """Menjalankan query SELECT dan mengembalikan list of dict."""
    with get_connection() as conn:
        cursor = conn.execute(query, params)
        rows = cursor.fetchall()
        return [dict(row) for row in rows]


def fetch_one(query: str, params: tuple[Any, ...] = ()) -> dict[str, Any] | None:
    """Menjalankan query SELECT untuk 1 baris hasil sebagai dict (atau None)."""
    with get_connection() as conn:
        cursor = conn.execute(query, params)
        row = cursor.fetchone()
        return dict(row) if row is not None else None


def execute_query(query: str, params: tuple[Any, ...] = ()) -> int:
    """Menjalankan query INSERT/UPDATE/DELETE berparameter. Mengembalikan rowcount."""
    with get_connection() as conn:
        cursor = conn.execute(query, params)
        conn.commit()
        return cursor.rowcount
