from pathlib import Path
import shutil
import tempfile


class FileSnapshotService:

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

        if not target.is_relative_to(
            self.repository_root
        ):
            raise ValueError(
                "File path is outside the repository"
            )

        return target

    # ============================================================
    # Create snapshot
    # ============================================================

    def create_snapshot(
        self,
        file_path: str,
    ) -> Path:

        target = self._resolve_path(
            file_path
        )

        if not target.exists():
            raise FileNotFoundError(
                f"File does not exist: {file_path}"
            )

        if not target.is_file():
            raise ValueError(
                f"Not a file: {file_path}"
            )

        snapshot_dir = Path(
            tempfile.mkdtemp(
                prefix="coding_hermes_"
            )
        )

        snapshot_path = (
            snapshot_dir / target.name
        )

        shutil.copy2(
            target,
            snapshot_path,
        )

        return snapshot_path

    # ============================================================
    # Restore snapshot
    # ============================================================

    def restore_snapshot(
        self,
        file_path: str,
        snapshot_path: Path,
    ) -> None:

        target = self._resolve_path(
            file_path
        )

        if not snapshot_path.exists():
            raise FileNotFoundError(
                "Snapshot does not exist."
            )

        if not snapshot_path.is_file():
            raise ValueError(
                "Snapshot is not a file."
            )

        if not target.parent.exists():
            raise FileNotFoundError(
                f"Directory does not exist: "
                f"{target.parent}"
            )

        shutil.copy2(
            snapshot_path,
            target,
        )

    # ============================================================
    # Delete snapshot
    # ============================================================

    def delete_snapshot(
        self,
        snapshot_path: Path,
    ) -> None:

        if not snapshot_path.exists():
            return

        if snapshot_path.is_file():
            snapshot_path.unlink()

        parent = snapshot_path.parent

        if parent.exists():

            try:
                parent.rmdir()

            except OSError:
                # Directory may contain other files.
                pass

    # ============================================================
    # Check snapshot exists
    # ============================================================

    def snapshot_exists(
        self,
        snapshot_path: Path,
    ) -> bool:

        return (
            snapshot_path.exists()
            and snapshot_path.is_file()
        )