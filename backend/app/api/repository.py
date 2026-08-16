from fastapi import APIRouter

from app.models.repository import (
    RepositoryCloneRequest,
    RepositoryCloneResponse,
    RepositoryScanResponse,
)
from app.services.repository_service import RepositoryService

router = APIRouter(
    prefix="/repositories",
    tags=["Repositories"],
)

service = RepositoryService()


@router.post(
    "/clone",
    response_model=RepositoryCloneResponse,
)
def clone_repository(
    request: RepositoryCloneRequest,
):
    return service.clone_repository(request)

@router.get(
    "/{repository_name}/scan",
    response_model=RepositoryScanResponse,
)
def scan_repository(
    repository_name: str,
):
    return service.scan_repository(
        repository_name
    )