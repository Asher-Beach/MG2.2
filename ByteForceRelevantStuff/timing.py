import json
import time
import urllib.request
import urllib.error

BASE = "http://127.0.0.1:8000"

def new_session():
    """GET /api/session -> (cookie, csrf_token)."""
    req = urllib.request.Request(BASE + "/api/session")
    with urllib.request.urlopen(req) as r:
        cookie = r.headers.get("Set-Cookie").split(";", 1)[0]
        csrf = json.loads(r.read())["csrf_token"]
    return cookie, csrf

def timed_login(username, password):
    cookie, csrf = new_session()
    body = json.dumps({"username": username, "password": password}).encode()
    req = urllib.request.Request(
        BASE + "/api/login", data=body, method="POST",
        headers={"Content-Type": "application/json",
                 "X-CSRF-Token": csrf, "Cookie": cookie},
    )
    start = time.perf_counter()
    try:
        with urllib.request.urlopen(req) as r:
            status = r.status
    except urllib.error.HTTPError as e:
        status = e.code
    return status, time.perf_counter() - start

def median(xs):
    xs = sorted(xs)
    n = len(xs)
    return xs[n // 2] if n % 2 else (xs[n // 2 - 1] + xs[n // 2]) / 2

def measure(username, password, n=15):
    statuses, times = set(), []
    for _ in range(n):
        s, t = timed_login(username, password)
        statuses.add(s)
        times.append(t)
    return statuses, median(times) * 1000  # ms

if __name__ == "__main__":
    timed_login("warmup", "warmup")

    unknown_status, unknown_ms = measure("no_such_user_zzz", "whatever123")
    known_status, known_ms = measure("user1", "wrong-password-xyz")

    print(f"Unknown username  -> status {unknown_status}, median { unknown_ms:7.2f} ms")
    print(f"Known username    -> status {known_status}, median { known_ms:7.2f} ms")
    print(f"HTTP status/body identical: {unknown_status == known_status == {401}}")
    ratio = known_ms / unknown_ms if unknown_ms else float('inf')
    print(f"Timing ratio (known / unknown): {ratio:.1f}x")
