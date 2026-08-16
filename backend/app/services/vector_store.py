import faiss
import numpy as np

from app.models.code_chunk import CodeChunk


class VectorStore:

    def __init__(self, dimension: int):

        self.dimension = dimension

        self.index = faiss.IndexFlatIP(
            dimension
        )

        self.chunks: list[CodeChunk] = []

    def add(
        self,
        embeddings: list[list[float]],
        chunks: list[CodeChunk],
    ):

        if len(embeddings) != len(chunks):
            raise ValueError(
                "Number of embeddings must match "
                "number of chunks"
            )

        if not embeddings:
            return

        vectors = np.array(
            embeddings,
            dtype="float32",
        )

        if vectors.ndim != 2:
            raise ValueError(
                "Embeddings must be a 2D array"
            )

        if vectors.shape[1] != self.dimension:
            raise ValueError(
                f"Embedding dimension {vectors.shape[1]} "
                f"does not match vector store dimension "
                f"{self.dimension}"
            )

        faiss.normalize_L2(vectors)

        self.index.add(vectors)

        self.chunks.extend(chunks)

    def search(
        self,
        embedding: list[float],
        top_k: int = 5,
    ) -> list[dict]:

        if not embedding:
            return []

        if not self.chunks:
            return []

        query_vector = np.array(
            [embedding],
            dtype="float32",
        )

        if query_vector.shape[1] != self.dimension:
            raise ValueError(
                f"Query embedding dimension "
                f"{query_vector.shape[1]} does not match "
                f"vector store dimension "
                f"{self.dimension}"
            )

        faiss.normalize_L2(query_vector)

        result_count = min(
            top_k,
            len(self.chunks),
        )

        if result_count <= 0:
            return []

        distances, indices = self.index.search(
            query_vector,
            result_count,
        )

        results = []

        for score, index in zip(
            distances[0],
            indices[0],
        ):

            if index < 0:
                continue

            if index >= len(self.chunks):
                continue

            results.append(
                {
                    "chunk": self.chunks[index],
                    "score": float(score),
                }
            )

        return results