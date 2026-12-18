"""Validate a separate human-reviewed build attestation. No site or repository access."""
from hashlib import sha256
from pathlib import Path
import json
import re

CHECKS = ("register_events", "adoption_and_screening", "eligibility_and_ballot",
          "metrics_and_verdict", "release_projection", "public_capture_semantics")


def read(path, expected, baseline, filing):
    if not __debug__:
        raise SystemExit("Assertions required")
    raw = Path(path).read_bytes()
    if sha256(raw).hexdigest() != expected:
        raise ValueError("Build review not the exact document pinned in the design")
    doc = json.loads(raw)
    if (doc.get("kind") != "ainglish.replay.review.v1" or doc.get("proposal") != filing
            or doc.get("baseline") != baseline or doc.get("observed") == baseline
            or not re.fullmatch("[0-9a-f]{40}", doc.get("observed", ""))
            or not re.fullmatch("[0-9a-f]{64}", doc.get("diff_sha256", ""))
            or not str(doc.get("reviewer") or "").strip()):
        raise ValueError("Invalid reviewer, filing, diff or deployment")
    checks = doc.get("unchanged_because", {})
    if (not isinstance(checks, dict) or set(checks) != set(CHECKS)
            or any(not isinstance(v, str) or not v.strip() for v in checks.values())):
        raise ValueError("Every invariance check requires an explanation")
    return doc["observed"]


def expected_build(args, original, filing):
    if not __debug__:
        raise SystemExit("Assertions required")
    if not args:
        return original
    if len(args) != 2:
        raise SystemExit("Optional arguments: REVIEW.json PREREGISTERED_REVIEW_SHA256")
    return read(*args, original, filing)
