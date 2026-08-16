from pathlib import Path


class FileService:

    def __init__(self, repository_root: Path):
        self.repository_root = repository_root.resolve()

    def read_file(self, file_path: str) -> str:

        target = (
            self.repository_root / file_path
        ).resolve()

        # Prevent access outside the repository
        if not target.is_relative_to(
            self.repository_root
        ):
            raise ValueError(
                "File path is outside the repository"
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