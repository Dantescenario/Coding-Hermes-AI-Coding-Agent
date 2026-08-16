from pathlib import Path

from app.models.code_change import CodeChange
from app.services.change_validator import ChangeValidator
from app.services.file_editor import FileEditor
from app.services.test_runner import TestRunner


class CodeModificationService:

    def __init__(
        self,
        repository_root: Path,
        validator: ChangeValidator,
        editor: FileEditor,
        test_runner: TestRunner,
    ):
        self.repository_root = repository_root.resolve()
        self.validator = validator
        self.editor = editor
        self.test_runner = test_runner

    # ============================================================
    # Apply Change
    # ============================================================

    def apply_change(
        self,
        change: CodeChange,
        test_command: list[str],
    ) -> dict:

        print("\n" + "=" * 60)
        print("CODE MODIFICATION SERVICE")
        print("=" * 60)

        print("\nTarget file:")
        print(change.file_path)

        print("\nExpected OLD code:")
        print(repr(change.old_code))

        print("\nExpected NEW code:")
        print(repr(change.new_code))

        # ========================================================
        # Resolve target file
        # ========================================================

        try:

            target = (
                self.repository_root
                / change.file_path
            ).resolve()

            if not target.is_relative_to(
                self.repository_root
            ):
                return {
                    "success": False,
                    "stage": "validation",
                    "modified": False,
                    "reason": (
                        "Target file is outside "
                        "the repository."
                    ),
                }

        except Exception as error:

            return {
                "success": False,
                "stage": "validation",
                "modified": False,
                "reason": str(error),
            }

        # ========================================================
        # DEBUG: Read file BEFORE validation
        # ========================================================

        try:

            before_validation = target.read_text(
                encoding="utf-8"
            )

        except Exception as error:

            return {
                "success": False,
                "stage": "validation",
                "modified": False,
                "reason": (
                    "Could not read target file: "
                    f"{error}"
                ),
            }

        print("\n" + "=" * 60)
        print("FILE BEFORE VALIDATION")
        print("=" * 60)

        print(repr(before_validation))

        print("\nOLD CODE PRESENT:")

        print(
            change.old_code in before_validation
        )

        print("\nNEW CODE PRESENT:")

        print(
            change.new_code in before_validation
        )

        # ========================================================
        # IMPORTANT SAFETY CHECK
        # ========================================================

        if change.old_code not in before_validation:

            print("\n" + "=" * 60)
            print("CHANGE REJECTED BEFORE VALIDATOR")
            print("=" * 60)

            return {
                "success": False,
                "stage": "validation",
                "modified": False,
                "reason": (
                    "old_code was not found in the "
                    "target file before validation."
                ),
            }

        # ========================================================
        # Validate change
        # ========================================================

        print("\n" + "=" * 60)
        print("VALIDATING CHANGE")
        print("=" * 60)

        validation = self.validator.validate(
            change
        )

        print("\nValidation result:")
        print(validation)

        if not validation["valid"]:

            return {
                "success": False,
                "stage": "validation",
                "modified": False,
                "reason": validation["reason"],
            }

        # ========================================================
        # Apply change
        # ========================================================

        print("\n" + "=" * 60)
        print("APPLYING CHANGE")
        print("=" * 60)

        try:

            self.editor.update_file(
                file_path=change.file_path,
                old_content=change.old_code,
                new_content=change.new_code,
            )

        except Exception as error:

            return {
                "success": False,
                "stage": "editing",
                "modified": False,
                "reason": str(error),
            }

        # ========================================================
        # DEBUG: Verify file after editing
        # ========================================================

        try:

            after_edit = target.read_text(
                encoding="utf-8"
            )

        except Exception as error:

            return {
                "success": False,
                "stage": "editing",
                "modified": True,
                "reason": (
                    "Change was applied but the file "
                    f"could not be read afterward: {error}"
                ),
            }

        print("\n" + "=" * 60)
        print("FILE AFTER EDIT")
        print("=" * 60)

        print(repr(after_edit))

        print("\nOLD CODE PRESENT AFTER EDIT:")

        print(
            change.old_code in after_edit
        )

        print("\nNEW CODE PRESENT AFTER EDIT:")

        print(
            change.new_code in after_edit
        )

        # ========================================================
        # Run tests
        # ========================================================

        print("\n" + "=" * 60)
        print("RUNNING TESTS")
        print("=" * 60)

        test_result = self.test_runner.run(
            test_command
        )

        # ========================================================
        # Tests passed
        # ========================================================

        if test_result["success"]:

            return {
                "success": True,
                "stage": "testing",
                "modified": True,
                "reason": (
                    "Change applied and tests passed."
                ),
                "test_result": test_result,
            }

        # ========================================================
        # Tests failed
        # ========================================================

        return {
            "success": False,
            "stage": "testing",
            "modified": True,
            "reason": (
                "Change applied but tests failed."
            ),
            "test_result": test_result,
        }