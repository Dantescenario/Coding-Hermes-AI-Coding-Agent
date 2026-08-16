from pathlib import Path

from app.services.file_service import FileService


# --------------------------------
# Repository configuration
# --------------------------------

repository_root = Path(
    r"D:\coding_hermes\repositories\rag-based-ai"
)


# --------------------------------
# Create FileService
# --------------------------------

file_service = FileService(
    repository_root=repository_root
)


# --------------------------------
# Read a file
# --------------------------------

file_path = "process_incoming.py"

content = file_service.read_file(
    file_path
)


# --------------------------------
# Display result
# --------------------------------

print("=" * 60)
print(f"File: {file_path}")
print("=" * 60)

print(content)