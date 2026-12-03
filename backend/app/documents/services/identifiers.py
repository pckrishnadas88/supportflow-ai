
"""
Document and chunk identifier generation.

Uses SHA-256 to generate deterministic identifiers.

Identical document content produces the same document
fingerprint, regardless of its filename.
"""

import hashlib
import json

from app.documents.schemas import ExtractedDocument


def generate_document_fingerprint(
    document: ExtractedDocument,
) -> str:
    """
    Generate a deterministic fingerprint for document content.

    Includes:
    - Document format
    - Extracted section text
    - PDF page numbers
    - Markdown heading hierarchy

    Excludes the filename so renamed copies of the same
    document can have identical fingerprints.
    """

    payload = {
        "format": document.source_format.value,
        "sections": [
            {
                "text": section.text,
                "page_number": section.page_number,
                "heading": section.heading,
            }
            for section in document.sections
        ],
    }

    serialized = json.dumps(
        payload,
        ensure_ascii=False,
        sort_keys=True,
        separators=(",", ":"),
    )

    digest = hashlib.sha256(
        serialized.encode("utf-8")
    ).hexdigest()

    return f"doc_{digest}"


def generate_chunk_id(
    document_fingerprint: str,
    chunk_index: int,
    text: str,
    page_number: int | None = None,
    heading: str | None = None,
) -> str:
    """
    Generate a deterministic identifier for a document chunk.

    The ID depends on the parent document fingerprint,
    chunk position, content and source location.
    """

    payload = {
        "document_fingerprint": document_fingerprint,
        "chunk_index": chunk_index,
        "text": text,
        "page_number": page_number,
        "heading": heading,
    }

    serialized = json.dumps(
        payload,
        ensure_ascii=False,
        sort_keys=True,
        separators=(",", ":"),
    )

    digest = hashlib.sha256(
        serialized.encode("utf-8")
    ).hexdigest()

    return f"chunk_{digest}"
