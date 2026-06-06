from types import SimpleNamespace
import pytest


def _offer(short_name, name, monetization="FLATRATE"):
    return SimpleNamespace(
        monetization_type=monetization,
        package=SimpleNamespace(name=name, short_name=short_name),
    )


def _entry(title, object_type, offers):
    return SimpleNamespace(title=title, object_type=object_type, offers=offers)


@pytest.fixture
def make_offer():
    return _offer


@pytest.fixture
def make_entry():
    return _entry


@pytest.fixture
def sample_results():
    # One title on Netflix (subscribed) + Hayu (not subscribed),
    # one free title on BBC iPlayer (ADS monetization),
    # one title on a non-subscribed service only.
    return [
        _entry("Stranger Things", "SHOW",
               [_offer("nfx", "Netflix"), _offer("hay", "hayu")]),
        _entry("EastEnders", "SHOW",
               [_offer("bbc", "BBC iPlayer", monetization="ADS")]),
        _entry("Some Paramount Show", "SHOW",
               [_offer("pmp", "Paramount Plus")]),
    ]
