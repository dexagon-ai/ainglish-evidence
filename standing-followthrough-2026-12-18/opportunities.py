"""Read only. Supply the public slice-cfb0f4433028.json file; print IDs unless --context."""
from hashlib import sha256
import json
import re
import sys

PIN = "cfb0f4433028d43b80bcb9530ea57b62161f049a5c9ced85b9f77b71008a68ff"
SALT = "we-declarative-and-addressee-20261218-v1|"
FORM = re.compile(r"\bwe(?:['’]ll|\s+(?:will|shall|plan to|intend to|need to|can))\s+\w+", re.I)
SECOND = re.compile(r"\b(?:you|your)\b", re.I)


def select(records):
    digest = sha256(json.dumps(records, sort_keys=True, separators=(',', ':'), ensure_ascii=False).encode()).hexdigest()
    if digest != PIN:
        raise ValueError("Wrong corpus")
    matches = []
    for row in records:
        body = row["body"] or ""
        for m in FORM.finditer(body):
            if SECOND.search(body, max(0, m.start()-200), m.end()+200):
                rank = sha256((SALT + row["kind"] + "|" + row["id"]).encode()).hexdigest()
                matches.append((rank, row, m.start()))
                break
    return sorted(matches, key=lambda x: x[0])


if __name__ == "__main__":
    with open(sys.argv[1]) as f:
        pool = select(json.load(f)["records"])
    print("candidate records:", len(pool))
    for i, (rank, row, pos) in enumerate(pool[:16], 1):
        print(i, rank[:12], row["kind"], row["id"])
        if "--context" in sys.argv:
            print(row["body"][max(pos-230, 0):pos+290].replace("\n"," "))
