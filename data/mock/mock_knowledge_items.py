"""
File: data/mock/mock_knowledge_items.py
Component: The System
Task ID: AI-008
Milestone: MS-01
Author: Tue (Dolphin) Tran
Last Updated: 2027-01-02

Purpose
-------
Provide synthetic KnowledgeItem objects for testing
indexing, vector storage, and retrieval.

Design
------
Maintain separate document-derived and resource-derived
knowledge representations while supporting the shared
searchable_text property.

Dependencies
------------
- system.models.documents
- system.models.knowledge_items

Limitations
-----------
All records are synthetic and must not be interpreted
as verified eligibility information or actual services.

References
----------
- ADR-001
- AI-008: Vector database and knowledge contracts
- AI-005: Indexing
"""

from system.models.documents import TextChunk
from system.models.knowledge_items import KnowledgeItem


# ==========================================================
# DOCUMENT-DERIVED KNOWLEDGE
# ==========================================================

mock_document_knowledge_items = [
    KnowledgeItem(
        id="CF-001",
        name="CalFresh Identity Verification",
        program="CalFresh",
        category="Eligibility",
        source="Synthetic test data",
        summary=None,
        text=TextChunk(
            id="CF-001",
            document_id="DOC-CF-001",
            page_number=1,
            text=(
                "Applicants may provide information to verify "
                "their identity when applying for CalFresh."
            ),
            chunk_index=0,
        ),
    ),
    KnowledgeItem(
        id="MC-001",
        name="Medi-Cal Income",
        program="Medi-Cal",
        category="Eligibility",
        source="Synthetic test data",
        summary=None,
        text=TextChunk(
            id="MC-001",
            document_id="DOC-MC-001",
            page_number=1,
            text=(
                "Medi-Cal eligibility may depend on household "
                "income and other circumstances."
            ),
            chunk_index=0,
        ),
    ),
]


# ==========================================================
# RESOURCE-DERIVED KNOWLEDGE
# ==========================================================

mock_resource_knowledge_items = [
    KnowledgeItem(
        id="food-001",
        name="Sample Community Kitchen",
        program="Food Assistance",
        category="food",
        source="Synthetic test data",
        summary=(
            "Provides meals and food assistance "
            "to community members."
        ),
        text=None,
    ),
    KnowledgeItem(
        id="health-001",
        name="Sample Community Clinic",
        program="Healthcare Assistance",
        category="health",
        source="Synthetic test data",
        summary=(
            "Provides basic healthcare services and "
            "assistance with healthcare enrollment."
        ),
        text=None,
    ),
]


# ==========================================================
# COMBINED KNOWLEDGE DATASET
# ==========================================================

mock_mixed_knowledge_items = (
    mock_document_knowledge_items
    + mock_resource_knowledge_items
)

# Preserve compatibility with existing tests.
mock_knowledge_items = mock_document_knowledge_items