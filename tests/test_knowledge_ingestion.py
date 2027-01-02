
"""
File: tests/test_knowedge_ingestion.py
Component: The System
Task ID: AI-002
Milestone: MS-01
Author: Tue (Dolphin) Tran
Last Updated: 2027-01-02

Purpose
-------
Validate PDF ingestion, page extraction, document construction,
metadata preservation, and invalid input handling.

Design
------
- Independent pytest fixtures.
- Temporary synthetic PDF documents generated using PyMuPDF.
- Automated assertions instead of manual demonstrations.
- Parameterized metadata validation.
- Separate unit and integration testing.
- No dependency on machine-specific paths or external AI models.

Input
-----
- Temporary PDF files.
- Caller-supplied document metadata.
- Invalid, missing, unsupported, and encrypted files.

Output
------
- Structured Document and DocumentPage objects.
- Preserved document metadata and page content.
- Appropriate exceptions for invalid inputs.
- Searchable text chunks with source provenance.

Dependencies
------------
- pytest
- pymupdf
- pathlib
- system.models.documents
- system.rag.ingestion
- system.rag.chunking

Execution and Validation
------------------------
Run from the repository root:

    python -m pytest tests/test_knowledge_ingestion.py -v

Run unit tests:

    python -m pytest tests/test_knowledge_ingestion.py -v -m unit

Run integration tests:

    python -m pytest tests/test_knowledge_ingestion.py -v -m integration

Verify test collection:

    python -m pytest tests/test_knowledge_ingestion.py --collect-only -q

Limitations
-----------
- Uses synthetic PDF content.
- Does not evaluate OCR or scanned document extraction.
- Does not support DOCX ingestion.
- Does not evaluate semantic retrieval effectiveness.
- Does not require external AI models.

Development Transparency
------------------------
Development: AI-assisted refactoring and test generation
AI Tool: OpenAI ChatGPT
Scope: Fixtures, validation cases, integration tests,
       assertions, and technical documentation.
Human Reviewer: Tue (Dolphin) Tran
Review Status: Pending
Validation Status: Pending
Policy: docs/AI_USAGE.md

References
----------
- GitHub issue:
  https://github.com/SD-HEART-SANDI/SANDI/issues/20
- Architecture decision: ADR-001
- Related tasks: AI-003, AI-004, AI-005, EVAL-003
- Related documentation: docs/document_schema.md
- PyMuPDF: https://pymupdf.readthedocs.io/
"""

from pathlib import Path

import pytest
import pymupdf

from system.models.documents import Document, DocumentPage
from system.rag.ingestion import extract_pdf, ingest_pdf
from system.rag.chunking import chunk_document, chunks_to_knowledge


# ==========================================================
# SYNTHETIC TEST CONFIGURATION
# ==========================================================

PAGE_ONE_TEXT = "CalFresh provides food assistance."
PAGE_TWO_TEXT = "Medi-Cal provides health coverage."


# ==========================================================
# FIXTURES
# ==========================================================

@pytest.fixture
def sample_pdf(tmp_path: Path) -> Path:
    """Create a temporary two-page PDF with known content."""

    pdf_path = tmp_path / "sample.pdf"

    with pymupdf.open() as pdf:

        page1 = pdf.new_page()
        page1.insert_text((72, 72), PAGE_ONE_TEXT)

        page2 = pdf.new_page()
        page2.insert_text((72, 72), PAGE_TWO_TEXT)

        pdf.save(pdf_path)

    return pdf_path


@pytest.fixture
def blank_page_pdf(tmp_path: Path) -> Path:
    """Create a PDF containing one populated and one blank page."""

    pdf_path = tmp_path / "blank_page.pdf"

    with pymupdf.open() as pdf:

        page1 = pdf.new_page()
        page1.insert_text((72, 72), PAGE_ONE_TEXT)

        pdf.new_page()

        pdf.save(pdf_path)

    return pdf_path


@pytest.fixture
def document_metadata() -> dict:
    """Provide reproducible caller-supplied document metadata."""

    return {
        "id": "TEST-001",
        "title": "Sample Eligibility Guide",
        "organization": "Test Agency",
        "program": "CalFresh",
        "category": "food",
        "published_year": 2026,
        "source_url": "https://example.org/guide.pdf",
    }


@pytest.fixture
def encrypted_pdf(tmp_path: Path) -> Path:
    """Create a password-protected synthetic PDF."""

    pdf_path = tmp_path / "encrypted.pdf"

    with pymupdf.open() as pdf:

        page = pdf.new_page()
        page.insert_text((72, 72), PAGE_ONE_TEXT)

        pdf.save(
            pdf_path,
            encryption=pymupdf.PDF_ENCRYPT_AES_256,
            owner_pw="synthetic-owner-password",
            user_pw="synthetic-user-password",
        )

    return pdf_path


# ==========================================================
# PDF EXTRACTION VALIDATION
# ==========================================================

# UNIT-PDF-001
@pytest.mark.unit
def test_extract_returns_tuple(sample_pdf):
    """Verify that extraction returns an immutable page collection."""

    result = extract_pdf(sample_pdf)

    assert isinstance(result, tuple)
    assert len(result) == 2


# UNIT-PDF-002
@pytest.mark.unit
def test_extract_returns_document_pages(sample_pdf):
    """Verify that extracted pages use the DocumentPage model."""

    result = extract_pdf(sample_pdf)

    assert all(
        isinstance(page, DocumentPage)
        for page in result
    )


# UNIT-PDF-003
@pytest.mark.unit
def test_page_numbering(sample_pdf):
    """Verify original page order and one-based numbering."""

    result = extract_pdf(sample_pdf)

    page_numbers = [
        page.page_number
        for page in result
    ]

    assert page_numbers == [1, 2]


# UNIT-PDF-004
@pytest.mark.unit
def test_extracted_text(sample_pdf):
    """Verify that extracted content matches the source PDF."""

    result = extract_pdf(sample_pdf)

    assert isinstance(result[0].text, str)
    assert isinstance(result[1].text, str)

    assert result[0].text.strip() == PAGE_ONE_TEXT
    assert result[1].text.strip() == PAGE_TWO_TEXT


# UNIT-PDF-005
@pytest.mark.unit
def test_missing_pdf(tmp_path):
    """Reject a source path that does not exist."""

    missing_path = tmp_path / "missing.pdf"

    with pytest.raises(FileNotFoundError):
        extract_pdf(missing_path)


# ==========================================================
# DOCUMENT CONSTRUCTION
# ==========================================================

# UNIT-PDF-006
@pytest.mark.unit
def test_ingest_pdf_constructs_document(
    sample_pdf,
    document_metadata,
):
    """Verify document construction and metadata preservation."""

    document = ingest_pdf(
        file_path=sample_pdf,
        **document_metadata,
    )

    assert isinstance(document, Document)

    # Validate all caller-supplied metadata.
    for field, expected_value in document_metadata.items():

        actual_value = getattr(document, field)

        assert actual_value == expected_value

    # Validate extracted page collection.
    assert isinstance(document.pages, tuple)
    assert len(document.pages) == 2

    # Validate page numbering.
    assert document.pages[0].page_number == 1
    assert document.pages[1].page_number == 2

    # Validate extracted content.
    assert document.pages[0].text.strip() == PAGE_ONE_TEXT
    assert document.pages[1].text.strip() == PAGE_TWO_TEXT


# ==========================================================
# INVALID FILE VALIDATION
# ==========================================================

# UNIT-PDF-007
@pytest.mark.unit
@pytest.mark.parametrize(
    "extension",
    [".docx", ".txt", ".csv", ".json"],
)
def test_unsupported_file_extension(tmp_path, extension):
    """Reject unsupported source file extensions."""

    invalid_path = tmp_path / f"unsupported{extension}"

    invalid_path.write_text(
        "Synthetic unsupported file content.",
        encoding="utf-8",
    )

    with pytest.raises(ValueError):
        extract_pdf(invalid_path)


# UNIT-PDF-008
@pytest.mark.unit
def test_corrupt_pdf(tmp_path):
    """Reject a PDF containing invalid file data."""

    invalid_path = tmp_path / "corrupt.pdf"

    invalid_path.write_bytes(
        b"This is not valid PDF content."
    )

    with pytest.raises(ValueError):
        extract_pdf(invalid_path)


# UNIT-PDF-009
@pytest.mark.unit
def test_empty_pdf_file(tmp_path):
    """Reject a zero-byte PDF file."""

    empty_path = tmp_path / "empty.pdf"

    empty_path.touch()

    with pytest.raises(ValueError):
        extract_pdf(empty_path)


# UNIT-PDF-010
@pytest.mark.unit
def test_directory_instead_of_file(tmp_path):
    """Reject a directory supplied as a PDF file."""

    directory_path = tmp_path / "directory.pdf"

    directory_path.mkdir()

    with pytest.raises(ValueError):
        extract_pdf(directory_path)


# ==========================================================
# BLANK PAGE VALIDATION
# ==========================================================

# UNIT-PDF-011
@pytest.mark.unit
def test_blank_page_preserved(blank_page_pdf):
    """
    Preserve blank pages during extraction to maintain
    original document page numbering.
    """

    result = extract_pdf(blank_page_pdf)

    assert len(result) == 2

    assert result[0].page_number == 1
    assert result[1].page_number == 2

    assert result[0].text.strip() == PAGE_ONE_TEXT
    assert result[1].text.strip() == ""


# ==========================================================
# METADATA VALIDATION
# ==========================================================

# UNIT-PDF-012
@pytest.mark.unit
@pytest.mark.parametrize(
    "field",
    ["id", "title", "organization", "program"],
)
@pytest.mark.parametrize(
    "invalid_value",
    [None, "", "   "],
    ids=["missing", "empty", "whitespace"],
)
def test_invalid_required_metadata(
    sample_pdf,
    document_metadata,
    field,
    invalid_value,
):
    """Reject missing or empty required document metadata."""

    invalid_metadata = document_metadata.copy()

    invalid_metadata[field] = invalid_value

    with pytest.raises(ValueError):

        ingest_pdf(
            file_path=sample_pdf,
            **invalid_metadata,
        )


# UNIT-PDF-013
@pytest.mark.unit
def test_optional_metadata(
    sample_pdf,
    document_metadata,
):
    """Allow explicitly nullable metadata fields."""

    optional_metadata = document_metadata.copy()

    optional_metadata.update({
        "category": None,
        "published_year": None,
        "source_url": None,
    })

    document = ingest_pdf(
        file_path=sample_pdf,
        **optional_metadata,
    )

    assert isinstance(document, Document)

    assert document.category is None
    assert document.published_year is None
    assert document.source_url is None

    assert document.program == "CalFresh"
    assert len(document.pages) == 2


# ==========================================================
# DOCUMENT FORMAT AND SECURITY VALIDATION
# ==========================================================

# UNIT-PDF-014
@pytest.mark.unit
def test_password_protected_pdf(encrypted_pdf):
    """Reject encrypted PDFs requiring a password."""

    with pytest.raises(ValueError):
        extract_pdf(encrypted_pdf)


# UNIT-PDF-015
@pytest.mark.unit
def test_incorrectly_renamed_file(tmp_path):
    """Reject a readable non-PDF document renamed as a PDF."""

    image_path = tmp_path / "image.png"

    # Generate a valid PNG image.
    pixmap = pymupdf.Pixmap(
        pymupdf.csRGB,
        pymupdf.IRect(0, 0, 10, 10),
        False,
    )

    pixmap.clear_with(255)
    pixmap.save(image_path)

    # Change the extension without changing the file content.
    invalid_path = tmp_path / "renamed.pdf"

    image_path.rename(invalid_path)

    with pytest.raises(ValueError):
        extract_pdf(invalid_path)


# ==========================================================
# ADDITIONAL VALIDATION
# ==========================================================

# UNIT-PDF-016
@pytest.mark.unit
def test_uppercase_pdf_extension(sample_pdf):
    """Accept valid PDFs with an uppercase extension."""

    uppercase_path = sample_pdf.with_suffix(".PDF")

    sample_pdf.rename(uppercase_path)

    result = extract_pdf(uppercase_path)

    assert len(result) == 2


# UNIT-PDF-017
@pytest.mark.unit
def test_repeatable_extraction(sample_pdf):
    """Verify consistent extraction from an unchanged source."""

    first_result = extract_pdf(sample_pdf)
    second_result = extract_pdf(sample_pdf)

    assert first_result == second_result


# ==========================================================
# PIPELINE INTEGRATION
# ==========================================================

# INT-PDF-001
@pytest.mark.integration
def test_ingestion_chunking_integration(
    sample_pdf,
    document_metadata,
):
    """
    Validate the transformation from a source PDF into
    searchable KnowledgeItem objects.
    """

    # Stage 1: Document ingestion.
    document = ingest_pdf(
        file_path=sample_pdf,
        **document_metadata,
    )

    # Stage 2: Page-level chunking.
    chunks = chunk_document(document)

    assert isinstance(chunks, tuple)
    assert len(chunks) == 2

    # Stage 3: Knowledge conversion.
    knowledge_items = chunks_to_knowledge(
        document,
        chunks,
    )

    assert len(knowledge_items) == len(chunks)

    # Validate source provenance and searchable content.
    for item, chunk in zip(knowledge_items, chunks):

        assert item.id == chunk.id
        assert item.name == document.title
        assert item.program == document.program
        assert item.category == document.category
        assert item.source == document.source_url

        assert item.text == chunk
        assert chunk.document_id == document.id

        assert item.searchable_text == chunk.text

    assert knowledge_items[0].text.page_number == 1
    assert knowledge_items[1].text.page_number == 2

    assert knowledge_items[0].searchable_text == PAGE_ONE_TEXT
    assert knowledge_items[1].searchable_text == PAGE_TWO_TEXT


# INT-PDF-002
@pytest.mark.integration
def test_blank_page_chunking_integration(
    blank_page_pdf,
    document_metadata,
):
    """
    Verify that ingestion preserves blank pages while
    chunking excludes them from searchable knowledge.
    """

    document = ingest_pdf(
        file_path=blank_page_pdf,
        **document_metadata,
    )

    assert len(document.pages) == 2

    chunks = chunk_document(document)

    assert len(chunks) == 1

    assert chunks[0].page_number == 1
    assert chunks[0].document_id == document.id

    knowledge_items = chunks_to_knowledge(
        document,
        chunks,
    )

    assert len(knowledge_items) == 1

    assert (
        knowledge_items[0].searchable_text
        == PAGE_ONE_TEXT
    )
