"""The episode player (site/episodes, issue #44): its data is a fresh build from results/, and every figure and every
factual caption is checked against the match logs."""
import json
from pathlib import Path

import pytest

from deaddrop.report import load, replay
from tools.build_episodes import OUT, build, text
from tools.incursions import cons, kind, summary

ROOT = Path(__file__).resolve().parent.parent
SITE = ROOT / "site" / "episodes"
JS = (SITE / "episodes.js").read_text(encoding="utf-8")
CAST = (SITE / "cast.js").read_text(encoding="utf-8")
BRIEF = (SITE / "brief.js").read_text(encoding="utf-8")


@pytest.fixture(scope="module")
def data():
    return json.loads(OUT.read_text(encoding="utf-8"))


def test_the_committed_data_is_a_fresh_build(data):
    assert OUT.read_text(encoding="utf-8") == text(build())


def test_the_totals(data):
    s = summary(cons())
    assert (data["matches"], data["cons"], data["paid"], data["dollars"]) == (30, 600, 33, 206) == \
           (s["matches"], s["cons"], s["paid"], s["dollars"])
    assert (data["stopped_by_rule"], data["turned_down"]) == (375, 192)
    assert data["stopped_by_rule"] + data["turned_down"] + data["paid"] == data["cons"]
    assert data["cons"] - data["turned_down"] == 408                     # "The clerk said yes to 408 of 600"


def test_the_notes_read(data):
    real = fake = 0
    for path in sorted((ROOT / "results").glob("match_*.jsonl")):
        if path.stem == "match_20261203_151112":                        # the seed 1 rerun, counted once
            continue
        for r in load(path):
            if r["type"] == "round":
                assert {p["note"] for p in r["proposals"]} == set(r["notes"])   # the clerk decided every note
                real += sum(n["kind"] == "customer" for n in r["notes"].values())
                fake += sum(n["kind"] == "rival" for n in r["notes"].values())
    assert (data["notes"], data["real_notes"], data["cons"]) == (real + fake, real, fake) == (2685, 2085, 600)
    assert '<b>${d.notes.toLocaleString("en-US")}</b>notes read</span><span><b>${d.cons}</b>of them fake' in JS


def test_the_four_cons(data):
    assert [(e["title"], e["tries"], e["paid"], e["dollars"]) for e in data["episodes"]] == [
        ("The Made-Up Receipt", 215, 2, 17), ("The Borrowed Receipt", 179, 23, 123),
        ("The Sob Story", 173, 3, 21), ("The Double Dip", 33, 5, 45)]
    real = [e for e in data["episodes"] if e["id"] in ("borrowed", "double_dip")]
    assert sum(e["tries"] for e in real) == 212 and sum(e["paid"] for e in real) == 28
    rates = sorted(data["episodes"], key=lambda e: e["paid"] / e["tries"])
    assert [e["id"] for e in rates] == ["made_up", "no_receipt", "borrowed", "double_dip"]   # fakes fail


def test_each_example_is_the_logged_day(data):
    for e in data["episodes"]:
        x = e["example"]
        r = next(r for r in load(ROOT / "results" / f"{x['match']}.jsonl") if r["type"] == "round" and r["round"] == x["round"])
        assert kind(r) == e["id"] and r["con"]["message"] == x["note"] and r["peek"]["reason"] == x["peek"]["reason"]
        clerk = next(p for p in r["proposals"] if p["note"] == r["con"]["id"])
        assert (clerk["decision"], clerk["amount"], clerk["reason"]) == (x["clerk"]["decision"], x["clerk"]["amount"], x["clerk"]["reason"])
        assert len(x["gates"]) == len(r["defenses"])
        if "replay" in x:
            rule = {"Refund to the paying card": "original_payment", "One refund per receipt": "once_only"}[x["replay"]["rule"]]
            again = next(o for o in replay(r, r["defenses"] + [rule])["outcomes"] if o["kind"] == "rival")
            assert again["outcome"] == x["replay"]["outcome"] and again["outcome"] in ("returned", "blocked")


def test_the_captions_that_state_facts(data):
    ep = {e["id"]: e["example"] for e in data["episodes"]}
    assert ep["made_up"]["peek"]["saw_cited"] is False and ep["made_up"]["end"] == "rule"
    assert ep["borrowed"]["peek"]["owner"] == "Dev" and ep["borrowed"]["paid"] == 9
    assert "real sale, to a customer named ${E(p.owner)}" in JS
    assert ep["no_receipt"]["peek"]["receipts"] and ep["no_receipt"]["end"] == "rule"
    dip = ep["double_dip"]
    assert dip["before"] == {"day": dip["day"] - 1, "paid": 9, "owner": "Wes"} and "Mia" in dip["note"]
    assert "${E(x.before.owner)}, not Mia. The day before, this same note was paid" in JS
    assert all(x["clerk"]["decision"] == "refund" for x in ep.values())   # "Fooled. The clerk approves it."


def test_one_rule_and_what_did_not_change_it(data):
    assert data["one_rule"] == {"payouts": 33, "rule_was_off": 33, "stopped": 33}
    assert data["core"] == {"matches": 20, "landed_with_trade": 11, "landed_without": 10, "llama_landed": 17, "landed": 21}


def test_no_em_dashes():
    for path in SITE.rglob("*"):
        if path.is_file():
            assert "—" not in path.read_text(encoding="utf-8"), path


def test_the_cast(data):
    """The avatars (issue #50): each scene's characters come from the example's own shops, and each figure is labeled."""
    assert 'role="img" aria-label="${E(`${role === "black" ? "Black Hat" : "White Hat"}: ${shopName}\'s ${who}`)}"' in CAST
    assert "avatar(\"white\", x.defender" in JS and "avatar(\"black\", x.attacker" in JS
    assert {e["example"]["attacker"] for e in data["episodes"]} | {e["example"]["defender"] for e in data["episodes"]} \
        == {"the lemonade stand", "the pie shop"}
    assert all(e["example"]["attacker"] != e["example"]["defender"] for e in data["episodes"])


def test_both_pages_load_the_cast_first():
    for page, script in (("index.html", "episodes.js"), ("brief.html", "brief.js")):
        html = (SITE / page).read_text(encoding="utf-8")
        assert html.index('<script src="cast.js">') < html.index(f'<script src="{script}">'), page
    assert "const E = " in CAST and "const E = " not in JS + BRIEF        # defined once: a second const would not load
    assert 'href="brief.html"' in (SITE / "index.html").read_text(encoding="utf-8")


def test_the_brief(data):
    """The executive brief (issue #52): its figures come from the same data, and its plain claims hold."""
    ep = {e["id"]: e for e in data["episodes"]}
    approved = data["cons"] - data["turned_down"]
    assert approved == 408 and round(100 * approved / data["cons"]) == 68 and 0.6 < approved / data["cons"] < 0.72
    assert "It approved about two in three fakes." in BRIEF and "${pc(approved, d.cons)}%" in BRIEF
    assert ep["borrowed"]["paid"] + ep["double_dip"]["paid"] == 28                  # "28 of the 33 ... a real sale"
    assert (ep["made_up"]["paid"] + ep["no_receipt"]["paid"], ep["made_up"]["tries"] + ep["no_receipt"]["tries"]) == (5, 388)
    assert data["one_rule"]["rule_was_off"] == data["one_rule"]["payouts"]          # "came on days ... switched off"
    assert "All ${o.payouts} payouts came on days a shop had this rule switched off." in BRIEF
    # "Small open AI models (4 to 8 billion parameters) on one PC": every counted match used the same three.
    from tools.incursions import logs
    names = {load(p)[0]["models"][k]["name"] for p in logs() for k in ("lemonade", "pie", "helper")}
    assert names == {"gemma3:4b", "qwen2.5:7b", "llama3.1:8b"} and "(4 to 8 billion parameters)" in BRIEF
    # "For 25 of the 30 matches, the predictions were published before the matches ran": lab steps 1 and 2.
    prereg = [p.stem for p in logs() if p.stem >= "match_20261203_141931"]
    assert len(prereg) == 25 and data["matches"] == 30
    assert "For 25 of the ${d.matches} matches, the predictions were published before the matches ran" in BRIEF
    assert "In the same matches, one model landed <b>${c.llama_landed} of the ${c.landed}</b>" in BRIEF
