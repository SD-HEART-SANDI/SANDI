# SANDI Document Schema (AI-002, AI-003, AI-004)

A **document** is a source of information containing program descriptions, eligibility requirements, policies, application procedures, or other information relevant to community resource navigation.

Each document is represented as a structured record containing source metadata and extracted page content. Documents are processed into searchable knowledge units while preserving references to their original sources.

**Code:** `system/models/documents.py`

**Related implementation:**

- `system/rag/ingestion.py`
- `system/rag/chunking.py`
- `system/models/knowledge_items.py`

## 1. Document Model

The `Document` model represents an original source document and its associated metadata.

| Field | Data Type | Nullable | Description | Example |
|---|---|---|---|---|
| `id` | `str` | No | Unique document identifier | `doc-001` |
| `title` | `str` | No | Title of the source document | `CalFresh Program Overview` |
| `organization` | `str` | No | Organization responsible for publishing the document | `California Department of Social Services` |
| `program` | `str` | No | Program associated with the document | `CalFresh` |
| `category` | `str` | Yes | General information or service category | `food` |
| `published_year` | `int` | Yes | Publication year of the source document | `2026` |
| `source_url` | `str` | Yes | Reference URL to the original source | `https://example.org/document.pdf` |
| `pages` | `tuple[DocumentPage]` | Yes | Collection of extracted document pages | `(page_1, page_2)` |

All fields currently require constructor arguments, including nullable fields, because default values have not been defined.

### Metadata Sources

| Metadata | Acquisition Method |
|---|---|
| Document ID | Caller-supplied |
| Title | Caller-supplied |
| Organization | Caller-supplied |
| Program | Caller-supplied |
| Category | Caller-supplied |
| Publication year | Caller-supplied |
| Source URL | Caller-supplied |
| Page number | Automatically assigned during ingestion |
| Page text | Automatically extracted using PyMuPDF |

This hybrid ingestion approach separates source classification from automatic content extraction.

## 2. DocumentPage Model

The `DocumentPage` model represents an individual page extracted from a source document.

| Field | Data Type | Nullable | Description | Example |
|---|---|---|---|---|
| `page_number` | `int` | No | Page position within the original PDF, starting from 1 | `3` |
| `text` | `str` | Yes | Extracted page content | `Applicants must provide...` |

Page-level extraction preserves the relationship between extracted information and its original document location.

A `DocumentPage` belongs to a `Document` through the document's `pages` collection.

## 3. TextChunk Model

The `TextChunk` model represents a searchable segment derived from a document page.

| Field | Data Type | Nullable | Description | Example |
|---|---|---|---|---|
| `id` | `str` | No | Identifier generated from the document ID, page number, and chunk index | `doc-00132` |
| `document_id` | `str` | No | Identifier of the original source document | `doc-001` |
| `page_number` | `int` | No | Original PDF page number | `3` |
| `text` | `str` | Yes | Searchable text derived from the document page | `Applicants must provide...` |
| `chunk_index` | `int` | No | Zero-based index assigned during chunking | `2` |

### Current Chunking Strategy

SANDI currently implements page-level chunking, where each nonempty document page produces one `TextChunk`.

The chunking process:

1. Iterates through the extracted document pages.
2. Removes leading and trailing whitespace.
3. Skips empty or whitespace-only pages.
4. Generates a chunk identifier.
5. Preserves the original document ID and page number.
6. Returns an immutable tuple of text chunks.

The current chunk index corresponds to the original zero-based page position. Skipped pages may therefore result in nonconsecutive chunk indices.

### Design Considerations

Page-level chunking was selected as the initial implementation to:

- Preserve contextual information within individual pages.
- Maintain source and page-level traceability.
- Reduce initial implementation complexity.
- Establish a consistent baseline for retrieval experiments.

Smaller text chunks may provide finer retrieval granularity but can introduce context fragmentation. Alternative chunking strategies may be investigated through subsequent experiments.

## 4. KnowledgeItem Conversion

Document-derived text chunks are converted into `KnowledgeItem` objects for downstream embedding and retrieval.

**Code:** `system/models/knowledge_items.py`

| KnowledgeItem Field | Document Source |
|---|---|
| `id` | `TextChunk.id` |
| `name` | `Document.title` |
| `program` | `Document.program` |
| `category` | `Document.category` |
| `source` | `Document.source_url` |
| `summary` | `None` |
| `text` | `TextChunk` object |

Each document-derived `KnowledgeItem` corresponds to one text chunk.

The original document ID, page number, chunk index, and searchable content remain accessible through the associated `TextChunk`.

## 5. Schema Relationships

```mermaid
classDiagram
    class Document {
        str id
        str title
        str organization
        str program
        str category
        int published_year
        str source_url
        tuple pages
    }

    class DocumentPage {
        int page_number
        str text
    }

    class TextChunk {
        str id
        str document_id
        int page_number
        str text
        int chunk_index
    }

    class KnowledgeItem {
        str id
        str name
        str program
        str category
        str source
        str summary
        TextChunk text
    }

    Document "1" *-- "0..*" DocumentPage : contains
    DocumentPage "1" --> "0..1" TextChunk : produces
    TextChunk "1" --> "1" KnowledgeItem : converted into
```

The diagram represents the current page-level chunking strategy. Nullable fields are documented in the corresponding field tables.

## 6. Document Processing Pipeline

```text
Source PDF
    |
    v
PDF Ingestion
    |
    v
Document
    |
    v
DocumentPage
    |
    v
Page-Level Chunking
    |
    v
TextChunk
    |
    v
KnowledgeItem
    |
    v
Embedding and Indexing (under development)
    |
    v
Semantic Retrieval
```

The document-processing pipeline transforms source documents into searchable knowledge while retaining source provenance.

## 7. Sample Document Record

The following JSON illustrates the document schema. It is a synthetic example rather than an actual eligibility document.

```json
{
  "id": "doc-001",
  "title": "Sample CalFresh Program Overview",
  "organization": "Example Organization",
  "program": "CalFresh",
  "category": "food",
  "published_year": 2026,
  "source_url": "https://example.org/document.pdf",
  "pages": [
    {
      "page_number": 1,
      "text": "Sample program overview."
    },
    {
      "page_number": 2,
      "text": "Sample eligibility information."
    }
  ]
}
```

The JSON structure is illustrative. The current Python dataclass implementation does not automatically provide JSON deserialization or runtime schema validation.

## 8. Data Validation

The following validation criteria are proposed for the document-processing pipeline.

| Validation Criterion | Current Status |
|---|---|
| Source file exists | Implemented |
| Source file is a supported PDF | Explicit validation pending |
| Document ID is nonempty | Pending |
| Document ID is unique within the corpus | Pending |
| Required metadata is present | Constructor arguments required; content validation pending |
| Page numbers start from 1 | Implemented |
| Page order is preserved | Implemented |
| Empty page content is excluded from chunking | Implemented for empty strings and whitespace |
| Nullable page text is handled safely | Pending |
| Chunk references the original document | Implemented |
| Chunk identifier is collision-resistant | Pending |
| KnowledgeItem preserves page provenance | Implemented |
| PDF file is closed deterministically | Pending |

Unlike the Pydantic-based `Resource` model, the current document models use Python dataclasses. Type annotations describe expected data types but do not automatically enforce runtime validation.

## 9. Architecture Decisions

| Decision | Rationale |
|---|---|
| Frozen dataclasses | Prevent reassignment of model attributes and support predictable data structures. |
| Tuple-based page storage | Preserve page ordering and prevent modification of the page collection. |
| Separate DocumentPage model | Maintain page-level source traceability. |
| Separate TextChunk model | Distinguish extracted source content from searchable retrieval units. |
| Caller-supplied metadata | Allow controlled source classification independently of PDF metadata quality. |
| Page-level chunking | Establish a simple and traceable retrieval baseline. |
| Separate Document and Resource models | Preserve domain-specific metadata and responsibilities. |
| Shared KnowledgeItem representation | Support integration through common retrieval infrastructure. |

The document and resource schemas remain separate because they represent different information domains.

Documents primarily provide informational and bureaucratic knowledge, while resources contain structured service information, geographic coordinates, operating hours, and verification metadata.

## 10. Current Limitations and Consistency Issues

| ID | Issue | Proposed Resolution |
|---|---|---|
| 01 | `ingest_pdf()` does not currently supply all Document constructor fields. | Reconcile the function signature with the Document schema. |
| 02 | `Document.pages` permits `None`, but chunking assumes an iterable collection. | Establish a non-null page collection contract or explicit validation. |
| 03 | `DocumentPage.text` permits `None`, but chunking calls `.strip()` directly. | Validate nullable text before processing. |
| 04 | Document category and source URL are nullable, while corresponding KnowledgeItem fields are declared as strings. | Reconcile metadata contracts between the models. |
| 05 | Chunk identifiers concatenate values without separators. | Introduce an unambiguous and reproducible identifier format. |
| 06 | Document and resource KnowledgeItems expose searchable content differently. | Establish a shared searchable-text interface. |
| 07 | PDF documents are not explicitly closed after extraction. | Use a context manager or deterministic resource cleanup. |
| 08 | The page tuple annotation does not express arbitrary-length tuples. | Consider `tuple[DocumentPage, ...]`. |

These issues are subject to review under AI-002 and AI-008. Proposed resolutions are not considered implemented until validated.

## 11. Testing and Execution

Run the following commands from the repository root:

```bash
python -m pytest tests/test_ingestion.py -v
python -m pytest tests/test_chunking.py -v
```

| Test ID | Validation |
|---|---|
| UNIT-PDF-001 | PDF extraction and document metadata |
| UNIT-CHUNK-001 | Page-level chunking and knowledge conversion |
| INT-RAG-001 | End-to-end document ingestion, indexing, and retrieval |

The end-to-end indexing integration test remains a planned validation milestone.

Record the execution environment, Git commit SHA, test results, warnings, and identified limitations in the Testing and Validation Tracker.

## 12. Research Relevance

The document schema supports research into:

- Bureaucratic information accessibility.
- Document-based information retrieval.
- Retrieval granularity and contextual preservation.
- Source attribution and information provenance.
- Grounded response generation.
- Reproducible knowledge processing.

The current schema establishes the document-processing foundation for EXP-001 (Document Retrieval) and EXP-003 (Grounded Generation).

## 13. References

- [AI-002: Document Ingestion](https://github.com/SD-HEART-SANDI/SANDI/issues/20)
- [AI-003: Chunking](https://github.com/SD-HEART-SANDI/SANDI/issues/24)
- [AI-003 Regression Validation](https://github.com/SD-HEART-SANDI/SANDI/issues/37)
- [AI-004: Knowledge Conversion](https://github.com/SD-HEART-SANDI/SANDI/issues/27)
- [AI-005: Indexing](https://github.com/SD-HEART-SANDI/SANDI/issues/29)
- [AI-008: Vector Database and Knowledge Contracts](https://github.com/SD-HEART-SANDI/SANDI/issues/35)
- [Resource Schema](resource_schema.md)
- [PyMuPDF Documentation](https://pymupdf.readthedocs.io/)
- [Python Dataclasses Documentation](https://docs.python.org/3/library/dataclasses.html)

---

**Document status:** Living technical documentation

**Related milestones:** MS-01, MS-02

**Last reviewed:** January 2, 2027