import json
import time
import urllib.request
import urllib.error

BASE = "http://127.0.0.1:8000"

def new_session():
    req = urllib.request.Request(BASE + "/api/session")
    with urllib.request.urlopen(req) as r:
        cookie = r.headers.get("Set-Cookie").split(";", 1)[0]
        csrf = json.loads(r.read())["csrf_token"]
    return cookie, csrf

def login(username, password):
    cookie, csrf = new_session()
    body = json.dumps({"username": username, "password": password}).encode()
    req = urllib.request.Request(
        BASE + "/api/login", data=body, method="POST",
        headers={"Content-Type": "application/json",
                 "X-CSRF-Token": csrf, "Cookie": cookie},
    )
    try:
        with urllib.request.urlopen(req) as r:
            return r.status
    except urllib.error.HTTPError as e:
        return e.code

if __name__ == "__main__":
    ATTEMPTS = 100
    statuses = {}
    start = time.perf_counter()
    for i in range(ATTEMPTS):
        s = login("user1", f"guess-{i}")
        statuses[s] = statuses.get(s, 0) + 1
    elapsed = time.perf_counter() - start

    print(f"{ATTEMPTS} failed login attempts against 'user1' from one IP")
    print(f"Status code distribution: {statuses}")
    print(f"Elapsed: {elapsed:.1f}s  ->  {ATTEMPTS/elapsed:.1f} attempts/sec sustained")
    print(f"Any 429 / lockout response? {'YES' if 429 in statuses else 'NO'}")

    good = login("user1", "User1-demo!2026")
    print(f"Correct password after {ATTEMPTS} failures -> HTTP {good} "
          f"({'still works, account NOT locked' if good == 200 else 'blocked'})")
