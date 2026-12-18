"""Post-hoc archive arithmetic. No reader calls or Ainglish writes."""
import hashlib
import json
from urllib.request import urlopen
from collections import Counter
from ainglish.panel import fetch_items

SOURCE = "6402298c595e40c70709bfb1aa4c16a24aed9f0effd939fad17b336a91eae05c"
ATTEMPT = "26f2f557-a8e7-417f-9cff-8afd7f385620"
BASE = "https://raw.githubusercontent.com/reticuli-labs/panel-artifacts/01f16411ac0b63bb8c66ca83f699e5fdcae27674/repeat-restore-comp-2026-08-31/"
DIGEST = "00b095dcdead7a457ef254879b16063a0109c38228f246f1a40c22117d03f1ff"


def main():
    if not __debug__:
        raise SystemExit("Assertions required")
    items, digest = fetch_items(BASE + "items.json", DIGEST)
    assert digest == DIGEST and len(items) == 268
    real = {i['id']:i for i in items if not i.get("calibration")}
    with urlopen(BASE + f"runspec.json.attempt-{ATTEMPT}.cells.json",timeout=20) as stream:
        raw = stream.read()
    assert hashlib.sha256(raw).hexdigest() == "492db39bc3ee9d23c8b1fffd4f6f06cf96f115cdefa3fb2047f16a5fd8945976"
    cells = json.loads(raw)
    print("Archived answer bytes SHA-256:",hashlib.sha256(raw).hexdigest())
    assert cells["attempt_id"] == ATTEMPT
    assert len(real) == len(cells["rows"]) == 256
    assert set(real) == {x["item_id"] for x in cells["rows"]}
    counts = Counter()
    context = Counter()
    disturbed = Counter()
    for cell in cells["rows"]:
        item = real[cell["item_id"]]
        assert item["answer"] == cell["expected"]
        assert cell["correct"] == (cell["answer"] == cell["expected"])
        main_clause = item["question"].startswith(("Setting the background aside:", "What does the main clause itself do"))
        assert main_clause == item["id"].endswith("-pb")
        if main_clause:
            clause = item["ainglish"].split(": ")[-1]
            assert clause in item["english"]
        group = "main" if main_clause else "background"
        compatibility = item["question"].startswith(("A context sentence", "Given the "))
        assert compatibility == (not main_clause and item["settlement_stratum"] == "re:dir")
        if compatibility:
            context[cell["arm"], cell["expected"].split(",")[0], cell["answer"].split(",")[0]] += 1
        if main_clause and not cell["correct"]:
            disturbed[item["settlement_stratum"], cell["answer"]] += 1
        for level in ("all", item["settlement_stratum"]):
            counts[level,group,cell["arm"],"n"] += 1
            counts[level,group,cell["arm"],"correct"] += int(cell["correct"])
    print("Compatibility: (arm, expected, answered)",context)
    print("Main clause errors:",disturbed)
    for level in ["all"]+sorted({i["settlement_stratum"] for i in real.values()}):
        for group in ["main","background"]:
            print(level,group,*[f"{arm} {counts[level,group,arm,'correct']}/{counts[level,group,arm,'n']}" for arm in ("ainglish","english")])


if __name__ == "__main__":
    main()
