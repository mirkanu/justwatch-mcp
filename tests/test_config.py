import config


def test_subscriptions_default(monkeypatch):
    monkeypatch.delenv("SUBSCRIPTIONS", raising=False)
    assert config.load_subscriptions() == {"nfx", "dnp", "amp", "atp", "bbc", "itv", "al4"}


def test_subscriptions_env(monkeypatch):
    monkeypatch.setenv("SUBSCRIPTIONS", "nfx,dnp")
    assert config.load_subscriptions() == {"nfx", "dnp"}


def test_subscriptions_whitespace(monkeypatch):
    monkeypatch.setenv("SUBSCRIPTIONS", "nfx, dnp")
    assert config.load_subscriptions() == {"nfx", "dnp"}


def test_region_default(monkeypatch):
    monkeypatch.delenv("JUSTWATCH_REGION", raising=False)
    import importlib
    importlib.reload(config)
    assert config.REGION == "GB"


def test_region_env(monkeypatch):
    monkeypatch.setenv("JUSTWATCH_REGION", "GB")
    import importlib
    importlib.reload(config)
    assert config.REGION == "GB"
