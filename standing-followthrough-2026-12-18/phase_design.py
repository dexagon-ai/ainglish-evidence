"""Generate prospective design review material only, not an executable official study."""
from collections import Counter
from itertools import product
import hashlib
import json
import sys
import re

DOMAINS = ("library", "museum", "garden", "choir", "workshop", "festival", "book club", "theatre")
KINDS = (("print job", "running"), ("help desk", "responding"), ("day pass", "valid"),
         ("team", "a member"), ("projector", "available"), ("reminder option", "enabled"))
PHASES = ("not-yet", "no-longer")
MAPPING = (
    "{x} is not {s} now; {x} has not been {s} at any earlier point in this report's window; and the writer treats {s} as still possible or expected. Nothing is said about when, or whether, {s} will come to hold.",
    "{x} is not {s} now, and {x} was {s} at some earlier point in this report's window. Nothing is said about why or when it ended, or whether {x} will be {s} again.",
)
UNKNOWN = "undetermined"
ARMS = ("MAPPING", "MARKED", "UNBOUND", "BARE")


def handoffs():
    for i, j, phase in product(range(8), range(6), range(2)):
        person = ("I","You")[(i+j)%2]
        thing, state = KINDS[j]
        subject = f"Pine {DOMAINS[i].title()}’s {thing}"
        marker = PHASES[phase]
        first, later = ((1, 2), (2, 1))[(i+j//2)%2]
        context = (f"{person} manage the handoff. Window 08:00–18:00 today. Report time 12:00. Next check 13:00. "
                   "The log records every occurrence of the state in this window, however brief, and nothing else. "
                   f"If absent since opening, file in tray {first}. If previously present and now absent, file in tray {later}.")
        marked = f"{subject} is {marker} {state}."
        reports = dict(MAPPING=MAPPING[phase].format(x=subject, s=state), MARKED=marked,
                       UNBOUND=marked.replace(marker, marker.replace("-", " ")),
                       BARE=marked.replace(marker, "not"))
        label = ("left", "right")[(first, later)[phase]-1]
        answers = {arm: ([UNKNOWN]*3 if arm == "BARE" else
                         [label, ("deny", "affirm")[phase], UNKNOWN]) for arm in ARMS}
        yield dict(id=f"D{i}K{j}P{phase}", domain=DOMAINS[i], state=state, person=person, phase=marker,
                   context=context, reports=reports, keys=answers,
                   questions=[
                       ["Tray 1 goes left, tray 2 goes right. Which way should this report go?", ["left","right",UNKNOWN]],
                       ["Does the log show the state holding before noon today within this window?", ["affirm","deny",UNKNOWN]],
                       ["Will the state hold later today before the window ends?", ["affirm","deny",UNKNOWN]],
                   ])


def token_pairs():
    for i, (place, (thing, state)) in enumerate(product(
            ("Station", "Gallery", "Studio", "Café"),
            (("fan", "running"), ("ticket", "valid"), ("lift", "available"), ("wifi", "enabled")))):
        for marker in PHASES:
            name = f"{place} {i+1} {thing}"
            yield dict(id=f"T{i}-{marker}", phase=marker,
                       marked=f"{name} is {marker} {state}.",
                       ordinary=f"{name} is {marker.replace('-', ' ')} {state}.",
                       explicit_candidate=(f"{name}: never {state} this shift so far; still possible."
                                           if marker == "not-yet" else f"{name}: {state} earlier this shift, not now."))


def build():
    cases = list(handoffs())
    pairs = list(token_pairs())
    assert len(cases) == len({x["id"] for x in cases}) == 96
    for field, n in (("phase",48), ("domain",12), ("state",16), ("person",48)):
        assert set(Counter(r[field] for r in cases).values()) == {n}
    for phase in PHASES:
        part = [r for r in cases if r["phase"] == phase]
        assert Counter(r["keys"]["MARKED"][0] for r in part) == {"left":24,"right":24}
        assert Counter(r["person"] for r in part) == {"I":24,"You":24}
        assert sum(p["phase"] == phase for p in pairs) == 16
    for a,b in zip(cases[::2],cases[1::2]):
        assert a["context"] == b["context"] and a["reports"]["BARE"] == b["reports"]["BARE"]
        assert a["keys"]["MARKED"][0] != b["keys"]["MARKED"][0]
    for case in cases:
        for arm, report in case["reports"].items():
            assert all(not re.search(r"\b"+re.escape(label)+r"\b", case["context"]+" "+report, re.I)
                       for _,labels in case["questions"] for label in labels)
            assert case["keys"][arm][2] == UNKNOWN
            assert len(set(case["reports"].values())) == 4
    assert len({p["marked"] for p in pairs}) == 32
    return {"status":"DESIGN ONLY: keep keys and phase metadata out of prompts", "scenarios":cases, "cost":pairs}


if __name__ == "__main__":
    raw = json.dumps(build(), ensure_ascii=False, sort_keys=True, separators=(",",":")).encode()
    print(hashlib.sha256(raw).hexdigest(), file=sys.stderr)
    sys.stdout.buffer.write(raw)
