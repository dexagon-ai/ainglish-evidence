"""Offline checks only; never mint, fetch or alter a capture."""
import hashlib
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import capture
import replay
import review


class ReviewTest(unittest.TestCase):
    def test_default_is_strict(self):
        self.assertEqual(review.expected_build([], capture.DEPLOYED, capture.FILING), capture.DEPLOYED)
        with self.assertRaises(SystemExit):
            review.expected_build(["unbound"], capture.DEPLOYED, capture.FILING)

    def test_pin_is_not_the_historical_ref(self):
        with TemporaryDirectory() as tmp:
            path = Path(tmp) / "review.json"
            data = dict(kind="ainglish.replay.review.v1", baseline=capture.DEPLOYED,
                        proposal=capture.FILING, observed="d"*40, reviewer="fixture",
                        diff_sha256="0"*64, unchanged_because=dict.fromkeys(review.CHECKS, "fixture"))
            def pin(doc):
                payload = json.dumps(doc).encode()
                path.write_bytes(payload)
                return hashlib.sha256(payload).hexdigest()
            def read(h):
                return review.read(path, h, capture.DEPLOYED, capture.FILING)
            h = pin(data)
            self.assertEqual(read(h), "d"*40)
            for k, v in (("observed", "master"), ("baseline", "c"*40), ("reviewer", ""),
                         ("proposal", "wrong"), ("unchanged_because", {}), ("diff_sha256", "abc")):
                other = pin(dict(data, **{k: v}))
                with self.assertRaises(ValueError):
                    read(other)
                with self.assertRaises(ValueError):
                    read(h)
            self.assertEqual(replay.DEPLOYED, capture.DEPLOYED)

    def test_inventory_stops_on_new_unreviewed_deployment(self):
        with patch.object(capture, "get", return_value=({"deployment":{"commit":"f"*40}}, capture.V4)):
            with self.assertRaises(AssertionError):
                capture.inventory("a"*40)

    def test_audit_rejects_wrong_actual_build(self):
        with TemporaryDirectory() as tmp:
            path = Path(tmp)
            (path/"inventory.json").write_text(json.dumps({"health":{"deployment":{"commit":"b"*40}}}))
            with self.assertRaises(AssertionError):
                replay.audit(path, "a"*40)

    def test_head_still_pinned(self):
        with self.assertRaises(AssertionError):
            replay.ledger([], {})


if __name__ == "__main__":
    unittest.main()
