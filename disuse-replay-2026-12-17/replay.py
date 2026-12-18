"""Replay membership-dependent decisions on immutable public snapshots; no network."""
import json
import hashlib
from collections import Counter
from datetime import datetime, timedelta
from pathlib import Path
import sys

from capture import FILING, index, DEPLOYED

HEAD = "af070864d419d1c9856bede12db10936cab019801216f915f2e6d2ae4781ee42"
PINS = json.loads(Path(__file__).with_name("pins.json").read_text())
HELD = {54, 56, 57, 61}


def sha(x):
    return hashlib.sha256(json.dumps(x, sort_keys=True, ensure_ascii=False, separators=(",", ":")).encode()).hexdigest()


def subset(x, fields):
    return {k: x.get(k) for k in fields.split()}


def content(q):
    return sha(dict(subset(q, "slug title kind origin rationale form english_mapping example_ainglish "
                           "example_english predicted_measurement evidence_contract colony_thread_url "
                           "corruption_neighbors form_constraints slot protocol_meta supersedes"),
                    proposer_sub=q["proposer"]["sub"]))


def ledger(evs, rows):
    previous = "0" * 64
    live, entered, exited = {}, {}, {}
    mismatches = []
    for n, ev in enumerate(evs, 1):
        assert ev["seq"] == n and ev["prev_hash"] == previous
        previous = sha({k: v for k, v in ev.items() if k != "entry_hash"})
        assert previous == ev["entry_hash"], n
        slug = ev["slug"]
        if ev["event"] == "ratified":
            assert slug not in entered
            entered[slug] = ev
            live[slug] = dict(subset(rows[slug], "slug kind form english_mapping"), version=ev["version"])
        else:
            assert ev["event"] == "deprecated" and slug not in exited
            del live[slug]
            exited[slug] = ev
        actual = sha(dict(kind="ainglish.register", count=len(live), entries=[live[k] for k in sorted(live)]))
        if actual != ev["register_digest"]:
            mismatches.append(n)
    assert previous == HEAD and len(evs) == 83
    assert set(live) == {s for s, q in rows.items() if q["stage"] == "ratified"}
    assert set(exited) == {s for s, q in rows.items() if q["stage"] == "deprecated"}
    return entered, exited, mismatches


def loss(m, metrics):
    if not (m["confirmed"] and not m["is_replication"] and m["evidence_state"] == "valid"
            and not m["voided_at"] and m["resolution_bound"] not in ("ceiling", "floor", "strata_unresolved")):
        return False
    spec = metrics[m["metric"]]
    if not spec["comprehension"] or spec.get("descriptive"):
        return False
    low, high = (m["value"] if m[k] is None else m[k] for k in ("value_lo", "value_hi"))
    return (high < spec["neutral"] - 1e-9 if spec["direction"] == "higher_better"
            else low > spec["neutral"] + 1e-9)


def sweep(days, coverage, usage, old):
    return old and days > 60 and coverage == "current_post_ratification" and usage == 0

def graph(rows):
    languages = {s for s, q in rows.items() if q["kind"] != "protocol"}
    current = {s for s in languages if rows[s]["stage"] == "ratified"}
    edges, counts = {}, Counter()
    for s, q in rows.items():
        sc = q["register_screen"]
        if not sc["declared"]:
            assert not sc.get("blocking") and not sc.get("warnings")
            continue
        assert s in languages
        counts["screened"] += 1
        assert sc["screened_against"] == dict(live=len(languages - {s}), ratified=len(current - {s})), s
        for category in ("blocking", "warnings"):
            for e in sc[category]:
                other = e["against"]
                assert other in languages - {s} and e["their_stage"] == rows[other]["stage"]
                key = (s, other, e["form"], e["their_form"], e["kind"])
                assert key not in edges
                edges[key] = category
                counts[category] += 1
    assert edges == classify(edges, current)
    return edges, dict(counts)


def classify(edges, members):
    return {key: ("blocking" if key[1] in members else "warnings") for key in edges}


def verdicts(rows, members, edges, metrics):
    blocked = {key[0] for key in edges if edges[key] == "blocking"}
    result = {}
    for slug, q in rows.items():
        stage = "ratified" if slug in members else ("deprecated" if q["stage"] == "ratified" else q["stage"])
        block = q["deterministic"]
        rd = q["ratification"]["readiness"]
        fragile = (any((block.get(k) or {}).get("gates") for k in ("slot_crossproduct", "transform_screen"))
                   or (block.get("one_edit_corruption") or {}).get("has_gating_neighbour", False))
        local = rd["blocker"] in ("declaration_required", "practice_required", "protocol_record_required")
        gate = stage == "measured" and not (local or fragile or slug in blocked)
        result[slug] = {
            "stage": stage, "ballot": gate, "cross_block": slug in blocked,
            "assessment": q["verdict"]["assessment"],
            "veto": any(loss(m, metrics) for m in q["measurements"]),
            "fragile": fragile, "screen": block.get("declared", True),
            "evidence_ready": q["evidence_readiness"].get("evidence_ready"),
        }
    return result


def diff(old, new, old_edges, new_edges, allowed):
    changes = []
    for s in old:
        for k in old[s]:
            a, b = old[s][k], new[s][k]
            if a != b and not (s in allowed and k == "stage" and (a, b) == ("deprecated", "ratified")):
                changes.append((s, k, a, b))
    for edge in set(old_edges) | set(new_edges):
        if old_edges.get(edge) != new_edges.get(edge):
            changes.append((edge[0], "edge:" + sha(edge), old_edges.get(edge), new_edges.get(edge)))
    return sorted(changes)


def checks():
    current = "current_post_ratification"
    assert sweep(61, current, 0, True) and not sweep(61, current, 0, False)
    for args in [(61, "missing", None), (61, "stale", 0), (61, current, 2), (60, current, 0)]:
        assert not sweep(*args, True) and not sweep(*args, False)
    edge = ("open", "restored", "ab", "ac", "silent_single_edit")
    assert len(diff({}, {}, classify([edge], set()), classify([edge], {"restored"}), set())) == 1
    a, b = {"x": {"stage": "deprecated"}}, {"x": {"stage": "ratified"}}
    assert diff(a, b, {}, {}, set()) and not diff(a, b, {}, {}, {"x"})
    m = dict(confirmed=True, is_replication=False, evidence_state="valid", voided_at=None,
             resolution_bound=None, value_lo=None, value_hi=None, value=-1, metric="reader")
    spec = {"reader": dict(comprehension=True, neutral=0, direction="higher_better")}
    assert loss(m, spec) and not loss(dict(m, confirmed=False), spec)
    assert not loss(dict(m, resolution_bound="floor"), spec)

def audit(root, expected=DEPLOYED):
    checks()
    i = json.loads((root / "inventory.json").read_text())
    assert i["health"]["deployment"]["commit"] == expected
    rows = {meta[0]: json.loads((root / (pid + ".json")).read_text()) for pid, meta in index(i).items()}
    assert all(q["publication_status"] == "visible" for q in rows.values())
    by_id = {q["public_id"]: q for q in rows.values()}
    filing = by_id[FILING]
    assert filing["protocol_meta"]["deployed_ref"] == DEPLOYED
    claimed = {x.split()[0] for x in filing["protocol_meta"]["blast_radius"]["claimed_moves"]}
    assert claimed == {p["public_id"] for p in PINS if p["withdrawal_seq"] not in (54, 61)}
    old, gone, drift = ledger(i["ledger"]["events"], rows)
    assert set(gone) == {by_id[p["public_id"]]["slug"] for p in PINS}
    release = {e["slug"] for e in i["release"]["entries"]}
    assert len(release) == i["preview"]["latest_release"]["entries"] == 32
    assert i["preview"]["latest_release"]["dir"] == "ainglish-core-v4"
    standing = {q["slug"] for q in i["standing"]["entries"]}
    metrics = i["metrics"]["metrics"]
    edges, screen_counts = graph(rows)
    baseline = verdicts(rows, standing, edges, metrics)
    failures = []
    census = {}
    usage = {}
    earlier = set(standing)
    epoch = datetime.fromisoformat(i["interval"][0])
    for s, q in rows.items():
        pid, v = q["public_id"], baseline[s]
        assert v["ballot"] == q["ratification"]["readiness"]["ready"], (s, v, q["ratification"]["readiness"])
        census[pid] = dict(v, kind=q["kind"], slug=s, in_v4=s in release, received=q["_received"],
                           sha256=q["_response_sha256"], vote=q["ratification"]["tally"],
                           deterministic_hash=sha(q["deterministic"]), verdict_hash=sha(q["verdict"]))
        if s in standing and q["kind"] != "protocol":
            a = q["adoption"]
            cov = (a["methodology"].get("coverage") or {}).get("status")
            age = (epoch - datetime.fromisoformat(q["ratified_at"])).total_seconds() / 86400
            usage[pid] = dict(usage=a["recent_usage"], coverage=cov, older_than_60=age > 60)
            assert (cov == "current_post_ratification") == (a["recent_usage"] is not None), s
            if sweep(age, cov, a["recent_usage"], True):
                earlier.remove(s)
    before_edges = classify(edges, earlier)
    prior = verdicts(rows, earlier, before_edges, metrics)
    deployment = diff(prior, baseline, before_edges, edges, set())
    unexpected = {tuple(x[:2]) for x in deployment}
    transitions = Counter(t["register_event_seq"] for q in rows.values()
                          for t in q["stage_history"]["transitions"] if t.get("register_event_seq"))
    members = standing.copy()
    review, steps = [], []
    for pin in PINS:
        pid, n = pin["public_id"], pin["withdrawal_seq"]
        q = by_id[pid]
        s = q["slug"]
        orig, ev, v = old[s], gone[s], baseline[s]
        t = q["stage_history"]["transitions"][-1]
        linked = (t.get("register_event_seq") == n and transitions[n] == 1 and t["from"] == "ratified"
                  and t["to"] == "deprecated" and t["detail"] == "no_adoption")
        tally = q["ratification"]["tally"]
        tests = {
            "latest": ev["seq"] == n and ev["entry_hash"] == pin["withdrawal_hash"],
            "link": linked,
            "visible_disuse": not q["superseded_by"] and q["deprecated_reason"] == "no_adoption",
            "content": content(q) == pin["content_digest"],
            "approval": (orig["ts"] == pin["ratification_event_at"] and q["ratified_at"] == pin["ratified_at"]
                         and orig["version"] == q["ratified_version"] == pin["ratified_version"]),
            "votes": (q["seconds_count"] == pin["seconds"] and tally["yes"] == pin["yes"]
                      and tally["no"] == pin["no"] and tally["total"] >= q["ratification"]["quorum"]
                      and 3 * tally["yes"] >= 2 * tally["total"]),
            "helps": v["assessment"] == "helps", "no_veto": not v["veto"],
            "screen": v["screen"] and not v["fragile"] and not v["cross_block"],
            "no_warnings": not q["register_screen"].get("warnings"),
        }
        missing = [name for name, ok in tests.items() if not ok]
        ok = not missing and pid in claimed and n not in HELD
        review.append(dict(seq=n, public_id=pid, event_reason=any(k in ev for k in ("reason", "detail", "basis")),
                           bound=linked, failed=missing, projected=ok, v4=s in release))
        if not ok:
            if n not in HELD:
                failures.append([n, missing])
            continue
        assert s not in members
        members.add(s)
        new_edges = classify(edges, members)
        projected = verdicts(rows, members, new_edges, metrics)
        changes = diff(baseline, projected, edges, new_edges, members - standing)
        unexpected.update(tuple(x[:2]) for x in changes)
        steps.append(dict(after=n, unclaimed=changes, membership_hash=sha(sorted(members))))
    assert not (members & {by_id[p["public_id"]]["slug"] for p in PINS if p["withdrawal_seq"] in HELD})
    language = {s for s in members if rows[s]["kind"] != "protocol"}
    assert {s for s in standing if rows[s]["kind"] != "protocol"} - release == {
        q["slug"] for q in i["preview"]["entries"]}
    return dict(
        interval=i["interval"], head=HEAD, prefix_digest_mismatches=drift, screens=screen_counts,
        population=dict(Counter(("protocol" if q["kind"] == "protocol" else "language") + ":" + q["stage"]
                                for q in rows.values())),
        unclaimed_verdict_flips=len(unexpected), deployment=deployment, old_sweep=sorted(standing - earlier),
        usage=usage, review=review, projected_language=len(language), projected_outside_v4=sorted(language - release),
        missing_from_projection=failures, steps=steps, census=census,
        edge_list=[[*e, edges[e]] for e in sorted(edges)],
    )


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Assertions required")
    from review import expected_build
    expected = expected_build(sys.argv[2:], DEPLOYED, FILING)
    result = audit(Path(sys.argv[1]), expected)
    if expected != DEPLOYED:
        result.update(observed_build=expected, filing_build=DEPLOYED, review_sha256=sys.argv[3])
    print(json.dumps(result, ensure_ascii=False, sort_keys=True, indent=2))
