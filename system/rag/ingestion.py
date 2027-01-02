
"""
File: system/rag/ingestion.py
Component: The System
Task ID: AI-002
Milestone: MS-01
Author: Tue (Dolphin) Tran

Purpose
-------
Extract text from PDF documents and construct structured
Document objects for downstream knowledge processing.

Design
------
Hybrid ingestion approach:
- Caller-supplied document metadata.
- Automatic page-level text extraction using PyMuPDF.
- Preservation of document and page provenance.

Input
-----
- PDF file path.
- Document identifier and title.
- Organization and optional publication metadata.
- Optional program and category information.

Output
------
Document object containing document metadata and
a collection of DocumentPage objects.

Dependencies
------------
- pathlib
- pymupdf
- system.models.documents

Validation
----------
Run from the repository root:

    python -m pytest tests/test_ingestion.py -v

Limitations
-----------
- PDF-based ingestion.
- OCR for scanned documents is not currently supported.
- Extracted text quality depends on the source document.

References
----------
GitHub Issue:
https://github.com/SD-HEART-SANDI/SANDI/issues/20

Technical Documentation:
https://pymupdf.readthedocs.io/
"""

import pymupdf, pathlib
from pathlib import Path
from system.models.documents import  Document, DocumentPage


def extract_pdf(file_path: Path) -> tuple[DocumentPage,...]: 
    """
    Extract ordered page content from a local PDF.

    Parameters
    ----------
    file_path : Path
        Path to an existing PDF document.

    Returns
    -------
    tuple[DocumentPage, ...]
        Extracted pages in their original order.

    Raises
    ------
    FileNotFoundError
        If the source file does not exist.
    ValueError
        If the source is not a supported or readable PDF.
    """

    #list of document pages for mutability -> flexibility
    page_list : list[DocumentPage] = [ ]

    #Opens document
    if not file_path.exists():
       raise FileNotFoundError(f"INGESTION ERROR: File {file_path} does not exists")
    
    # VALIDATION: Regular file
    if not file_path.is_file():
        raise ValueError(
            "INGESTION: Source must be a regular file"
    )
    # VALIDATION: Supported file extension
    if file_path.suffix.lower() != ".pdf":
     raise ValueError(
         "INGESTION: Only PDF files are supported"
    )

    
    try:
        with pymupdf.open(file_path) as doc: #open document

            #VALIDA: open document
            if not doc.is_pdf:
                raise ValueError(
                    "INGESTION: Invalid PDF format"
                )
            
            if doc.needs_pass:
                raise ValueError(
                    "INGESTION: Password-protected PDF"
                )

            if len(doc) == 0:
                raise ValueError(
                    "INGESTION: PDF contains no pages"
                )
            #Extract all document text list comprehension in un-natural order
            for i, page in enumerate (doc, start=1):

                #increase page number every iteratation
                text = page.get_text() #get plain text
                #Construct and add one DocumentPage to form a document
                doc_page = DocumentPage(page_number = i,text = text)
                page_list.append(doc_page)

    except ( pymupdf.FileDataError, pymupdf.EmptyFileError,) as error: #handles invalid and empty PDF files
        raise ValueError( f"INGESTION ERROR: Unable to read PDF: {file_path}") from error

    return tuple(page_list)


def ingest_pdf(file_path: Path, id: str, title: str, organization: str, program: str, category: str | None, 
               published_year: int | None , source_url: str | None) -> Document:
    """
    Combine caller-supplied metadata with extracted PDF pages.

    Returns
    -------
    Document
        Structured document with source metadata and page content.
    """

    #VALIDATE requiremd metadata for document
    required_metadata = {
    "id": id,
    "title": title,
    "organization": organization,
    "program": program,
    }

    for field, value in required_metadata.items():
        if not isinstance(value, str) or not value.strip():
            raise ValueError(
                f"INGESTION: Invalid metadata field: {field}"
            )

    #Extract pages and combined document object
    extracted_pages = extract_pdf(file_path)
    doc = Document(
        id=id,
        title=title,
        organization=organization,
        program=program,
        category=category,
        published_year=published_year,
        source_url=source_url,
        pages=extracted_pages,
    )
    return doc

