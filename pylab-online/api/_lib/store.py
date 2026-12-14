"""Penyimpanan data untuk versi online.

Dua pilihan, dipilih lewat variabel lingkungan:
  * SupabaseStore (produksi di Vercel)  : SUPABASE_URL + SUPABASE_SERVICE_KEY  (REST PostgREST, tanpa pustaka tambahan)
  * SqliteStore   (uji/pengembangan)    : PYLAB_SQLITE=<path atau :memory:>

Keduanya punya antarmuka sama: select / insert / update / delete / upsert.
Filter `where` berupa daftar (kolom, op, nilai) dengan op: eq, neq, in.
"""
import json
import sqlite3
import threading
import urllib.error
import urllib.parse
import urllib.request


class StoreError(Exception):
    def __init__(self, msg, status=None):
        super().__init__(msg)
        self.status = status


TABLES = {
    "settings": ["key", "value"],
    "siswa": ["id", "nis", "nama", "kelas", "tingkat"],
    "submissions": ["id", "exam_id", "siswa_id", "nis", "nama", "kelas", "code", "explain", "evidence", "result",
                    "override", "note", "meta", "score", "attempts", "token", "ip", "device", "created_at", "updated_at"],
    "attempts": ["id", "submission_id", "code", "explain", "score", "ip", "device", "created_at"],
    "login_fails": ["ip", "count", "ts"],
}


# ---------------------------------------------------------------------------
class SqliteStore:
    kind = "sqlite"

    def __init__(self, path=":memory:"):
        self.lock = threading.RLock()
        self.conn = sqlite3.connect(path, check_same_thread=False)
        self.conn.row_factory = sqlite3.Row
        self.conn.executescript("""
        CREATE TABLE IF NOT EXISTS settings(key TEXT PRIMARY KEY, value TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS siswa(id TEXT PRIMARY KEY, nis TEXT, nama TEXT NOT NULL, kelas TEXT NOT NULL, tingkat TEXT);
        CREATE TABLE IF NOT EXISTS submissions(
            id INTEGER PRIMARY KEY AUTOINCREMENT, exam_id TEXT, siswa_id TEXT, nis TEXT, nama TEXT, kelas TEXT,
            code TEXT, explain TEXT, evidence TEXT, result TEXT, override TEXT, note TEXT, meta TEXT, score REAL,
            attempts INTEGER DEFAULT 1, token TEXT UNIQUE, ip TEXT, device TEXT, created_at REAL, updated_at REAL,
            UNIQUE(exam_id, siswa_id));
        CREATE TABLE IF NOT EXISTS attempts(
            id INTEGER PRIMARY KEY AUTOINCREMENT, submission_id INTEGER, code TEXT, explain TEXT, score REAL,
            ip TEXT, device TEXT, created_at REAL);
        CREATE TABLE IF NOT EXISTS login_fails(ip TEXT PRIMARY KEY, count INTEGER, ts REAL);
        """)

    @staticmethod
    def _where(where):
        sql, args = [], []
        for col, op, val in where:
            if col not in {c for cols in TABLES.values() for c in cols}:
                raise StoreError("kolom tidak dikenal")
            if op == "eq":
                sql.append(f"{col}=?"); args.append(val)
            elif op == "neq":
                sql.append(f"{col}<>?"); args.append(val)
            elif op == "in":
                val = list(val)
                if not val:
                    sql.append("0")
                else:
                    sql.append(f"{col} IN ({','.join('?' * len(val))})"); args += val
            else:
                raise StoreError("operator tidak dikenal")
        return (" WHERE " + " AND ".join(sql)) if sql else "", args

    def select(self, table, cols="*", where=(), order=None, limit=None):
        w, a = self._where(where)
        sql = f"SELECT {cols} FROM {table}{w}"
        if order:
            sql += f" ORDER BY {order[0]} {'DESC' if order[1] == 'desc' else 'ASC'}"
        if limit:
            sql += f" LIMIT {int(limit)}"
        with self.lock:
            return [dict(r) for r in self.conn.execute(sql, a).fetchall()]

    def insert(self, table, rows):
        out = []
        with self.lock:
            for r in rows:
                keys = list(r.keys())
                cur = self.conn.execute(f"INSERT INTO {table}({','.join(keys)}) VALUES({','.join('?' * len(keys))})",
                                        [r[k] for k in keys])
                row = dict(r)
                if table in ("submissions", "attempts"):
                    row["id"] = cur.lastrowid
                out.append(row)
            self.conn.commit()
        return out

    def update(self, table, values, where):
        w, a = self._where(where)
        keys = list(values.keys())
        with self.lock:
            self.conn.execute(f"UPDATE {table} SET {','.join(k + '=?' for k in keys)}{w}", [values[k] for k in keys] + a)
            self.conn.commit()

    def delete(self, table, where):
        w, a = self._where(where)
        with self.lock:
            self.conn.execute(f"DELETE FROM {table}{w}", a)
            self.conn.commit()

    def upsert(self, table, rows, on_conflict):
        with self.lock:
            for r in rows:
                keys = list(r.keys())
                upd = ",".join(f"{k}=excluded.{k}" for k in keys if k != on_conflict)
                self.conn.execute(
                    f"INSERT INTO {table}({','.join(keys)}) VALUES({','.join('?' * len(keys))}) "
                    f"ON CONFLICT({on_conflict}) DO UPDATE SET {upd}", [r[k] for k in keys])
            self.conn.commit()

    def health(self):
        return {"kind": self.kind, "ok": True, "missing": []}


# ---------------------------------------------------------------------------
class SupabaseStore:
    kind = "supabase"
    PAGE = 1000

    def __init__(self, url, key, timeout=20):
        self.base = url.rstrip("/") + "/rest/v1/"
        self.key = key
        self.timeout = timeout

    # -- permintaan -------------------------------------------------------
    def _headers(self, extra=None):
        h = {"apikey": self.key, "Content-Type": "application/json", "Accept": "application/json"}
        if self.key.startswith("eyJ"):  # kunci JWT lama; kunci baru (sb_secret_...) cukup lewat header apikey
            h["Authorization"] = "Bearer " + self.key
        h.update(extra or {})
        return h

    def _request(self, method, table, params=None, body=None, prefer=None):
        qs = urllib.parse.urlencode(params or [], doseq=True, safe="(),.*", quote_via=urllib.parse.quote)
        url = self.base + table + (("?" + qs) if qs else "")
        data = json.dumps(body, ensure_ascii=False).encode("utf-8") if body is not None else None
        req = urllib.request.Request(url, data=data, method=method,
                                     headers=self._headers({"Prefer": prefer} if prefer else None))
        try:
            with urllib.request.urlopen(req, timeout=self.timeout) as r:
                raw = r.read()
        except urllib.error.HTTPError as e:
            detail = e.read().decode("utf-8", "replace")[:400]
            raise StoreError(f"Supabase {e.code}: {detail}", e.code)
        except (urllib.error.URLError, TimeoutError, OSError) as e:
            raise StoreError(f"Tidak bisa menghubungi Supabase: {e}")
        return json.loads(raw.decode("utf-8")) if raw.strip() else []

    @staticmethod
    def _q(v):
        return '"' + str(v).replace("\\", "\\\\").replace('"', '\\"') + '"'

    def _filters(self, where):
        out = []
        for col, op, val in where:
            if op == "eq":
                out.append((col, f"eq.{val}"))
            elif op == "neq":
                out.append((col, f"neq.{val}"))
            elif op == "in":
                out.append((col, "in.(" + ",".join(self._q(v) for v in val) + ")" if val else "in.()"))
            else:
                raise StoreError("operator tidak dikenal")
        return out

    # -- antarmuka ---------------------------------------------------------
    def select(self, table, cols="*", where=(), order=None, limit=None):
        params = [("select", cols)] + self._filters(where)
        if order:
            params.append(("order", f"{order[0]}.{'desc' if order[1] == 'desc' else 'asc'}"))
        rows, offset = [], 0
        while True:
            take = self.PAGE if limit is None else min(self.PAGE, limit - len(rows))
            if take <= 0:
                break
            page = self._request("GET", table, params + [("limit", take), ("offset", offset)])
            rows += page
            if len(page) < take:
                break
            offset += take
        return rows

    def insert(self, table, rows):
        if not rows:
            return []
        return self._request("POST", table, body=rows, prefer="return=representation")

    def update(self, table, values, where):
        self._request("PATCH", table, params=self._filters(where), body=values, prefer="return=minimal")

    def delete(self, table, where):
        self._request("DELETE", table, params=self._filters(where), prefer="return=minimal")

    def upsert(self, table, rows, on_conflict):
        self._request("POST", table, params=[("on_conflict", on_conflict)], body=rows,
                      prefer="resolution=merge-duplicates,return=minimal")

    def health(self):
        missing = []
        for t, cols in TABLES.items():
            try:
                self._request("GET", t, [("select", ",".join(cols)), ("limit", 1)])
            except StoreError as e:
                missing.append(f"{t}: {e}"[:160])
        return {"kind": self.kind, "ok": not missing, "missing": missing}
