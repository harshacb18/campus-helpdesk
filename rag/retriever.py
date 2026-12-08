from rag.vector_store import CampusVectorStore


class CampusRetriever:
    def __init__(self):
        self.vector_store = CampusVectorStore()

    def retrieve(self, query: str, category: str = "", top_k: int = 6) -> list[dict]:
        search_query = f"{category} {query}".strip()
        return self.vector_store.search(search_query, top_k=top_k)
