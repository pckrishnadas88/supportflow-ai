
"""
Document validation service.

Validates document files before they enter the extraction pipeline.

Handles file-level validation. Content extraction and
format-specific validation belong to the document loaders.
"""

from pathlib import Path


class DocumentValidationError(ValueError):
    """Raised when a document fails validation."""


class DocumentValidator:
    """Validates supported document files."""

    SUPPORTED_EXTENSIONS = frozenset({
        ".md",
        ".markdown",
        ".pdf",
    })

    DEFAULT_MAX_FILE_SIZE = 20 * 1024 * 1024  # 20 MB

    def __init__(
        self,
        max_file_size_bytes: int = DEFAULT_MAX_FILE_SIZE,
    ):
        if max_file_size_bytes <= 0:
            raise ValueError(
                "Maximum file size must be greater than zero."
            )

        self.max_file_size_bytes = max_file_size_bytes

    def validate_file(self, file_path: str | Path) -> Path:
        """
        Validate a document before processing.

        Returns the validated Path or raises an appropriate exception.
        """

        path = Path(file_path)

        if not path.exists():
            raise FileNotFoundError(
                f"Document not found: {path}"
            )

        if not path.is_file():
            raise DocumentValidationError(
                f"Expected a regular file: {path}"
            )

        if path.suffix.lower() not in self.SUPPORTED_EXTENSIONS:
            raise DocumentValidationError(
                f"Unsupported document format: {path.suffix}"
            )

        file_size = path.stat().st_size

        if file_size == 0:
            raise DocumentValidationError(
                f"Document is empty: {path.name}"
            )

        if file_size > self.max_file_size_bytes:
            raise DocumentValidationError(
                f"Document exceeds the maximum permitted size "
                f"of {self.max_file_size_bytes} bytes."
            )

        return path
