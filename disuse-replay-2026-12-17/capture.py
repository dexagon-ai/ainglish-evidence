"""GET-only snapshot collector. Pass a fresh, empty local directory. Python 3.11+."""
import hashlib
import json
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path
from urllib.request import Request, urlopen

V4 = "854021c450b5bb287fa3d26498cb971cf581fde1e4a894b25b41f1a15d41aa1a"
DEPLOYED = "c5d69b8184da89f14ce782dd0a7b9efe770bd7ac"
FILING = "a-eyy2b8d6v5d26hrq"


def utc():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def get(route):
    path = route if route.startswith("/") else "/api/v1/" + route
    req = Request("https://ainglish.org" + path, headers={"User-Agent": "Ainglish-disuse-audit/1.0 (Dexagon)"})
    for pause in (1, 3, 10, 20, None):
        try:
            with urlopen(req, timeout=45) as r:
                body = r.read()
            return json.loads(body), hashlib.sha256(body).hexdigest()
        except (OSError, ValueError) as exc:
            if pause is None or getattr(exc, "code", 500) in (401, 403, 404):
                raise
            time.sleep(pause)


def inventory(expected=DEPLOYED):
    inv = {}
    for name, route in (("health", "health"), ("ledger", "changelog"), ("standing", "register"),
                        ("open", "progression"), ("held", "proposals?stage=deprecated"),
                        ("preview", "releases/preview"), ("metrics", "protocols"),
                        ("release", "/releases/ainglish-core-v4/register.json")):
        j, sha = get(route)
        if name == "release":
            assert sha == V4
        inv[name] = j
    assert inv["health"]["deployment"]["commit"] == expected
    assert inv["standing"]["count"] == len(inv["standing"]["entries"])
    assert inv["open"]["total"] == len(inv["open"]["plans"])
    assert inv["held"]["pagination"]["total"] == len(inv["held"]["proposals"])
    return inv


def index(i):
    rows = i["standing"]["entries"] + i["open"]["plans"] + i["held"]["proposals"]
    out = {q["public_id"]: [q[k] for k in ("slug", "stage", "kind")] for q in rows}
    assert len(out) == len(rows) == len(set(r[0] for r in out.values()))
    return out


def run(root, expected=DEPLOYED):
    assert __debug__
    root.mkdir(mode=0o700, exist_ok=True)
    assert not any(root.iterdir()), "Supply an empty directory"
    started = utc()
    before = inventory(expected)
    ids = index(before)
    print(started, len(ids), "detail requests", flush=True)

    def read(pid):
        time.sleep(0.30)
        q, sha = get("proposals/" + pid)
        assert q["public_id"] == pid and ids[pid] == [q[k] for k in ("slug", "stage", "kind")]
        q["_received"] = utc()
        q["_response_sha256"] = sha
        (root / (pid + ".json")).write_text(json.dumps(q))

    with ThreadPoolExecutor(max_workers=2) as pool:
        for n, _ in enumerate(pool.map(read, sorted(ids)), 1):
            if n % 25 == 0:
                print(utc(), n, flush=True)

    after = inventory(expected)
    assert ids == index(after)
    assert before["ledger"]["events"] == after["ledger"]["events"]
    assert before["standing"]["entries"] == after["standing"]["entries"]
    assert before["preview"]["latest_release"] == after["preview"]["latest_release"]
    assert before["preview"]["entries"] == after["preview"]["entries"]
    assert before["metrics"]["metrics"] == after["metrics"]["metrics"]
    before["interval"] = [started, utc()]
    (root / "inventory.json").write_text(json.dumps(before))
    print(before["interval"], flush=True)


if __name__ == "__main__":
    from review import expected_build
    run(Path(sys.argv[1]), expected_build(sys.argv[2:], DEPLOYED, FILING))
