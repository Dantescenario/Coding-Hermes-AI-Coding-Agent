from app.models.code_change import CodeChange

from app.services.code_change_service import (
    CodeChangeService,
)

from app.services.code_modification_service import (
    CodeModificationService,
)

from app.services.file_snapshot_service import (
    FileSnapshotService,
)

from app.services.test_discovery_service import (
    TestDiscoveryService,
)


class RepairService:

    def __init__(
        self,
        change_service: CodeChangeService,
        modification_service: CodeModificationService,
        snapshot_service: FileSnapshotService,
        test_discovery_service: TestDiscoveryService,
    ):
        self.change_service = change_service
        self.modification_service = modification_service
        self.snapshot_service = snapshot_service
        self.test_discovery_service = (
            test_discovery_service
        )

    def repair(
        self,
        original_request: str,
        initial_change: CodeChange,
        test_command: list[str] | None = None,
        max_attempts: int = 3,
    ) -> dict:

        # ========================================================
        # Automatic test discovery
        # ========================================================

        if test_command is None:

            try:

                test_command = (
                    self.test_discovery_service
                    .require_test_command()
                )

                print(
                    "\nAutomatically discovered "
                    "test command:"
                )

                print(
                    " ".join(test_command)
                )

            except Exception as error:

                return {
                    "success": False,
                    "attempts": [],
                    "reason": (
                        "Could not discover a test "
                        f"command: {error}"
                    ),
                }

        current_change = initial_change

        attempts = []

        # ========================================================
        # Repair loop
        # ========================================================

        for attempt in range(
            1,
            max_attempts + 1,
        ):

            print(
                f"\nRepair attempt {attempt}/"
                f"{max_attempts}"
            )

            # ====================================================
            # Create snapshot
            # ====================================================

            try:

                snapshot = (
                    self.snapshot_service.create_snapshot(
                        current_change.file_path
                    )
                )

                print(
                    f"Snapshot created: {snapshot}"
                )

            except Exception as error:

                return {
                    "success": False,
                    "attempts": attempts,
                    "reason": (
                        "Failed to create file "
                        f"snapshot: {error}"
                    ),
                }

            # ====================================================
            # Apply change and run tests
            # ====================================================

            result = (
                self.modification_service.apply_change(
                    change=current_change,
                    test_command=test_command,
                )
            )

            attempts.append(result)

            # ====================================================
            # Tests passed
            # ====================================================

            if result["success"]:

                self.snapshot_service.delete_snapshot(
                    snapshot
                )

                return {
                    "success": True,
                    "attempts": attempts,
                    "final_change": current_change,
                    "test_command": test_command,
                }

            # ====================================================
            # Tests failed
            # ====================================================

            print(
                "\nTests failed."
            )

            print(
                "Rolling back change..."
            )

            try:

                self.snapshot_service.restore_snapshot(
                    current_change.file_path,
                    snapshot,
                )

                print(
                    "Rollback successful."
                )

            except Exception as error:

                return {
                    "success": False,
                    "attempts": attempts,
                    "reason": (
                        "Tests failed and rollback "
                        f"failed: {error}"
                    ),
                }

            finally:

                self.snapshot_service.delete_snapshot(
                    snapshot
                )

            # ====================================================
            # Get test result
            # ====================================================

            test_result = result.get(
                "test_result"
            )

            if not test_result:

                return {
                    "success": False,
                    "attempts": attempts,
                    "reason": result["reason"],
                }

            # ====================================================
            # Maximum attempts
            # ====================================================

            if attempt == max_attempts:

                return {
                    "success": False,
                    "attempts": attempts,
                    "reason": (
                        "Maximum repair attempts "
                        "reached."
                    ),
                    "test_command": test_command,
                }

            # ====================================================
            # Read restored file
            # ====================================================

            try:

                target_file = (
                    self.snapshot_service.repository_root
                    / current_change.file_path
                )

                current_file_content = (
                    target_file.read_text(
                        encoding="utf-8"
                    )
                )

            except Exception as error:

                return {
                    "success": False,
                    "attempts": attempts,
                    "reason": (
                        "Could not read file after "
                        f"rollback: {error}"
                    ),
                }

            # ====================================================
            # Build repair prompt
            # ====================================================

            repair_prompt = f"""
You are repairing a failed code change in Coding Hermes.

The original user request was:

{original_request}

============================================================
PREVIOUS CHANGE
============================================================

File:
{current_change.file_path}

Old code:
{current_change.old_code}

New code:
{current_change.new_code}

============================================================
TEST COMMAND
============================================================

{test_command}

============================================================
TEST FAILURE
============================================================

Return code:
{test_result.get("return_code")}

STDOUT:
{test_result.get("stdout", "")}

STDERR:
{test_result.get("stderr", "")}

============================================================
CURRENT FILE AFTER ROLLBACK
============================================================

{current_file_content}

============================================================
REPAIR INSTRUCTIONS
============================================================

Generate a corrected code change.

The previous change FAILED.

The failed change has already been rolled back.

You MUST fix the implementation rather than changing
the tests.

============================================================
TEST PROTECTION
============================================================

DO NOT modify tests.

DO NOT modify assert statements.

DO NOT modify expected values.

DO NOT make a failing test pass by changing the test.

Only modify tests if the original user request explicitly
asks for a test modification.

If the test expects:

assert result == 5

and the implementation currently produces 1,

fix the implementation.

Do NOT change:

assert result == 5

to:

assert result == 1

============================================================
CHANGE RULES
============================================================

- Make the smallest possible change.
- Fix the actual failure.
- Preserve existing functionality.
- Do not rewrite unrelated code.
- Do not introduce unnecessary libraries.
- Do not modify tests.
- old_code MUST be an exact contiguous substring
  of the CURRENT FILE.
- Copy old_code character-for-character.
- Prefer a single line when only one line needs changing.
- new_code must contain only the replacement.
- Return ONLY valid JSON.
- Do not use Markdown.
- Do not use code fences.

============================================================
IMPORTANT
============================================================

The CURRENT FILE CONTENT is the source of truth.

The previous change may have been completely wrong.

Do not assume that the previous old_code or new_code
is correct.

Determine what implementation change is actually required
based on:

1. The original request.
2. The current file.
3. The test failure.

============================================================
REQUIRED JSON
============================================================

{{
    "file_path": "{current_change.file_path}",
    "old_code": "exact substring from current file",
    "new_code": "replacement code",
    "explanation": "short explanation"
}}

Return ONLY the JSON object.
""".strip()

            # ====================================================
            # Generate repaired change
            # ====================================================

            print("\n")
            print("=" * 60)
            print("GENERATING REPAIR")
            print("=" * 60)

            current_change = (
                self.change_service.generate_change(
                    prompt=repair_prompt,
                    file_path=current_change.file_path,
                    file_content=current_file_content,
                )
            )

        return {
            "success": False,
            "attempts": attempts,
            "reason": "Repair loop ended.",
            "test_command": test_command,
        }