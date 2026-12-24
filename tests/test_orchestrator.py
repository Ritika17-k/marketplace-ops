import sys

sys.path.insert(0, "src")
import orchestrator as o

def down(*_):
    raise OSError("model not running")

def test_months():
    assert o.find_months("Why was Aug 2018 bad?") == ["2018-08-01"]
    assert o.find_months("compare 2018-07 and August 2018") == ["2018-07-01", "2018-08-01"]
    assert o.find_months("Why was August bad?") == []
    assert o.names_a_month("Why was August bad?")
    assert not o.names_a_month("Why may deliveries be late?")

def test_model_route():
    assert o.route("anything", lambda *_: "Predict.") == ("predict", "model")

def test_fallback_route():
    assert o.route("Why are orders late?", down) == ("investigate", "keywords")
    assert o.route("Top states by revenue", lambda *_: "no idea") == ("data", "keywords")

def test_asks_for_year(monkeypatch, tmp_path):
    monkeypatch.setattr(o, "LOG", tmp_path / "runs.jsonl")
    monkeypatch.setattr(o, "route", lambda q: ("investigate", "model"))
    assert "Which month" in o.handle("Why was August bad?")
    assert (tmp_path / "runs.jsonl").exists()