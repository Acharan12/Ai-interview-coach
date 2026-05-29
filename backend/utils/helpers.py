"""
Utility helpers shared across the backend.
"""

import json
from typing import Any, List


def safe_json_loads(value: str, default=None) -> Any:
    """Parse a JSON string, returning `default` on error."""
    try:
        return json.loads(value)
    except (json.JSONDecodeError, TypeError):
        return default if default is not None else []


def paginate(items: List, page: int, page_size: int) -> List:
    """Return a slice of items for the given page (1-indexed)."""
    start = (page - 1) * page_size
    return items[start: start + page_size]


def clamp(value: float, lo: float, hi: float) -> float:
    """Clamp a float between lo and hi."""
    return max(lo, min(hi, value))
