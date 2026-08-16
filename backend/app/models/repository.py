from pydantic import BaseModel, HttpUrl


class RepositoryCloneRequest(BaseModel):
    repo_url: HttpUrl


class RepositoryCloneResponse(BaseModel):
    success: bool
    repository_name: str
    local_path: str
    default_branch: str


class RepositoryFile(BaseModel):
    path: str
    language: str
    size: int


class RepositoryScanResponse(BaseModel):
    repository_name: str
    total_files: int
    files: list[RepositoryFile]