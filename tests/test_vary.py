from fastapi.vary import merge_vary, split_vary, with_accept


def test_split_vary_deduplicates():
    assert split_vary("Accept, accept, Accept-Language") == [
        "Accept",
        "Accept-Language",
    ]
    assert split_vary(None) == []
    assert split_vary("  ") == []


def test_merge_vary_preserves_order():
    assert merge_vary("Accept-Language", "Accept") == "Accept-Language, Accept"
    assert merge_vary("Accept", "Accept") == "Accept"


def test_with_accept_appends_when_missing():
    assert with_accept(None) == "Accept"
    assert with_accept("Accept-Language") == "Accept-Language, Accept"
    assert with_accept("Accept") == "Accept"
