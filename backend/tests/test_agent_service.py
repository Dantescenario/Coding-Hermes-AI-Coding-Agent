from pathlib import Path

from app.services.agent_service import AgentService
from app.services.embedding_service import EmbeddingService
from app.services.vector_store import VectorStore
from app.services.retriever import Retriever
from app.services.llm_service import LLMService
from app.services.code_indexer import CodeIndexer
from app.services.code_change_service import CodeChangeService
from app.services.code_modification_service import (
    CodeModificationService,
)
from app.services.change_validator import ChangeValidator
from app.services.file_editor import FileEditor
from app.services.test_runner import TestRunner
from app.services.file_snapshot_service import (
    FileSnapshotService,
)
from app.services.repair_service import RepairService
from app.services.test_discovery_service import (
    TestDiscoveryService,
)


# ============================================================
# CONFIGURATION
# ============================================================

repository_root = (
    Path(__file__).resolve().parents[2]
    / "repositories"
    / "rag-based-ai"
).resolve()

repository_name = "rag-based-ai"

print("=" * 60)
print("CODING HERMES AGENT SERVICE TEST")
print("=" * 60)

print("\nRepository:")
print(repository_root)


# ============================================================
# STEP 1: EMBEDDING SERVICE
# ============================================================

print("\n" + "=" * 60)
print("STEP 1: EMBEDDING SERVICE")
print("=" * 60)

embedding_service = EmbeddingService()

print("EmbeddingService created.")


# ============================================================
# STEP 2: CODE INDEXING
# ============================================================

print("\n" + "=" * 60)
print("STEP 2: CODE INDEXING")
print("=" * 60)

indexer = CodeIndexer()

chunks = indexer.index_repository(
    repository_path=repository_root,
    repository_name=repository_name,
)

print(f"Indexed chunks: {len(chunks)}")

if not chunks:
    raise AssertionError(
        "No code chunks were indexed."
    )


# ============================================================
# STEP 3: GENERATE EMBEDDINGS
# ============================================================

print("\n" + "=" * 60)
print("STEP 3: GENERATING EMBEDDINGS")
print("=" * 60)

texts = [
    chunk.content
    for chunk in chunks
]

embeddings = embedding_service.embed(
    texts
)

print(
    f"Generated embeddings: "
    f"{len(embeddings)}"
)

print(
    f"Embedding dimension: "
    f"{len(embeddings[0])}"
)


# ============================================================
# STEP 4: VECTOR STORE
# ============================================================

print("\n" + "=" * 60)
print("STEP 4: VECTOR STORE")
print("=" * 60)

vector_store = VectorStore(
    dimension=len(embeddings[0])
)

vector_store.add(
    embeddings=embeddings,
    chunks=chunks,
)

print(
    f"Vector store chunks: "
    f"{len(vector_store.chunks)}"
)


# ============================================================
# STEP 5: RETRIEVER
# ============================================================

print("\n" + "=" * 60)
print("STEP 5: RETRIEVER")
print("=" * 60)

retriever = Retriever(
    vector_store=vector_store,
    embedding_service=embedding_service,
)

print("Retriever created.")


# ============================================================
# STEP 6: LLM SERVICE
# ============================================================

print("\n" + "=" * 60)
print("STEP 6: LLM SERVICE")
print("=" * 60)

llm_service = LLMService()

print("LLMService created.")


# ============================================================
# STEP 7: CODE CHANGE SERVICE
# ============================================================

print("\n" + "=" * 60)
print("STEP 7: CODE CHANGE SERVICE")
print("=" * 60)

code_change_service = CodeChangeService(
    llm_service=llm_service,
)

print("CodeChangeService created.")


# ============================================================
# STEP 8: CHANGE VALIDATOR
# ============================================================

print("\n" + "=" * 60)
print("STEP 8: CHANGE VALIDATOR")
print("=" * 60)

validator = ChangeValidator(
    repository_root=repository_root,
)

print("ChangeValidator created.")


# ============================================================
# STEP 9: FILE EDITOR
# ============================================================

print("\n" + "=" * 60)
print("STEP 9: FILE EDITOR")
print("=" * 60)

editor = FileEditor(
    repository_root=repository_root,
)

print("FileEditor created.")


# ============================================================
# STEP 10: TEST RUNNER
# ============================================================

print("\n" + "=" * 60)
print("STEP 10: TEST RUNNER")
print("=" * 60)

test_runner = TestRunner(
    repository_root=repository_root,
)

print("TestRunner created.")


# ============================================================
# STEP 11: CODE MODIFICATION SERVICE
# ============================================================

print("\n" + "=" * 60)
print("STEP 11: CODE MODIFICATION SERVICE")
print("=" * 60)

modification_service = CodeModificationService(
    repository_root=repository_root,
    validator=validator,
    editor=editor,
    test_runner=test_runner,
)

print(
    "CodeModificationService created."
)


# ============================================================
# STEP 12: SNAPSHOT SERVICE
# ============================================================

print("\n" + "=" * 60)
print("STEP 12: SNAPSHOT SERVICE")
print("=" * 60)

snapshot_service = FileSnapshotService(
    repository_root=repository_root,
)

print("FileSnapshotService created.")


# ============================================================
# STEP 13: TEST DISCOVERY SERVICE
# ============================================================

print("\n" + "=" * 60)
print("STEP 13: TEST DISCOVERY SERVICE")
print("=" * 60)

test_discovery_service = TestDiscoveryService(
    repository_root=repository_root,
)

print(
    "TestDiscoveryService created."
)


# ============================================================
# STEP 14: REPAIR SERVICE
# ============================================================

print("\n" + "=" * 60)
print("STEP 14: REPAIR SERVICE")
print("=" * 60)

repair_service = RepairService(
    change_service=code_change_service,
    modification_service=modification_service,
    snapshot_service=snapshot_service,
    test_discovery_service=test_discovery_service,
)

print("RepairService created.")


# ============================================================
# STEP 15: AGENT SERVICE
# ============================================================

print("\n" + "=" * 60)
print("STEP 15: AGENT SERVICE")
print("=" * 60)

agent_service = AgentService(
    repository_root=repository_root,
    repository_scanner=indexer.scanner,
    retriever=retriever,
    code_change_service=code_change_service,
    modification_service=modification_service,
    repair_service=repair_service,
    test_discovery_service=test_discovery_service,
    llm_service=llm_service,
)

print("AgentService created.")


# ============================================================
# STEP 16: RUN AGENT
# ============================================================

print("\n" + "=" * 60)
print("STEP 16: RUN CODING HERMES")
print("=" * 60)

request = "Change the add function in hermes_test.py so that it multiplies a and b."

print("\nRequest:")
print(request)

result = agent_service.run(
    request=request
)


# ============================================================
# FINAL RESULT
# ============================================================

print("\n" + "=" * 60)
print("AGENT RESULT")
print("=" * 60)

print(
    f"\nSuccess: "
    f"{result.get('success')}"
)

print(
    f"Stage: "
    f"{result.get('stage')}"
)

if result.get("reason"):
    print(
        f"Reason: "
        f"{result.get('reason')}"
    )

if result.get("test_command"):
    print(
        f"Test command: "
        f"{result.get('test_command')}"
    )

if result.get("attempts") is not None:
    print(
        f"Attempts: "
        f"{result.get('attempts')}"
    )

if result.get("change"):
    print("\nChange:")

    change = result["change"]

    print(
        f"File: "
        f"{change.file_path}"
    )

    print(
        f"Old code:\n"
        f"{change.old_code}"
    )

    print(
        f"New code:\n"
        f"{change.new_code}"
    )

    print(
        f"Explanation:\n"
        f"{change.explanation}"
    )


# ============================================================
# BASIC VALIDATION
# ============================================================

if not result:
    raise AssertionError(
        "AgentService returned an empty result."
    )

print("\n" + "=" * 60)
print("AGENT SERVICE TEST COMPLETED")
print("=" * 60)