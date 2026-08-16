from pathlib import Path

from app.services.file_snapshot_service import (
    FileSnapshotService,
)


repository_root = Path(
    r"D:\coding_hermes\repositories\rag-based-ai"
)

service = FileSnapshotService(
    repository_root
)

file_path = "hermes_test.py"

target = repository_root / file_path

original_content = target.read_text(
    encoding="utf-8"
)

print("=" * 60)
print("ORIGINAL")
print("=" * 60)

print(original_content)


# Create snapshot
snapshot = service.create_snapshot(
    file_path
)

print("\nSnapshot created:")
print(snapshot)


# Intentionally modify file
target.write_text(
    "THIS IS A TEMPORARY BAD CHANGE",
    encoding="utf-8"
)

print("\nFile modified.")


# Restore
service.restore_snapshot(
    file_path,
    snapshot
)

restored_content = target.read_text(
    encoding="utf-8"
)

print("\n" + "=" * 60)
print("RESTORED")
print("=" * 60)

print(restored_content)


# Verify
assert restored_content == original_content

print("\nSnapshot restore test passed!")


# Cleanup
service.delete_snapshot(
    snapshot
)

print("Snapshot deleted.")