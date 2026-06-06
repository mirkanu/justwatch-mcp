import pytest
import tools


@pytest.fixture(autouse=True)
def set_subscriptions(monkeypatch):
    """Ensure config.SUBSCRIPTIONS uses the expected default for all tool tests."""
    monkeypatch.setattr(tools.config, "SUBSCRIPTIONS", {"nfx", "bbc", "dnp", "amp", "atp", "itv", "al4"})


def test_subscription_filter(monkeypatch, sample_results):
    monkeypatch.setattr(tools, "jw_search", lambda **kw: sample_results)
    out = tools.search_content("anything")
    titles = {r["title"]: r["services"] for r in out}
    assert titles["Stranger Things"] == ["Netflix"]   # hayu excluded
    assert titles["EastEnders"] == ["BBC iPlayer"]     # ADS service included
    assert "Some Paramount Show" not in titles          # non-subscribed dropped


def test_result_fields(monkeypatch, sample_results):
    monkeypatch.setattr(tools, "jw_search", lambda **kw: sample_results)
    out = tools.search_content("anything")
    for r in out:
        assert set(r.keys()) == {"title", "type", "services"}
        assert r["type"] in {"movie", "show"}


def test_content_type_filter(monkeypatch, sample_results):
    captured = {}

    def fake(**kw):
        captured.update(kw)
        return sample_results

    monkeypatch.setattr(tools, "jw_search", fake)
    tools.search_content("x", content_type="movie")
    assert captured["object_types"] == ["MOVIE"]


def test_check_title_available(monkeypatch, sample_results):
    monkeypatch.setattr(tools, "jw_search", lambda **kw: sample_results)
    res = tools.check_title("Stranger Things")
    assert res["available"] is True
    assert res["services"] == ["Netflix"]


def test_check_title_unavailable(monkeypatch, sample_results):
    monkeypatch.setattr(tools, "jw_search", lambda **kw: sample_results)
    res = tools.check_title("Some Paramount Show")
    assert res["available"] is False
    assert res["services"] == []
