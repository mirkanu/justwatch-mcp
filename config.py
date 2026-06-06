import os

_DEFAULT_SUBSCRIPTIONS = "nfx,dnp,amp,atp,bbc,itv,al4"

REGION = os.environ.get("JUSTWATCH_REGION", "GB")


def load_subscriptions() -> set[str]:
    raw = os.environ.get("SUBSCRIPTIONS", _DEFAULT_SUBSCRIPTIONS)
    return {part.strip() for part in raw.split(",") if part.strip()}


SUBSCRIPTIONS: set[str] = load_subscriptions()
