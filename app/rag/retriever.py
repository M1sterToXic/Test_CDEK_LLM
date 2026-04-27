import re

from app.rag.loader import KnowledgeDoc


class KnowledgeRetriever:
    def __init__(self, docs: list[KnowledgeDoc], top_k: int = 3) -> None:
        self.docs = docs
        self.top_k = top_k

    def retrieve(
        self,
        query: str,
        selected_country: str | None,
        requires_country: bool,
    ) -> list[KnowledgeDoc]:
        candidates = self._select_candidates(query, selected_country, requires_country)
        if not candidates:
            return []
        query_tokens = self._tokenize(query)
        ranked = sorted(
            candidates,
            key=lambda doc: self._score(query_tokens, self._tokenize(doc.text)),
            reverse=True,
        )
        top_docs = ranked[: self.top_k]
        if requires_country and top_docs:
            return top_docs[:1]
        return top_docs

    def _select_candidates(
        self,
        query: str,
        selected_country: str | None,
        requires_country: bool,
    ) -> list[KnowledgeDoc]:
        if requires_country:
            if not selected_country:
                return []
            return [
                doc
                for doc in self.docs
                if doc.category == "country" and doc.country == selected_country
            ]
        base_docs = [doc for doc in self.docs if doc.category != "country"]
        if selected_country and self._mentions_country(query):
            country_docs = [
                doc
                for doc in self.docs
                if doc.category == "country" and doc.country == selected_country
            ]
            return base_docs + country_docs
        return base_docs

    def _mentions_country(self, text: str) -> bool:
        lowered = text.lower()
        return any(
            token in lowered
            for token in ["герм", "немец", "germany", "франц", "france", "париж", "берлин"]
        )

    def _tokenize(self, text: str) -> set[str]:
        return set(re.findall(r"[\w\-]+", text.lower(), flags=re.UNICODE))

    def _score(self, query_tokens: set[str], doc_tokens: set[str]) -> int:
        return len(query_tokens.intersection(doc_tokens))
