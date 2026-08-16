from pathlib import Path

from app.services.code_indexer import CodeIndexer


repository_path = Path(
    r"D:\coding_hermes\repositories\rag-based-ai"
)

indexer = CodeIndexer()

chunks = indexer.index_repository(
    repository_path=repository_path,
    repository_name="rag-based-ai",
)

print(f"Total chunks: {len(chunks)}")

for chunk in chunks:

    print("\n" + "=" * 60)

    print(f"File: {chunk.file_path}")
    print(f"Type: {chunk.symbol_type}")
    print(f"Name: {chunk.symbol_name}")
    print(f"Parent: {chunk.parent}")
    print(
        f"Lines: {chunk.start_line}-{chunk.end_line}"
    )

    print("\nCode:")
    print(chunk.content)