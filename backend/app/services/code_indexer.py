from pathlib import Path

from app.models.code_chunk import CodeChunk
from app.services.repository_scanner import RepositoryScanner
from app.parser.python_parser import PythonParser


class CodeIndexer:

    def __init__(self):

        self.scanner = RepositoryScanner()
        self.python_parser = PythonParser()

    def index_repository(
        self,
        repository_path: Path,
        repository_name: str,
    ) -> list[CodeChunk]:

        files = self.scanner.scan_repository(
            repository_path
        )

        chunks = []

        for file_info in files:

            if file_info["language"] != "python":
                continue

            file_path = (
                repository_path /
                file_info["path"]
            )

            source_code = file_path.read_text(
                encoding="utf-8"
            )

            symbols = self.python_parser.extract_symbols(
                source_code
            )

            for symbol in symbols:

                content = source_code[
                    symbol["start_byte"]:
                    symbol["end_byte"]
                ]

                chunks.append(
                    CodeChunk(
                        repository=repository_name,
                        file_path=file_info["path"],
                        language=file_info["language"],
                        symbol_type=symbol["type"],
                        symbol_name=symbol["name"],
                        parent=symbol["parent"],
                        start_line=symbol["start_line"],
                        end_line=symbol["end_line"],
                        content=content,
                    )
                )

        return chunks