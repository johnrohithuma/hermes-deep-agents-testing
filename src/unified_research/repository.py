from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

PROJECT_ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = PROJECT_ROOT / "data"


class RepositoryError(RuntimeError):
    """Raised when a customer attempts an invalid repository operation."""


class ResearchRepository:
    """Customer-scoped, read-only access to mock research data.

    The repository enforces customer isolation in normal Python code. The model is
    never trusted to remember which customer it is serving.
    """

    def __init__(self, customer_id: str) -> None:
        self.customer_id = customer_id
        self._spec = self._load_json(DATA_DIR / "customer_specs" / f"{customer_id}.json")
        self._documents = self._load_json(DATA_DIR / "documents" / "documents.json")

    @staticmethod
    def _load_json(path: Path) -> Any:
        if not path.exists():
            raise RepositoryError(f"Required data file does not exist: {path}")
        with path.open("r", encoding="utf-8") as handle:
            return json.load(handle)

    def get_customer_specification(self) -> dict[str, Any]:
        return dict(self._spec)

    def _allowed(self, document: dict[str, Any]) -> bool:
        return self.customer_id in document.get("allowed_customers", [])

    def list_documents(self) -> list[dict[str, Any]]:
        return [self._public_summary(doc) for doc in self._documents if self._allowed(doc)]

    def search_documents(self, query: str, max_results: int = 5) -> list[dict[str, Any]]:
        if not query or not query.strip():
            raise RepositoryError("Search query cannot be empty.")
        if max_results < 1 or max_results > 20:
            raise RepositoryError("max_results must be between 1 and 20.")

        query_terms = self._tokenize(query)
        ranked: list[tuple[int, dict[str, Any]]] = []
        for document in self._documents:
            if not self._allowed(document):
                continue
            searchable = " ".join(
                [
                    document.get("title", ""),
                    document.get("abstract", ""),
                    document.get("body", ""),
                    " ".join(document.get("keywords", [])),
                ]
            )
            terms = self._tokenize(searchable)
            score = len(query_terms & terms)
            if score > 0:
                ranked.append((score, document))

        ranked.sort(key=lambda item: (item[0], item[1].get("year", 0)), reverse=True)
        return [
            {**self._public_summary(document), "search_score": score}
            for score, document in ranked[:max_results]
        ]

    def get_document(self, document_id: str) -> dict[str, Any]:
        for document in self._documents:
            if document.get("document_id") != document_id:
                continue
            if not self._allowed(document):
                raise RepositoryError(
                    f"Document {document_id!r} is not available to customer {self.customer_id!r}."
                )
            return {key: value for key, value in document.items() if key != "allowed_customers"}
        raise RepositoryError(f"Unknown document_id: {document_id}")

    @staticmethod
    def _public_summary(document: dict[str, Any]) -> dict[str, Any]:
        return {
            "document_id": document["document_id"],
            "title": document["title"],
            "year": document["year"],
            "source": document["source"],
            "abstract": document["abstract"],
            "sentiment": document["sentiment"],
        }

    @staticmethod
    def _tokenize(text: str) -> set[str]:
        return {token.lower() for token in re.findall(r"[A-Za-z0-9-]+", text) if len(token) > 2}
