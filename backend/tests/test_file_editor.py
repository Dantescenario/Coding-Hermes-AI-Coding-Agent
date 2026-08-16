from pathlib import Path

from app.services.file_service import FileService
from app.services.file_editor import FileEditor


# --------------------------------
# Repository configuration
# --------------------------------

repository_root = Path(
    r"D:\coding_hermes\repositories\rag-based-ai"
)


# --------------------------------
# Create services
# --------------------------------

file_service = FileService(
    repository_root=repository_root
)

file_editor = FileEditor(
    repository_root=repository_root
)


# --------------------------------
# Read original file
# --------------------------------

file_path = "process_incoming.py"

original_content = file_service.read_file(
    file_path
)

print(
    f"Original file size: "
    f"{len(original_content)} characters"
)


# --------------------------------
# Test targeted update
# --------------------------------

old_content = """def format_time(seconds):
    seconds = int(seconds)
"""

new_content = """def format_time(seconds):
    # Convert seconds to an integer before formatting.
    seconds = int(seconds)
"""


file_editor.update_file(
    file_path=file_path,
    old_content=old_content,
    new_content=new_content,
)


# --------------------------------
# Verify change
# --------------------------------

updated_content = file_service.read_file(
    file_path
)

if new_content in updated_content:
    print("File update successful.")
else:
    raise RuntimeError(
        "File update was not applied."
    )


print("\nUpdated section:\n")

start = updated_content.index(
    "def format_time"
)

end = updated_content.index(
    "# --------------------------------------------------",
    start + 1,
)

print(
    updated_content[start:end]
)