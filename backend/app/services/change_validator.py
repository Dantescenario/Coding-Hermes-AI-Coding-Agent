from pathlib import Path

from app.models.code_change import CodeChange


class ChangeValidator:

    def __init__(self, repository_root: Path):
        self.repository_root = repository_root.resolve()

    # ============================================================
    # Resolve repository-relative path safely
    # ============================================================

    def _resolve_path(
        self,
        file_path: str,
    ) -> Path:

        target = (
            self.repository_root / file_path
        ).resolve()

        # Prevent the LLM from accessing files
        # outside the repository.
        if not target.is_relative_to(
            self.repository_root
        ):
            raise ValueError(
                "File path is outside the repository"
            )

        return target

    # ============================================================
    # Validate code change
    # ============================================================

    def validate(
        self,
        change: CodeChange,
    ) -> dict:

        # --------------------------------------------------------
        # 1. Resolve target file
        # --------------------------------------------------------

        try:

            target = self._resolve_path(
                change.file_path
            )

        except ValueError as error:

            return {
                "valid": False,
                "reason": str(error),
            }

        # --------------------------------------------------------
        # 2. Check file exists
        # --------------------------------------------------------

        if not target.exists():

            return {
                "valid": False,
                "reason": (
                    f"File does not exist: "
                    f"{change.file_path}"
                ),
            }

        # --------------------------------------------------------
        # 3. Check target is actually a file
        # --------------------------------------------------------

        if not target.is_file():

            return {
                "valid": False,
                "reason": (
                    f"Target is not a file: "
                    f"{change.file_path}"
                ),
            }

        # --------------------------------------------------------
        # 4. Read current file
        # --------------------------------------------------------

        try:

            content = target.read_text(
                encoding="utf-8"
            )

        except UnicodeDecodeError:

            return {
                "valid": False,
                "reason": (
                    "Target file is not valid UTF-8 text."
                ),
            }

        except OSError as error:

            return {
                "valid": False,
                "reason": (
                    f"Could not read target file: "
                    f"{error}"
                ),
            }

        # --------------------------------------------------------
        # 5. Validate old_code
        # --------------------------------------------------------

        if not change.old_code:

            return {
                "valid": False,
                "reason": "old_code is empty.",
            }

        occurrence_count = content.count(
            change.old_code
        )

        # --------------------------------------------------------
        # old_code does not exist
        # --------------------------------------------------------

        if occurrence_count == 0:

            return {
                "valid": False,
                "reason": (
                    "old_code was not found "
                    "in the target file."
                ),
            }

        # --------------------------------------------------------
        # old_code occurs multiple times
        # --------------------------------------------------------

        if occurrence_count > 1:

            return {
                "valid": False,
                "reason": (
                    "old_code occurs multiple times "
                    f"({occurrence_count} occurrences) "
                    "in the target file. "
                    "The change must identify a more "
                    "specific code region."
                ),
            }

        # --------------------------------------------------------
        # 6. Validate new_code
        # --------------------------------------------------------

        if not change.new_code:

            return {
                "valid": False,
                "reason": "new_code is empty.",
            }

        # --------------------------------------------------------
        # 7. Prevent no-op changes
        # --------------------------------------------------------

        if change.old_code == change.new_code:

            return {
                "valid": False,
                "reason": (
                    "old_code and new_code are identical. "
                    "The change would have no effect."
                ),
            }

        # --------------------------------------------------------
        # 8. Change is valid
        # --------------------------------------------------------

        return {
            "valid": True,
            "reason": "Change is valid.",
        }