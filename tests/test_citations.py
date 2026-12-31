"""Source ids: stable, and an id no tool returned is caught."""

from analyst.citations import check_citations, cited_ids


def test_ids_count_up_per_kind_and_the_same_source_keeps_its_id(registry):
    def add(kind, key):
        return registry.add(kind, key, "label", "https://example.com", "detail")
    assert [add("data", "a"), add("text", "b"), add("data", "c"), add("data", "a")] == ["D1", "T1", "D2", "D1"]


def test_made_up_citation_is_caught(registry):
    registry.add("data", "a", "label", "https://example.com", "detail")
    cited, unknown = check_citations("Revenue was USD 5 million [D1], up a lot [D9][T1].", registry)
    assert [s.id for s in cited] == ["D1"]
    assert unknown == ["D9", "T1"]


def test_cited_ids_in_order_without_repeats():
    assert cited_ids("a [T2] b [D1][T2] c [X1] (D3)") == ["T2", "D1"]
