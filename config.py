import os

from dotenv import load_dotenv

load_dotenv()  # reads .env from cwd; safe no-op if file absent

_DEFAULT_SUBSCRIPTIONS = "nfx,dnp,amp,atp,bbc,itv,al4"

REGION = os.environ.get("JUSTWATCH_REGION", "GB")


def load_subscriptions() -> set[str]:
    raw = os.environ.get("SUBSCRIPTIONS", _DEFAULT_SUBSCRIPTIONS)
    return {part.strip() for part in raw.split(",") if part.strip()}


SUBSCRIPTIONS: set[str] = load_subscriptions()
