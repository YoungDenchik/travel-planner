import time
from typing import Optional

import httpx

from app.config import ARTIC_BASE_URL, ARTIC_CACHE_TTL_SECONDS, ARTIC_REQUEST_TIMEOUT

# Module-level TTL cache: external_id -> (artwork_dict, timestamp)
_cache: dict[int, tuple[dict, float]] = {}


def get_artwork(external_id: int) -> Optional[dict]:
    """
    Fetch a single artwork from the Art Institute of Chicago API.
    Responses are cached in-memory for ARTIC_CACHE_TTL_SECONDS seconds.
    Returns the artwork data dict, or None if not found / request fails.
    """
    cached = _cache.get(external_id)
    if cached is not None:
        data, ts = cached
        if time.monotonic() - ts < ARTIC_CACHE_TTL_SECONDS:
            return data

    url = f"{ARTIC_BASE_URL}/artworks/{external_id}"
    try:
        response = httpx.get(
            url,
            params={"fields": "id,title"},
            timeout=ARTIC_REQUEST_TIMEOUT,
        )
        if response.status_code == 200:
            data = response.json().get("data")
            if data is not None:
                _cache[external_id] = (data, time.monotonic())
            return data
        return None
    except httpx.RequestError:
        return None
