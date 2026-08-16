from pathlib import Path

from app.services.code_indexer import CodeIndexer
from app.services.embedding_service import EmbeddingService
from app.services.vector_store import VectorStore
from app.services.retriever import Retriever
from app.services.prompt_builder import PromptBuilder
from app.services.llm_service import LLMService
from app.services.agent import CodingHermesAgent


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

print(
    f"Indexed chunks: {len(chunks)}"
)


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


# --------------------------------
# 3. Create vector store
# --------------------------------

vector_store = VectorStore(
    dimension=len(embeddings[0])
)

vector_store.add(
    embeddings=embeddings,
    chunks=chunks,
)

print("Vector store ready.")


# --------------------------------
# 4. Create Retriever
# --------------------------------

retriever = Retriever(
    vector_store=vector_store,
    embedding_service=embedding_service,
)


# --------------------------------
# 5. Create other services
# --------------------------------

prompt_builder = PromptBuilder()

llm_service = LLMService()


# --------------------------------
# 6. Create Coding Hermes
# --------------------------------

agent = CodingHermesAgent(
    retriever=retriever,
    prompt_builder=prompt_builder,
    llm_service=llm_service,
)


# --------------------------------
# 7. Ask Hermes
# --------------------------------

query = (
    "Where does this project generate "
    "the response from the language model?"
)

print("\n")
print("=" * 60)
print("USER:")
print(query)
print("=" * 60)


response = agent.ask(
    query=query,
    top_k=3,
)


# --------------------------------
# 8. Display answer
# --------------------------------

print("\nCODING HERMES:")
print(response)