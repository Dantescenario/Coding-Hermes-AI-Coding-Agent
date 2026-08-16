from pathlib import Path

from fastapi import APIRouter
from pydantic import BaseModel

from app.services.code_indexer import CodeIndexer
from app.services.embedding_service import EmbeddingService
from app.services.vector_store import VectorStore
from app.services.retriever import Retriever
from app.services.prompt_builder import PromptBuilder
from app.services.llm_service import LLMService
from app.services.agent import CodingHermesAgent


router = APIRouter(
    prefix="/chat",
    tags=["Chat"],
)


class ChatRequest(BaseModel):
    message: str
    top_k: int = 3


class ChatResponse(BaseModel):
    response: str


# --------------------------------
# Repository configuration
# --------------------------------

REPOSITORY_PATH = Path(
    r"D:\coding_hermes\repositories\rag-based-ai"
)

REPOSITORY_NAME = "rag-based-ai"


# --------------------------------
# Build Coding Hermes
# --------------------------------

indexer = CodeIndexer()

chunks = indexer.index_repository(
    repository_path=REPOSITORY_PATH,
    repository_name=REPOSITORY_NAME,
)

embedding_service = EmbeddingService()

embeddings = embedding_service.embed(
    [chunk.content for chunk in chunks]
)

vector_store = VectorStore(
    dimension=len(embeddings[0])
)

vector_store.add(
    embeddings=embeddings,
    chunks=chunks,
)

retriever = Retriever(
    vector_store=vector_store,
    embedding_service=embedding_service,
)

prompt_builder = PromptBuilder()

llm_service = LLMService()

agent = CodingHermesAgent(
    retriever=retriever,
    prompt_builder=prompt_builder,
    llm_service=llm_service,
)


# --------------------------------
# Chat endpoint
# --------------------------------

@router.post(
    "",
    response_model=ChatResponse,
)
def chat(request: ChatRequest):

    response = agent.ask(
        query=request.message,
        top_k=request.top_k,
    )

    return ChatResponse(
        response=response
    )