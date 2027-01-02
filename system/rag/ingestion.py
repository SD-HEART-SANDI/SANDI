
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

    #list of document pages for mutability -> flexibility
    page_list : list[DocumentPage] = [ ]

    #Opens document
    if not file_path.exists():
       raise FileNotFoundError(f"INGESTION ERROR: File {file_path} does not exists")
    try:
        doc = pymupdf.open(file_path) #open document
    except FileNotFoundError:
        raise FileNotFoundError("INGESTION ERROR: File  does not exist or invalid")
    
    #Extract all document text list comprehension in un-natural order
    for i, page in enumerate (doc, start=1):

        #increase page number every iteratation
        text = page.get_text() #get plain text
        #Construct and add one DocumentPage to form a document
        doc_page = DocumentPage(page_number = i,text = text)
        page_list.append(doc_page)

    return tuple(page_list)


#Supllier-called meta data and automatic extracted detais
#Database manager must call this function with JSON file to ingest new information into database
def ingest_pdf(file_path: Path, id: str, title: str, organization: str, 
               published_year: int | None , source_url: str | None) -> Document:
    
    #Extract pages and combined document object
    extracted_pages = extract_pdf(file_path)
    doc = Document(id, title, organization, published_year, source_url, extracted_pages)

    return doc

