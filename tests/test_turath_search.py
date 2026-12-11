import pytest

from app.turath import normalize_turath_search_response


def test_normalizes_live_turath_search_hits_and_keeps_source_metadata():
    payload = {
        "count": 2,
        "data": [
            {
                "author_id": 51,
                "book_id": 9953,
                "cat_id": 6,
                "meta": '{"author_name":"القشيري","book_name":"الرسالة","page":20,"vol":"1"}',
                "snip": "نص مطابق",
                "text": "النص العربي الكامل",
            },
            {
                "author_id": 10,
                "book_id": 123,
                "cat_id": 4,
                "meta": {},
                "snip": "مقتطف",
                "text": "نص",
            },
        ],
    }

    result = normalize_turath_search_response(
        payload,
        query="التوكل",
        params={"q": "التوكل", "ver": 3, "author": 51},
    )

    assert result["provider"] == "turath"
    assert result["search_mode"] == "live_full_text"
    assert result["local_indexing_required"] is False
    assert result["total_matches"] == 2
    assert result["returned_matches"] == 2
    assert result["filters"] == {"author": 51}
    assert result["results"][0]["meta"]["page"] == 20
    assert result["results"][0]["text"] == "النص العربي الكامل"
    assert result["results"][0]["book_url"] == "https://app.turath.io/book/9953"


def test_rejects_unexpected_search_response_shape():
    with pytest.raises(ValueError, match="results array"):
        normalize_turath_search_response(
            {"count": 0},
            query="فقه",
            params={"q": "فقه", "ver": 3},
        )


def test_rejects_malformed_result_metadata():
    with pytest.raises(ValueError, match="invalid metadata JSON"):
        normalize_turath_search_response(
            {"count": 1, "data": [{"meta": "{bad json"}]},
            query="فقه",
            params={"q": "فقه", "ver": 3},
        )
