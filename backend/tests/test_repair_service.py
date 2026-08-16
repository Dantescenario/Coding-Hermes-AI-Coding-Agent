from pathlib import Path

from app.services.llm_service import LLMService

from app.services.code_change_service import (
    CodeChangeService,
)

from app.services.code_modification_service import (
    CodeModificationService,
)

from app.services.change_validator import (
    ChangeValidator,
)

from app.services.file_editor import (
    FileEditor,
)

from app.services.test_runner import (
    TestRunner,
)

from app.services.file_snapshot_service import (
    FileSnapshotService,
)

from app.services.test_discovery_service import (
    TestDiscoveryService,
)

from app.services.repair_service import (
    RepairService,
)


# ============================================================
# Repository
# ============================================================

repository_root = Path(
    r"D:\coding_hermes\repositories\rag-based-ai"
)

test_file = repository_root / "hermes_test.py"


# ============================================================
# Create test file
# ============================================================

test_file.write_text(
    """def add(a, b):
    return a - b


result = add(2, 3)

assert result == 5
""",
    encoding="utf-8",
)


print("=" * 60)
print("INITIAL FILE")
print("=" * 60)

print(
    test_file.read_text(
        encoding="utf-8"
    )
)


# ============================================================
# Create LLM service
# ============================================================

llm_service = LLMService()


# ============================================================
# Create CodeChangeService
# ============================================================

change_service = CodeChangeService(
    llm_service=llm_service,
)


# ============================================================
# Create validator
# ============================================================

validator = ChangeValidator(
    repository_root=repository_root,
)


# ============================================================
# Create editor
# ============================================================

editor = FileEditor(
    repository_root=repository_root,
)


# ============================================================
# Create test runner
# ============================================================

test_runner = TestRunner(
    repository_root=repository_root,
)


# ============================================================
# Create modification service
# ============================================================

modification_service = CodeModificationService(
    repository_root=repository_root,
    validator=validator,
    editor=editor,
    test_runner=test_runner,
)


# ============================================================
# Create snapshot service
# ============================================================

snapshot_service = FileSnapshotService(
    repository_root=repository_root,
)


# ============================================================
# Create test discovery service
# ============================================================

test_discovery_service = TestDiscoveryService(
    repository_root=repository_root,
)


# ============================================================
# Create RepairService
# ============================================================

repair_service = RepairService(
    change_service=change_service,
    modification_service=modification_service,
    snapshot_service=snapshot_service,
    test_discovery_service=test_discovery_service,
)


# ============================================================
# Initial request
# ============================================================

initial_change_prompt = """
Fix the failing hermes_test.py test.

The function currently subtracts the numbers,
but the test expects addition.

Change the implementation so that:

add(2, 3) == 5
""".strip()


# ============================================================
# Read current file
# ============================================================

current_file_content = test_file.read_text(
    encoding="utf-8"
)


# ============================================================
# Generate initial change
# ============================================================

initial_change = (
    change_service.generate_change(
        prompt=initial_change_prompt,
        file_path="hermes_test.py",
        file_content=current_file_content,
    )
)


# ============================================================
# Display generated change
# ============================================================

print("\n")
print("=" * 60)
print("GENERATED INITIAL CHANGE")
print("=" * 60)

print(
    f"File:\n"
    f"{initial_change.file_path}\n"
)

print(
    f"Old code:\n"
    f"{initial_change.old_code}\n"
)

print(
    f"New code:\n"
    f"{initial_change.new_code}\n"
)

print(
    f"Explanation:\n"
    f"{initial_change.explanation}\n"
)


# ============================================================
# Run repair
#
# IMPORTANT:
#
# We intentionally do NOT provide test_command.
#
# RepairService must automatically discover:
#
#     python hermes_test.py
# ============================================================

result = repair_service.repair(
    original_request=initial_change_prompt,
    initial_change=initial_change,
    max_attempts=3,
)


# ============================================================
# Display repair result
# ============================================================

print("\n")
print("=" * 60)
print("REPAIR RESULT")
print("=" * 60)

print(
    f"Success: {result['success']}"
)

print(
    f"Attempts: {len(result['attempts'])}"
)


if "test_command" in result:

    print(
        f"Test command: "
        f"{result['test_command']}"
    )


# ============================================================
# Successful repair
# ============================================================

if result["success"]:

    final_change = result["final_change"]

    print("\nFinal change:")

    print(
        f"File: "
        f"{final_change.file_path}"
    )

    print(
        f"Old code: "
        f"{final_change.old_code}"
    )

    print(
        f"New code: "
        f"{final_change.new_code}"
    )

    print(
        f"Explanation: "
        f"{final_change.explanation}"
    )

else:

    print(
        f"\nReason: "
        f"{result['reason']}"
    )


# ============================================================
# Display final file
# ============================================================

print("\n")
print("=" * 60)
print("FINAL FILE")
print("=" * 60)

final_content = test_file.read_text(
    encoding="utf-8"
)

print(final_content)


# ============================================================
# Verify
# ============================================================

if not result["success"]:

    raise AssertionError(
        "RepairService failed."
    )


assert "return a + b" in final_content

assert "return a - b" not in final_content


# ============================================================
# Verify test command was discovered
# ============================================================

assert result["test_command"] == [
    "python",
    "hermes_test.py",
]


# ============================================================
# Success
# ============================================================

print("\n")
print("=" * 60)
print(
    "AUTOMATIC TEST DISCOVERY + REPAIR PASSED"
)
print("=" * 60)