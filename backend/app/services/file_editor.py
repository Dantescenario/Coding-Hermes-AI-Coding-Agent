from pathlib import Path


class FileEditor:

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

        # Prevent access outside repository
        if not target.is_relative_to(
            self.repository_root
        ):
            raise ValueError(
                "File path is outside the repository"
            )

        return target

    # ============================================================
    # Read file
    # ============================================================

    def read_file(
        self,
        file_path: str,
    ) -> str:

        target = self._resolve_path(
            file_path
        )

        if not target.exists():
            raise FileNotFoundError(
                f"File not found: {file_path}"
            )

        if not target.is_file():
            raise ValueError(
                f"Not a file: {file_path}"
            )

        return target.read_text(
            encoding="utf-8"
        )

    # ============================================================
    # Write complete file
    # ============================================================

    def write_file(
        self,
        file_path: str,
        content: str,
    ) -> None:

        target = self._resolve_path(
            file_path
        )

        if not target.parent.exists():
            raise FileNotFoundError(
                f"Directory not found: "
                f"{target.parent}"
            )

        target.write_text(
            content,
            encoding="utf-8",
        )

    # ============================================================
    # Update part of a file
    # ============================================================

    def update_file(
        self,
        file_path: str,
        old_content: str,
        new_content: str,
    ) -> None:

        current_content = self.read_file(
            file_path
        )

        # --------------------------------------------------------
        # Exact match
        # --------------------------------------------------------

        if old_content in current_content:

            updated_content = (
                current_content.replace(
                    old_content,
                    new_content,
                    1,
                )
            )

            self.write_file(
                file_path,
                updated_content,
            )

            return

        # --------------------------------------------------------
        # Whitespace-normalized match
        #
        # This helps when the LLM returns slightly different
        # indentation or line endings.
        # --------------------------------------------------------

        normalized_old = self._normalize(
            old_content
        )

        lines = current_content.splitlines(
            keepends=True
        )

        for index, line in enumerate(lines):

            normalized_line = self._normalize(
                line
            )

            if normalized_line == normalized_old:

                indentation = (
                    line[: len(line)
                    - len(line.lstrip())]
                )

                replacement = self._apply_indentation(
                    new_content,
                    indentation,
                )

                lines[index] = replacement

                self.write_file(
                    file_path,
                    "".join(lines),
                )

                return

        # --------------------------------------------------------
        # No match
        # --------------------------------------------------------

        raise ValueError(
            "The specified old content "
            "was not found in the file"
        )

    # ============================================================
    # Normalize whitespace
    # ============================================================

    @staticmethod
    def _normalize(
        content: str,
    ) -> str:

        return " ".join(
            content.strip().split()
        )

    # ============================================================
    # Preserve indentation
    # ============================================================

    @staticmethod
    def _apply_indentation(
        content: str,
        indentation: str,
    ) -> str:

        lines = content.splitlines()

        if not lines:
            return content

        result = []

        for line in lines:

            if line.strip():
                result.append(
                    indentation + line.lstrip()
                )
            else:
                result.append(line)

        return "\n".join(result) + "\n"