from pathlib import Path

from git import Repo
from git.exc import GitCommandError, InvalidGitRepositoryError

from app.services.repository_scanner import RepositoryScanner

from app.models.repository import (
    RepositoryCloneRequest,
    RepositoryCloneResponse,
)


class RepositoryService:

    def __init__(self):

        self.project_root = Path(__file__).resolve().parents[3]

        self.repositories_dir = (
            self.project_root / "repositories"
        )

        self.repositories_dir.mkdir(
            exist_ok=True
        )

        self.scanner = RepositoryScanner()

    def clone_repository(
        self,
        request: RepositoryCloneRequest,
    ) -> RepositoryCloneResponse:

        repo_url = str(request.repo_url)

        repository_name = (
            repo_url
            .rstrip("/")
            .split("/")[-1]
            .replace(".git", "")
        )

        destination = (
            self.repositories_dir /
            repository_name
        )

        try:

            if not destination.exists():

                Repo.clone_from(
                    repo_url,
                    destination,
                )

            repo = Repo(destination)

            return RepositoryCloneResponse(
                success=True,
                repository_name=repository_name,
                local_path=str(destination),
                default_branch=repo.active_branch.name,
            )

        except GitCommandError as error:

            raise ValueError(
                f"Failed to clone repository: {error}"
            )

        except InvalidGitRepositoryError:

            raise ValueError(
                "The destination exists but is not a valid Git repository."
            )
        
    def scan_repository(
        self,
        repository_name: str,
    ) -> dict:

        repository_path = (
            self.repositories_dir /
            repository_name
        )

        if not repository_path.exists():
            raise ValueError(
                f"Repository '{repository_name}' does not exist."
            )

        files = self.scanner.scan_repository(
            repository_path
        )

        return {
            "repository_name": repository_name,
            "total_files": len(files),
            "files": files,
        }