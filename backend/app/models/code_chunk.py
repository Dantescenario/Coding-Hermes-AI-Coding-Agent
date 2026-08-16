from pydantic import BaseModel


class CodeChunk(BaseModel):
    repository: str
    file_path: str
    language: str

    symbol_type: str
    symbol_name: str
    parent: str | None = None

    start_line: int
    end_line: int

    content: str