
"""
Local document storage.

Keeps original uploaded files on disk independently of
the temporary upload files used by the API.
"""

import shutil
import uuid
from pathlib import Path
from uuid import UUID


class LocalDocumentStorage:
    """Stores uploaded documents in workspace-specific directories."""

    def __init__(
        self,
        storage_directory: Path = Path("data/uploads"),
    ) -> None:
        self.storage_directory = storage_directory

    def save(
        self,
        source_path: Path,
        workspace_id: UUID,
        file_format: str,
    ) -> str:
        """
        Copy a temporary upload into permanent storage.

        Returns the relative path to the stored file.
        """

        if not source_path.is_file():
            raise FileNotFoundError(
                f"Source document does not exist: {source_path}"
            )

        # Each workspace gets its own directory.
        workspace_directory = self.storage_directory / str(workspace_id)
        workspace_directory.mkdir(parents=True, exist_ok=True)

        # Generate a unique filename instead of trusting the uploaded name.
        stored_filename = f"{uuid.uuid4().hex}{file_format.lower()}"
        destination = workspace_directory / stored_filename

        # Copy to a temporary destination first, then rename atomically.
        temporary_destination = destination.with_suffix(
            destination.suffix + ".tmp"
        )

        try:
            shutil.copy2(source_path, temporary_destination)
            temporary_destination.replace(destination)
        except Exception:
            temporary_destination.unlink(missing_ok=True)
            raise

        return str(destination)
