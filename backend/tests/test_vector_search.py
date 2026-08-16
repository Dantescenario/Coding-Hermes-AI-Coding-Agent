from pathlib import Path

from app.services.code_indexer import CodeIndexer
from app.services.embedding_service import EmbeddingService
from app.services.vector_store import VectorStore
from app.services.retriever import Retriever


# --------------------------------
# Configuration
# --------------------------------

repository_path = Path(
    r"D:\coding_hermes\repositories\rag-based-ai"
)

repository_name = "rag-based-ai"


# --------------------------------
# 1. Index repository
# --------------------------------

print("Indexing repository...")

indexer = CodeIndexer()

chunks = indexer.index_repository(
    repository_path=repository_path,
    repository_name=repository_name,
)

print(f"Indexed chunks: {len(chunks)}")


# --------------------------------
# 2. Generate embeddings
# --------------------------------

print("\nGenerating embeddings...")

embedding_service = EmbeddingService()

texts = [
    chunk.content
    for chunk in chunks
]

embeddings = embedding_service.embed(
    texts
)

print(
    f"Generated embeddings: {len(embeddings)}"
)

print(
    f"Embedding dimension: {len(embeddings[0])}"
)


# --------------------------------
# 3. Create vector store
# --------------------------------

print("\nCreating vector store...")

vector_store = VectorStore(
    dimension=len(embeddings[0])
)

vector_store.add(
    embeddings=embeddings,
    chunks=chunks,
)

print("Vector store created.")


# --------------------------------
# 4. Create retriever
# --------------------------------

retriever = Retriever(
    vector_store=vector_store,
    embedding_service=embedding_service,
)

print("Retriever created.")


# --------------------------------
# 5. Search
# --------------------------------

query = (
    "Where does the code generate "
    "a response from the language model?"
)

print("\nQuery:")
print(query)

results = retriever.search(
    query=query,
    top_k=3,
)


# --------------------------------
# 6. Display results
# --------------------------------

print("\nSearch results:")

for i, result in enumerate(
    results,
    start=1,
):

    chunk = result["chunk"]

    print("\n" + "=" * 60)

    print(f"Result #{i}")

    print(
        f"File: {chunk.file_path}"
    )

    print(
        f"Symbol: {chunk.symbol_name}"
    )

    print(
        f"Type: {chunk.symbol_type}"
    )

    print(
        f"Parent: {chunk.parent}"
    )

    print(
        f"Lines: "
        f"{chunk.start_line}-"
        f"{chunk.end_line}"
    )

    print(
        f"Score: {result['score']:.4f}"
    )

    print("\nCode:")

    print(chunk.content)