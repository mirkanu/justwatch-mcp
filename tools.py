import config
from simplejustwatchapi.justwatch import search as jw_search
from simplejustwatchapi.exceptions import JustWatchApiError, JustWatchHttpError

_SUBSCRIPTION_MONETIZATION = {"FLATRATE", "ADS"}


def _subscribed_services(entry) -> list[str]:
    """Filter offers to subscribed short_names, dedupe by name preserving order."""
    return list(dict.fromkeys(
        offer.package.name
        for offer in entry.offers
        if offer.package.short_name in config.SUBSCRIPTIONS
        and offer.monetization_type in _SUBSCRIPTION_MONETIZATION
    ))


def search_content(query: str, content_type: str | None = None) -> list[dict]:
    """Search JustWatch for content matching query, filtered to subscribed services.

    Args:
        query: Search term (title or keywords).
        content_type: Optional filter — "movie" or "show". None returns both.

    Returns:
        List of dicts with keys: title (str), type (str), services (list[str]).
        Only entries available on at least one subscribed service are included.
    """
    object_types = None
    if content_type == "movie":
        object_types = ["MOVIE"]
    elif content_type == "show":
        object_types = ["SHOW"]

    try:
        results = jw_search(
            title=query,
            country=config.REGION,
            language="en",
            count=20,
            best_only=True,
            providers=list(config.SUBSCRIPTIONS),
            object_types=object_types,
        )
    except (JustWatchHttpError, JustWatchApiError) as exc:
        return [{"error": str(exc)}]
    output = []
    for entry in results:
        services = _subscribed_services(entry)
        if services:
            output.append({
                "title": entry.title,
                "type": entry.object_type.lower(),
                "services": services,
            })
    return output


def check_title(title: str) -> dict:
    """Check whether a specific title is available on any subscribed service.

    Args:
        title: Exact title to look up (case-insensitive match against JustWatch results).

    Returns:
        Dict with keys: available (bool), title (str), services (list[str]).
        If unavailable or not found, available=False and services=[].
    """
    try:
        results = jw_search(
            title=title,
            country=config.REGION,
            language="en",
            count=10,  # was 5; exact-title scan needs sufficient candidates
            best_only=True,
            providers=list(config.SUBSCRIPTIONS),
        )
    except (JustWatchHttpError, JustWatchApiError) as exc:
        return {"available": False, "title": title, "services": [], "error": str(exc)}
    for entry in results:
        if entry.title.lower() == title.lower():
            services = _subscribed_services(entry)
            if services:
                return {"available": True, "title": entry.title, "services": services}
    return {"available": False, "title": title, "services": []}
