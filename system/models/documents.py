"""
File: system/models/documents.py
Component: The System
Task ID: AI-002, AI-003
Milestone: MS-01
Author: Tue (Dolphin) Tran
Last Updated: 2027-01-02

Purpose
-------
Represent source documents, extracted pages, and searchable
text chunks while preserving document provenance.

Design
------
- Frozen dataclasses for predictable data representation.
- Tuple-based storage for extracted document pages.
- Separate source content and searchable text representations.
- Caller-supplied document metadata.

Dependencies
------------
- dataclasses

Validation
----------
python -m pytest tests/test_ingestion.py tests/test_chunking.py -v

References
----------
- ADR-001
- docs/document_schema.md
- https://github.com/SD-HEART-SANDI/SANDI/issues/20
"""
from dataclasses import dataclass

@dataclass(frozen=True)
class TextChunk:
    id: str #format: Document.id +str(DocumentPage.page_number) + generated list index
    document_id: str
    page_number: int 
    text: str | None #provide searchable text for RAG which derived from DocumentPage.text
    chunk_index: int 

@dataclass(frozen=True)
class DocumentPage:
    page_number: int #page number of the document 
    text: str  #page content: preserve extracted PDF page content by pynupdf

@dataclass(frozen=True)
class Document:
    id: str # document identification
    title: str #title of the document
    organization: str # name of organization
    program: str
    category: str | None
    published_year: int | None #the year when document is published
    source_url: str | None #reference link to the source
    pages: tuple[DocumentPage,...] | None #tuple for immunutable tuple containing any number of DocumentPage objects




    





