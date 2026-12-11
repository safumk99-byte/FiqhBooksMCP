"""Normalization helpers for live Turath API responses."""

from __future__ import annotations

import json
from typing import Any


def normalize_turath_search_response(
    payload: Any,
    *,
    query: str,
    params: dict[str, object],
) -> dict[str, Any]:
    """Validate and normalize Turath /search response without storing/indexing it."""
    if not isinstance(payload, dict):
        raise ValueError("Turath search returned an unexpected response")

    raw_data = payload.get("data")
    if not isinstance(raw_data, list):
        raise ValueError("Turath search response is missing its results array")

    normalized: list[dict[str, Any]] = []
    for position, raw_hit in enumerate(raw_data):
        if not isinstance(raw_hit, dict):
            continue

        hit = dict(raw_hit)
        metadata = hit.get("meta", {})
        if isinstance(metadata, str):
            try:
                metadata = json.loads(metadata) if metadata else {}
            except (TypeError, ValueError) as exc:
                raise ValueError(
                    f"Turath search result {position} contains invalid metadata JSON"
                ) from exc
        if not isinstance(metadata, dict):
            metadata = {}

        hit["meta"] = metadata
        book_id = hit.get("book_id")
        if isinstance(book_id, int) and book_id > 0:
            hit["book_url"] = f"https://app.turath.io/book/{book_id}"
        normalized.append(hit)

    try:
        total = int(payload.get("count", len(normalized)))
    except (TypeError, ValueError):
        total = len(normalized)

    return {
        "provider": "turath",
        "search_mode": "live_full_text",
        "local_indexing_required": False,
        "query": query,
        "filters": {key: value for key, value in params.items() if key not in {"q", "ver"}},
        "total_matches": total,
        "returned_matches": len(normalized),
        "results": normalized,
    }

def validate_turath_search_options(
    *, precision: int | None, sort_field: str | None
) -> str | None:
    """Validate the option values supported by Turath's public search API."""
    if precision is not None and not 0 <= precision <= 3:
        raise ValueError("precision must be between 0 and 3")

    normalized_sort = sort_field.strip() if sort_field is not None else None
    if normalized_sort and normalized_sort != "page_id":
        raise ValueError("sort_field must be 'page_id'")
    return normalized_sort or None

