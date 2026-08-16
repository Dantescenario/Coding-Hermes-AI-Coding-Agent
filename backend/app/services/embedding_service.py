import requests


class EmbeddingService:

    OLLAMA_URL = "http://localhost:11434/api/embed"
    MODEL_NAME = "bge-m3"

    def embed(
        self,
        texts: list[str],
    ) -> list[list[float]]:

        response = requests.post(
            self.OLLAMA_URL,
            json={
                "model": self.MODEL_NAME,
                "input": texts,
            },
            timeout=120,
        )

        response.raise_for_status()

        data = response.json()

        if "embeddings" not in data:
            raise RuntimeError(
                "Ollama response did not contain embeddings"
            )

        return data["embeddings"]