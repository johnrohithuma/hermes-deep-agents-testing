import pytest

from unified_research.repository import RepositoryError, ResearchRepository


def test_customer_a_cannot_read_customer_b_document() -> None:
    repo = ResearchRepository("customer_a")
    with pytest.raises(RepositoryError):
        repo.get_document("BETA-001")


def test_customer_b_cannot_read_customer_a_document() -> None:
    repo = ResearchRepository("customer_b")
    with pytest.raises(RepositoryError):
        repo.get_document("ALPHA-001")


def test_search_returns_only_active_customer_documents() -> None:
    repo = ResearchRepository("customer_a")
    results = repo.search_documents(
        "Lumena LMN-101 Comparator One Comparator Two Chronic Condition Alpha",
        max_results=10,
    )
    assert len(results) >= 4
    assert all(item["document_id"].startswith("ALPHA-") for item in results)


def test_customer_specification_contains_product_mapping() -> None:
    alpha = ResearchRepository("customer_a").get_customer_specification()
    beta = ResearchRepository("customer_b").get_customer_specification()
    assert alpha["product"]["name"] == "Lumena"
    assert "LMN-101" in alpha["product"]["synonyms"]
    assert alpha["associated_diseases"] == ["Chronic Condition Alpha"]
    assert [item["name"] for item in alpha["competing_drugs"]] == [
        "Comparator One",
        "Comparator Two",
    ]
    assert beta["product"]["name"] == "Novexa"
