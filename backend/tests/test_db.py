"""hikes.peak_id is indexed, on fresh and existing databases (hikes-peak-id-no-index)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import db  # noqa: E402


def _plan(conn):
    rows = conn.execute("EXPLAIN QUERY PLAN SELECT COUNT(*) FROM hikes WHERE peak_id = 1")
    return " ".join(r["detail"] for r in rows)


def test_init_db_adds_the_peak_id_index_to_an_existing_database(tmp_path, monkeypatch):
    monkeypatch.setattr(db, "DB_PATH", tmp_path / "t.db")
    monkeypatch.setattr(db, "DATA_DIR", tmp_path)
    db.init_db()
    with db.connection() as conn:                 # a database from before the index
        conn.execute("DROP INDEX IF EXISTS idx_hikes_peak_id")
        conn.commit()
        assert "idx_hikes_peak_id" not in _plan(conn)

    db.init_db()

    with db.connection() as conn:
        assert "idx_hikes_peak_id" in _plan(conn)
