import json
from mitsscan import arguments
from test_pipeline import fixture


def test_selectors_preserve_internal_names():
    assert arguments([]) == ["--pipeline", "both"]
    assert arguments(["--pipeline", "its"]) == ["--pipeline", "itsme"]
    assert arguments(["--pipeline=mito"]) == ["--pipeline=mitolooper"]
    assert arguments(["--branch", "mito"]) == ["--branch", "mito"]


def test_combined_manifests_and_order(fixture):
    code, events = fixture["run"](
        {"novoplasty": {"circular": True, "complete": True}},
        arguments(["--itsme-db", str(fixture["itsmedb"]), "--recovery-policy", "circle-first"]))
    assert code == 0
    tools = [item["tool"] for item in events]
    assert tools.index("novoplasty") < tools.index("itsme")
    assert "metaspades" not in tools
    for branch, name in (("MitoLooper", "MitoMine"), ("ITSME", "ITSME")):
        path = fixture["out"] / "W30877" / branch / "results.json"
        report = json.loads(path.read_text())
        assert report["pipeline"] == name
        assert report["execution"]["requested"]
        assert (path.parent / report["summary"]).is_file()
