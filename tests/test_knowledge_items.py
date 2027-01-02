"""
File: tests/test_knowledge_items.py
Component: The System
Task ID: AI-008
Milestone: MS-01
Author: Tue (Dolphin) Tran
Created: 2027-01-02
Last Updated: 2027-01-02

Purpose
-------
Test and validate the shared searchable-text contract
of the KnowledgeItem model.

Design
------
Use independent synthetic fixtures to represent document-
derived and resource-derived knowledge.

Validate that both knowledge domains expose searchable
content through the same property while preserving their
original metadata and representations.

Input
-----
- Document-derived KnowledgeItem containing a TextChunk.
- Resource-derived KnowledgeItem containing a summary.
- Invalid KnowledgeItems containing missing or empty content.

Output
------
- Valid searchable text as a string.
- ValueError for missing or invalid searchable content.
- Preservation of original knowledge metadata.

Dependencies
------------
- pytest
- dataclasses
- system.models.documents
- system.models.knowledge_items

Execution and Validation
------------------------
Run from the repository root:

    python -m pytest tests/test_knowledge_items.py -v

Limitations
-----------
- Uses synthetic data only.
- Does not evaluate embedding quality or retrieval accuracy.
- Does not require PDF ingestion or resource ingestion.
- Does not validate geographic information.
- Does not require external models or network access.

Development Transparency
------------------------
Development: AI-assisted refactoring and test generation
AI Tool: OpenAI ChatGPT
Human Reviewer: Tue (Dolphin) Tran
Review Status: Pending
Validation Status: Pending
Policy: docs/AI_USAGE.md

References
----------
- GitHub issue:
  https://github.com/SD-HEART-SANDI/SANDI/issues/35
- Architecture decision: ADR-001
- Related tasks: AI-002, AI-004, AI-005
- Related documentation:
  docs/document_schema.md
  docs/resource_schema.md
"""

from dataclasses import replace

import pytest

from system.models.documents import TextChunk
from system.models.knowledge_items import KnowledgeItem


@pytest.fixture #reusable setup and teardown function
def document_knowledge_item() -> KnowledgeItem:
    """
    Construct a synthetic document-derived KnowledgeItem.
    """

    chunk = TextChunk(
        id="doc-001-p1-c0",
        document_id="doc-001",
        page_number=1,
        text="Sample CalFresh eligibility information.",
        chunk_index=0,
    )

    return KnowledgeItem(
        id=chunk.id,
        name="Sample CalFresh Document",
        program="CalFresh",
        category="food",
        source="https://example.org/document.pdf",
        summary=None,
        text=chunk,
    )


@pytest.fixture
def resource_knowledge_item() -> KnowledgeItem:
    """
    Construct a synthetic resource-derived KnowledgeItem.
    """

    return KnowledgeItem(
        id="food-001",
        name="Sample Community Kitchen",
        program="Food Assistance",
        category="food",
        source="https://example.org/resource",
        summary="Provides meals to community members.",
        text=None,
    )


# ==========================================================
# VALID SEARCHABLE CONTENT
# ==========================================================

# UNIT-KI-001
def test_document_searchable_text(document_knowledge_item):
    """
    Document-derived knowledge returns TextChunk content.
    """

    result = document_knowledge_item.searchable_text

    assert isinstance(result, str)
    assert result == "Sample CalFresh eligibility information."
    assert result == document_knowledge_item.text.text


# UNIT-KI-002
def test_resource_searchable_text(resource_knowledge_item):
    """
    Resource-derived knowledge returns summary content.
    """

    result = resource_knowledge_item.searchable_text

    assert isinstance(result, str)
    assert result == "Provides meals to community members."
    assert result == resource_knowledge_item.summary


# UNIT-KI-003
def test_document_text_priority(document_knowledge_item):
    """
    Document text takes priority when both text and summary
    are populated.
    """

    item = replace(
        document_knowledge_item,
        summary="Alternative summary.",
    )

    assert item.searchable_text == item.text.text
    assert item.searchable_text != item.summary


# ==========================================================
# INVALID SEARCHABLE CONTENT
# ==========================================================

# UNIT-KI-004
def test_missing_searchable_text(resource_knowledge_item):
    """
    Reject knowledge containing neither text nor summary.
    """

    item = replace(
        resource_knowledge_item,
        summary=None,
        text=None,
    )

    with pytest.raises(ValueError):
        _ = item.searchable_text


# UNIT-KI-005
@pytest.mark.parametrize("invalid_text", [
    None,
    "",
    "   ",
    "\n\t",
])
def test_invalid_document_text(
    document_knowledge_item,
    invalid_text,
):
    """
    Reject missing, empty, or whitespace-only chunk content.
    """

    invalid_chunk = replace(
        document_knowledge_item.text,
        text=invalid_text,
    )

    item = replace(
        document_knowledge_item,
        text=invalid_chunk,
    )

    with pytest.raises(ValueError):
        _ = item.searchable_text


# UNIT-KI-006
@pytest.mark.parametrize("invalid_summary", [
    "",
    "   ",
    "\n\t",
])
def test_invalid_resource_summary(
    resource_knowledge_item,
    invalid_summary,
):
    """
    Reject empty or whitespace-only resource summaries.
    """

    item = replace(
        resource_knowledge_item,
        summary=invalid_summary,
    )

    with pytest.raises(ValueError):
        _ = item.searchable_text


# ==========================================================
# METADATA PRESERVATION
# ==========================================================

# UNIT-KI-007A
def test_document_metadata_preservation(
    document_knowledge_item,
):
    """
    Accessing searchable content preserves document metadata.
    """

    item = document_knowledge_item

    _ = item.searchable_text

    assert item.id == "doc-001-p1-c0"
    assert item.name == "Sample CalFresh Document"
    assert item.program == "CalFresh"
    assert item.category == "food"
    assert item.source == "https://example.org/document.pdf"

    assert item.text.document_id == "doc-001"
    assert item.text.page_number == 1
    assert item.text.chunk_index == 0
    assert item.text.text == "Sample CalFresh eligibility information."
    assert item.summary is None


# UNIT-KI-007B
def test_resource_metadata_preservation(
    resource_knowledge_item,
):
    """
    Accessing searchable content preserves resource metadata.
    """

    item = resource_knowledge_item

    _ = item.searchable_text

    assert item.id == "food-001"
    assert item.name == "Sample Community Kitchen"
    assert item.program == "Food Assistance"
    assert item.category == "food"
    assert item.source == "https://example.org/resource"

    assert item.text is None
    assert item.summary == "Provides meals to community members."
