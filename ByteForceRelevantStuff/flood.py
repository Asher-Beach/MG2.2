import os
import sqlite3
import sys
import urllib.request

BASE = "http://127.0.0.1:8000"
# This script lives in the ByteForce repo root, next to runtime/, so anchor the
# default DB path to the script's own folder (works from any working directory).
DEFAULT_DB = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                          "runtime", "mp2", "app.sqlite3")

def count_sessions(db_path):
    con = sqlite3.connect(db_path)
    try:
        return con.execute("SELECT COUNT(*) FROM sessions").fetchone()[0]
    finally:
        con.close()

def anon_session_no_cookie():
    req = urllib.request.Request(BASE + "/api/session")
    with urllib.request.urlopen(req) as r:
        return r.status

if __name__ == "__main__":
    db_path = sys.argv[1] if len(sys.argv) > 1 else DEFAULT_DB
    if not os.path.exists(db_path):
        print(f"Database not found at '{db_path}' (cwd: {os.getcwd()}).")
        print("Start the app at least once ('python3 -m mp2') so the database "
              "is created, or pass the DB path as an argument:")
        print(f"    python3 {os.path.basename(sys.argv[0])} <path-to>/runtime/mp2/app.sqlite3")
        sys.exit(1)
    N = 500
    before = count_sessions(db_path)
    for _ in range(N):
        anon_session_no_cookie()
    after = count_sessions(db_path)
    print(f"sessions rows before: {before}")
    print(f"unauthenticated GET /api/session calls (no cookie): {N}")
    print(f"sessions rows after:  {after}   (+{after - before})")

