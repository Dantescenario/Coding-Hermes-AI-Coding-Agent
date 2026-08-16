from app.services.embedding_service import EmbeddingService


service = EmbeddingService()

texts = [
    "This function generates an LLM response.",
    "This function converts a video to an MP3 file.",
]

embeddings = service.embed(texts)

print(f"Number of embeddings: {len(embeddings)}")
print(f"Embedding dimensions: {len(embeddings[0])}")