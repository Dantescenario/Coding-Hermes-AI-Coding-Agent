from pathlib import Path

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

from app.services.agent_service import AgentService
from app.services.repository_scanner import RepositoryScanner
from app.services.embedding_service import EmbeddingService
from app.services.vector_store import VectorStore
from app.services.retriever import Retriever
from app.services.llm_service import LLMService
from app.services.code_change_service import CodeChangeService
from app.services.change_validator import ChangeValidator
from app.services.file_editor import FileEditor
from app.services.test_runner import TestRunner
from app.services.code_modification_service import (
    CodeModificationService,
)
from app.services.file_snapshot_service import (
    FileSnapshotService,
)
from app.services.test_discovery_service import (
    TestDiscoveryService,
)
from app.services.repair_service import RepairService
from app.services.code_indexer import CodeIndexer


# ==========================================================
# FastAPI
# ==========================================================

app = FastAPI(
    title="Coding Hermes",
    version="0.1.0",
    description="AI Software Engineering Agent",
)


# ==========================================================
# Configuration
# ==========================================================

# main.py:
# D:\coding_hermes\backend\app\main.py
#
# parents[0] -> D:\coding_hermes\backend\app
# parents[1] -> D:\coding_hermes\backend
# parents[2] -> D:\coding_hermes
#
# Therefore the repository is:
#
# D:\coding_hermes\repositories\rag-based-ai

PROJECT_ROOT = Path(__file__).resolve().parents[2]

REPOSITORY_ROOT = (
    PROJECT_ROOT
    / "repositories"
    / "rag-based-ai"
)


# ==========================================================
# Request Model
# ==========================================================

class AgentRequest(BaseModel):
    request: str


# ==========================================================
# Create Agent
# ==========================================================

def create_agent() -> AgentService:

    print("\n" + "=" * 60)
    print("CREATING CODING HERMES AGENT")
    print("=" * 60)

    print(
        f"\nRepository:\n{REPOSITORY_ROOT}"
    )

    # ------------------------------------------------------
    # Verify repository
    # ------------------------------------------------------

    if not REPOSITORY_ROOT.exists():

        raise FileNotFoundError(
            "Repository does not exist:\n"
            f"{REPOSITORY_ROOT}"
        )

    # ------------------------------------------------------
    # 1. Embedding Service
    # ------------------------------------------------------

    embedding_service = EmbeddingService()

    print(
        "\nEmbeddingService created."
    )

    # ------------------------------------------------------
    # 2. Code Indexing
    # ------------------------------------------------------

    indexer = CodeIndexer()

    chunks = indexer.index_repository(
        repository_path=REPOSITORY_ROOT,
        repository_name="rag-based-ai",
    )

    print(
        f"Indexed chunks: {len(chunks)}"
    )

    if not chunks:

        raise RuntimeError(
            "No code chunks were indexed from "
            f"{REPOSITORY_ROOT}"
        )

    # ------------------------------------------------------
    # 3. Generate Embeddings
    # ------------------------------------------------------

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

    if not embeddings:

        raise RuntimeError(
            "Embedding service returned no embeddings."
        )

    # ------------------------------------------------------
    # 4. Vector Store
    # ------------------------------------------------------

    dimension = len(embeddings[0])

    print(
        f"Embedding dimension: {dimension}"
    )

    vector_store = VectorStore(
        dimension=dimension
    )

    vector_store.add(
        embeddings=embeddings,
        chunks=chunks,
    )

    print(
        f"Vector store chunks: "
        f"{len(vector_store.chunks)}"
    )

    # ------------------------------------------------------
    # 5. Retriever
    # ------------------------------------------------------

    retriever = Retriever(
        vector_store=vector_store,
        embedding_service=embedding_service,
    )

    print(
        "Retriever created."
    )

    # ------------------------------------------------------
    # 6. LLM Service
    # ------------------------------------------------------

    llm_service = LLMService()

    print(
        "LLMService created."
    )

    # ------------------------------------------------------
    # 7. Code Change Service
    # ------------------------------------------------------

    code_change_service = CodeChangeService(
        llm_service=llm_service,
    )

    print(
        "CodeChangeService created."
    )

    # ------------------------------------------------------
    # 8. Change Validator
    # ------------------------------------------------------

    validator = ChangeValidator(
        repository_root=REPOSITORY_ROOT,
    )

    print(
        "ChangeValidator created."
    )

    # ------------------------------------------------------
    # 9. File Editor
    # ------------------------------------------------------

    editor = FileEditor(
        repository_root=REPOSITORY_ROOT,
    )

    print(
        "FileEditor created."
    )

    # ------------------------------------------------------
    # 10. Test Runner
    # ------------------------------------------------------

    test_runner = TestRunner(
        repository_root=REPOSITORY_ROOT,
    )

    print(
        "TestRunner created."
    )

    # ------------------------------------------------------
    # 11. Code Modification Service
    # ------------------------------------------------------

    modification_service = (
        CodeModificationService(
            repository_root=REPOSITORY_ROOT,
            validator=validator,
            editor=editor,
            test_runner=test_runner,
        )
    )

    print(
        "CodeModificationService created."
    )

    # ------------------------------------------------------
    # 12. Snapshot Service
    # ------------------------------------------------------

    snapshot_service = FileSnapshotService(
        repository_root=REPOSITORY_ROOT,
    )

    print(
        "FileSnapshotService created."
    )

    # ------------------------------------------------------
    # 13. Test Discovery Service
    # ------------------------------------------------------

    test_discovery_service = (
        TestDiscoveryService(
            repository_root=REPOSITORY_ROOT,
        )
    )

    print(
        "TestDiscoveryService created."
    )

    # ------------------------------------------------------
    # 14. Repair Service
    # ------------------------------------------------------

    repair_service = RepairService(
        change_service=code_change_service,
        modification_service=modification_service,
        snapshot_service=snapshot_service,
        test_discovery_service=test_discovery_service,
    )

    print(
        "RepairService created."
    )

    # ------------------------------------------------------
    # 15. Agent Service
    # ------------------------------------------------------

    agent_service = AgentService(
        repository_root=REPOSITORY_ROOT,
        repository_scanner=RepositoryScanner(),
        retriever=retriever,
        code_change_service=code_change_service,
        modification_service=modification_service,
        repair_service=repair_service,
        test_discovery_service=test_discovery_service,
        llm_service=llm_service,
    )

    print(
        "AgentService created."
    )

    return agent_service


# ==========================================================
# Health
# ==========================================================

@app.get("/")
def root():

    return {
        "name": "Coding Hermes",
        "status": "running",
        "version": "0.1.0",
    }


@app.get("/health")
def health():

    return {
        "status": "healthy",
    }


# ==========================================================
# Agent Endpoint
# ==========================================================

@app.post("/agent/run")
def run_agent(
    request: AgentRequest,
):

    if not request.request.strip():

        raise HTTPException(
            status_code=400,
            detail="Request cannot be empty.",
        )

    try:

        agent = create_agent()

        result = agent.run(
            request.request
        )

        return result

    except HTTPException:
        raise

    except Exception as error:

        print(
            "\n" + "=" * 60
        )

        print(
            "AGENT ERROR"
        )

        print(
            "=" * 60
        )

        print(
            repr(error)
        )

        raise HTTPException(
            status_code=500,
            detail=str(error),
        )