from app.services.embedding_service import EmbeddingService
from app.services.vector_store import VectorStore


class Retriever:

    def __init__(
        self,
        vector_store: VectorStore,
        embedding_service: EmbeddingService,
    ):
        self.vector_store = vector_store
        self.embedding_service = embedding_service

    def search(
        self,
        query: str,
        top_k: int = 5,
    ) -> list[dict]:

        if not query or not query.strip():
            return []

        if len(self.vector_store.chunks) == 0:
            return []

        embeddings = self.embedding_service.embed(
            [query]
        )

        if not embeddings:
            return []

        query_embedding = embeddings[0]

        if not query_embedding:
            return []

        return self.vector_store.search(
            embedding=query_embedding,
            top_k=top_k,
        )