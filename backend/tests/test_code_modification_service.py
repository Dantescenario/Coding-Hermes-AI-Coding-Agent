from pathlib import Path

from app.models.code_change import CodeChange
from app.services.change_validator import ChangeValidator
from app.services.file_editor import FileEditor
from app.services.test_runner import TestRunner
from app.services.code_modification_service import (
    CodeModificationService,
)


# --------------------------------
# Repository
# --------------------------------

repository_root = Path(
    r"D:\coding_hermes\repositories\rag-based-ai"
)


# --------------------------------
# Create services
# --------------------------------

validator = ChangeValidator(
    repository_root=repository_root
)

editor = FileEditor(
    repository_root=repository_root
)

test_runner = TestRunner(
    repository_root=repository_root
)


modification_service = CodeModificationService(
    repository_root=repository_root,
    validator=validator,
    editor=editor,
    test_runner=test_runner,
)


# --------------------------------
# Create a harmless change
# --------------------------------

change = CodeChange(
    file_path="process_incoming.py",

    old_code="def inference(prompt):",

    new_code=(
        "# Coding Hermes modification\n"
        "def inference(prompt):"
    ),

    explanation=(
        "Added a harmless comment before "
        "the inference function."
    ),
)


# --------------------------------
# Apply change
# --------------------------------

result = modification_service.apply_change(
    change=change,
    test_command=[
        "python",
        "-c",
        "print('Repository test passed')",
    ],
)


# --------------------------------
# Display result
# --------------------------------

print("=" * 60)
print("CODE MODIFICATION RESULT")
print("=" * 60)

print("Success:", result["success"])
print("Stage:", result["stage"])
print("Reason:", result["reason"])

if "test_result" in result:

    print("\nTest output:")

    print(
        result["test_result"]["stdout"]
    )

    if result["test_result"]["stderr"]:

        print("\nTest errors:")

        print(
            result["test_result"]["stderr"]
        )