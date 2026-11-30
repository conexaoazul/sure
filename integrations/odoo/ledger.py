"""Local PoC ledger. Uncertain writes must be resolved manually, never replayed."""
import sqlite3

class Ledger:
    def __init__(self, path):
        self.db = sqlite3.connect(path, timeout=10)
        self.db.execute("CREATE TABLE IF NOT EXISTS ledger (key TEXT PRIMARY KEY, hash TEXT NOT NULL, state TEXT NOT NULL, target TEXT)")
        self.db.commit()

    def claim(self, key, digest):
        with self.db:
            self.db.execute("BEGIN IMMEDIATE")
            row = self.db.execute("SELECT hash,state FROM ledger WHERE key=?", (key,)).fetchone()
            if row:
                return "conflict" if row[0] != digest else row[1]
            self.db.execute("INSERT INTO ledger VALUES (?,?,'uncertain',NULL)", (key,digest))
            return "claimed"

    def confirm(self, key, digest, target):
        if not target:
            raise ValueError("target required")
        with self.db:
            cur = self.db.execute("UPDATE ledger SET state='confirmed',target=? WHERE key=? AND hash=? AND state='uncertain'", (target,key,digest))
            if cur.rowcount != 1:
                raise ValueError("claim mismatch")

    def close(self):
        self.db.close()
