from pathlib import Path


class RepositoryScanner:

    # File extensions Coding Hermes currently understands
    SUPPORTED_EXTENSIONS = {
        ".py": "python",
        ".js": "javascript",
        ".jsx": "javascript",
        ".ts": "typescript",
        ".tsx": "typescript",
        ".cpp": "cpp",
        ".cc": "cpp",
        ".c": "c",
        ".h": "c",
        ".hpp": "cpp",
        ".java": "java",
        ".go": "go",
        ".rs": "rust",
    }

    # Directories that should not be analyzed
    IGNORED_DIRECTORIES = {
        ".git",
        ".venv",
        "venv",
        "env",
        "node_modules",
        "__pycache__",
        ".idea",
        ".vscode",
    }

    def scan_repository(
        self,
        repository_path: Path,
    ) -> list[dict]:

        files = []

        for file_path in repository_path.rglob("*"):

            # Skip directories
            if not file_path.is_file():
                continue

            # Skip files inside ignored directories
            if any(
                part in self.IGNORED_DIRECTORIES
                for part in file_path.parts
            ):
                continue

            # Only process supported programming languages
            language = self.SUPPORTED_EXTENSIONS.get(
                file_path.suffix.lower()
            )

            if language is None:
                continue

            relative_path = file_path.relative_to(
                repository_path
            )

            files.append(
                {
                    "path": str(relative_path),
                    "language": language,
                    "size": file_path.stat().st_size,
                }
            )

        return files