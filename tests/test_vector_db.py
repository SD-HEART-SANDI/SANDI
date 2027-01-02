
"""
File: tests/test_vector_db.py
Component: The System
Task ID: AI-008
Milestone: MS-01
Author: Tue (Dolphin) Tran
Last Updated: 2027-01-02

Purpose
-------
Validate VectorDatabase storage, retrieval, data integrity,
input validation, and database lifecycle management.

Design
------
- Independent pytest fixtures for database initialization.
- Deterministic synthetic knowledge items and embeddings.
- Automated assertions instead of manual print statements.
- Validation of knowledge item and embedding row alignment.
- Verification of database ownership and state preservation.
- No external embedding model execution.

Input
-----
- Synthetic KnowledgeItem objects.
- Two-dimensional NumPy embedding matrices.
- One-dimensional synthetic query vectors.
- Valid and invalid database operation parameters.

Output
------
- Correctly stored knowledge items and embeddings.
- Ranked RetrievedResults objects.
- Accurate database item counts.
- ValueError for invalid database operations.
- Consistent database state after failed operations.

Dependencies
------------
- pytest
- numpy
- dataclasses
- system.rag.vector_db
- system.models.knowledge_items
- system.models.documents
- data.mock.mock_knowledge_items
- data.mock.mock_embedding_matrix
- data.mock.mock_query

Execution and Validation
------------------------
Run from the repository root:

    python -m pytest tests/test_vector_db.py -v

Run unit tests:

    python -m pytest tests/test_vector_db.py -v -m unit

Verify test collection:

    python -m pytest tests/test_vector_db.py --collect-only -q

Limitations
-----------
- Uses synthetic knowledge and deterministic vectors.
- Does not evaluate semantic embedding quality.
- Does not evaluate persistent database storage.
- Does not evaluate concurrent database operations.
- Does not establish real-world retrieval effectiveness.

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
- Related tasks: AI-005, AI-007, EVAL-003
- Related experiment: EXP-001
"""

from dataclasses import replace

import numpy as np
import pytest

from system.rag.vector_db import VectorDatabase
from system.models.knowledge_items import KnowledgeItem
from system.models.documents import TextChunk

from data.mock.mock_knowledge_items import mock_knowledge_items
from data.mock.mock_embedding_matrix import mock_embeddings
from data.mock.mock_query import mock_query_vector


# Apply the unit marker to every test in this module.
pytestmark = pytest.mark.unit


# ==========================================================
# FIXTURES
# ==========================================================

@pytest.fixture
def knowledge_items():
    """Return an independent list of synthetic knowledge items."""

    return list(mock_knowledge_items)


@pytest.fixture
def embedding_matrix():
    """Return an independent copy of synthetic embeddings."""

    return mock_embeddings.copy()


@pytest.fixture
def query_vector():
    """Return an independent synthetic query vector."""

    return mock_query_vector.copy()


@pytest.fixture
def empty_db():
    """Initialize an empty vector database."""

    return VectorDatabase()


@pytest.fixture
def populated_db(empty_db, knowledge_items, embedding_matrix):
    """Initialize a vector database with synthetic knowledge."""

    empty_db.add(
        knowledge_items=knowledge_items,
        embedding_matrix=embedding_matrix,
    )

    return empty_db


@pytest.fixture
def new_knowledge_items():
    """Construct additional document-derived knowledge."""

    chunk = TextChunk(
        id="SSA-001",
        document_id="DOC-SSA-001",
        page_number=1,
        text=(
            "A replacement Social Security card can be "
            "requested through the Social Security Administration."
        ),
        chunk_index=0,
    )

    return [
        KnowledgeItem(
            id=chunk.id,
            name="Social Security Card Replacement",
            program="Social Security",
            category="Identification",
            source="Synthetic test data",
            summary=None,
            text=chunk,
        )
    ]


@pytest.fixture
def new_embeddings():
    """Construct embeddings for the additional knowledge item."""

    return np.array(
        [[0.15, 0.25, 0.35, 0.45]],
        dtype=np.float32,
    )


# ==========================================================
# DATABASE INITIALIZATION AND INSERTION
# ==========================================================

# UNIT-VDB-001
def test_initialize_first_batch(
    empty_db,
    knowledge_items,
    embedding_matrix,
):
    """Validate initial knowledge and embedding storage."""

    assert empty_db.count() == 0

    empty_db.add(
        knowledge_items=knowledge_items,
        embedding_matrix=embedding_matrix,
    )

    assert empty_db.count() == len(knowledge_items)

    assert empty_db._knowledge_items == knowledge_items

    np.testing.assert_array_equal(
        empty_db._embedding_matrix,
        embedding_matrix,
    )

    assert (
        empty_db.count()
        == empty_db._embedding_matrix.shape[0]
    )


# UNIT-VDB-002
def test_append_new_batch(
    populated_db,
    new_knowledge_items,
    new_embeddings,
):
    """Validate appending knowledge without losing existing data."""

    original_items = list(populated_db._knowledge_items)
    original_matrix = populated_db._embedding_matrix.copy()
    original_count = populated_db.count()

    populated_db.add(
        knowledge_items=new_knowledge_items,
        embedding_matrix=new_embeddings,
    )

    assert populated_db.count() == original_count + 1

    assert populated_db._knowledge_items == (
        original_items + new_knowledge_items
    )

    expected_matrix = np.vstack(
        (original_matrix, new_embeddings)
    )

    np.testing.assert_array_equal(
        populated_db._embedding_matrix,
        expected_matrix,
    )

    assert (
        populated_db.count()
        == populated_db._embedding_matrix.shape[0]
    )


# ==========================================================
# IDENTIFIER AND DIMENSION VALIDATION
# ==========================================================

# UNIT-VDB-003
def test_duplicate_existing_id(
    populated_db,
    knowledge_items,
    embedding_matrix,
):
    """Reject identifiers already stored in the database."""

    with pytest.raises(ValueError):
        populated_db.add(
            knowledge_items=knowledge_items,
            embedding_matrix=embedding_matrix,
        )


# UNIT-VDB-004
def test_duplicate_incoming_ids(
    empty_db,
    knowledge_items,
    embedding_matrix,
):
    """Reject duplicate identifiers within an incoming batch."""

    duplicate_items = [
        knowledge_items[0],
        knowledge_items[0],
    ]

    with pytest.raises(ValueError):
        empty_db.add(
            knowledge_items=duplicate_items,
            embedding_matrix=embedding_matrix,
        )

    assert empty_db.count() == 0


# UNIT-VDB-005
def test_mismatched_item_vector_count(
    empty_db,
    knowledge_items,
    embedding_matrix,
):
    """Reject unequal knowledge item and embedding row counts."""

    invalid_matrix = embedding_matrix[:1]

    with pytest.raises(ValueError):
        empty_db.add(
            knowledge_items=knowledge_items,
            embedding_matrix=invalid_matrix,
        )

    assert empty_db.count() == 0


# UNIT-VDB-006
def test_incompatible_embedding_dimensions(
    populated_db,
    new_knowledge_items,
):
    """Reject embeddings with incompatible dimensions."""

    invalid_embeddings = np.array(
        [[0.1, 0.2]],
        dtype=np.float32,
    )

    with pytest.raises(ValueError):
        populated_db.add(
            knowledge_items=new_knowledge_items,
            embedding_matrix=invalid_embeddings,
        )


# ==========================================================
# DATABASE COUNT AND LIFECYCLE
# ==========================================================

# UNIT-VDB-007
def test_database_count(populated_db, knowledge_items):
    """Validate the number of stored knowledge items."""

    assert populated_db.count() == len(knowledge_items)


# UNIT-VDB-008
def test_clear_database(populated_db):
    """Restore the database to its original empty state."""

    populated_db.clear_db()

    assert populated_db.count() == 0
    assert populated_db._knowledge_items == []
    assert populated_db._embedding_matrix is None


# ==========================================================
# DATABASE OWNERSHIP
# ==========================================================

# UNIT-VDB-009
def test_external_list_modification(
    empty_db,
    knowledge_items,
    embedding_matrix,
):
    """External list changes must not affect stored knowledge."""

    expected_count = len(knowledge_items)

    empty_db.add(
        knowledge_items=knowledge_items,
        embedding_matrix=embedding_matrix,
    )

    knowledge_items.clear()

    assert empty_db.count() == expected_count

    assert (
        empty_db.count()
        == empty_db._embedding_matrix.shape[0]
    )


# UNIT-VDB-010
def test_external_matrix_modification(
    empty_db,
    knowledge_items,
    embedding_matrix,
):
    """External array changes must not affect stored vectors."""

    original_matrix = embedding_matrix.copy()

    empty_db.add(
        knowledge_items=knowledge_items,
        embedding_matrix=embedding_matrix,
    )

    embedding_matrix[:] = 0.0

    np.testing.assert_array_equal(
        empty_db._embedding_matrix,
        original_matrix,
    )


# UNIT-VDB-011
def test_reuse_after_clearing(
    populated_db,
    new_knowledge_items,
    new_embeddings,
):
    """Validate database reuse after clearing."""

    populated_db.clear_db()

    assert populated_db.count() == 0

    populated_db.add(
        knowledge_items=new_knowledge_items,
        embedding_matrix=new_embeddings,
    )

    assert populated_db.count() == 1
    assert populated_db._knowledge_items[0].id == "SSA-001"

    np.testing.assert_array_equal(
        populated_db._embedding_matrix,
        new_embeddings,
    )


# UNIT-VDB-012
def test_search_after_clearing(
    populated_db,
    query_vector,
):
    """Reject searching a cleared database."""

    populated_db.clear_db()

    with pytest.raises(ValueError):
        populated_db.search(
            query_vector=query_vector,
            top_k=1,
        )


# ==========================================================
# INVALID EMBEDDING MATRICES
# ==========================================================

# UNIT-VDB-013
@pytest.mark.parametrize(
    "invalid_matrix",
    [
        None,
        np.array([0.1, 0.2, 0.3, 0.4]),
        np.zeros((2, 4, 1)),
        np.empty((2, 0)),
    ],
    ids=[
        "missing-matrix",
        "one-dimensional",
        "three-dimensional",
        "zero-embedding-dimension",
    ],
)
def test_invalid_embedding_matrix(
    empty_db,
    knowledge_items,
    invalid_matrix,
):
    """Reject invalid embedding matrix structures."""

    with pytest.raises(ValueError):
        empty_db.add(
            knowledge_items=knowledge_items,
            embedding_matrix=invalid_matrix,
        )

    assert empty_db.count() == 0


# UNIT-VDB-014
@pytest.mark.parametrize(
    "invalid_value",
    [np.nan, np.inf, -np.inf],
    ids=[
        "nan",
        "positive-infinity",
        "negative-infinity",
    ],
)
def test_nonfinite_embedding_values(
    empty_db,
    knowledge_items,
    embedding_matrix,
    invalid_value,
):
    """Reject non-finite embedding values."""

    embedding_matrix[0, 0] = invalid_value

    with pytest.raises(ValueError):
        empty_db.add(
            knowledge_items=knowledge_items,
            embedding_matrix=embedding_matrix,
        )

    assert empty_db.count() == 0


# ==========================================================
# SEARCH PARAMETER VALIDATION
# ==========================================================

# UNIT-VDB-015
@pytest.mark.parametrize("invalid_top_k", [0, -1, -5])
def test_invalid_top_k(
    populated_db,
    query_vector,
    invalid_top_k,
):
    """Reject non-positive Top-K values."""

    with pytest.raises(ValueError):
        populated_db.search(
            query_vector=query_vector,
            top_k=invalid_top_k,
        )


# UNIT-VDB-016
def test_failed_insertion_preserves_state(
    populated_db,
    knowledge_items,
    embedding_matrix,
):
    """Failed insertion must not modify existing database state."""

    original_count = populated_db.count()
    original_items = list(populated_db._knowledge_items)
    original_matrix = populated_db._embedding_matrix.copy()

    with pytest.raises(ValueError):
        populated_db.add(
            knowledge_items=knowledge_items,
            embedding_matrix=embedding_matrix,
        )

    assert populated_db.count() == original_count
    assert populated_db._knowledge_items == original_items

    np.testing.assert_array_equal(
        populated_db._embedding_matrix,
        original_matrix,
    )


# ==========================================================
# ADDITIONAL SEARCH VALIDATION
# ==========================================================

# UNIT-VDB-017
def test_search_similarity_scores(
    populated_db,
    query_vector,
):
    """Validate similarity scores against direct multiplication."""

    expected_scores = (
        populated_db._embedding_matrix @ query_vector
    )

    expected_indices = np.argsort(-expected_scores)

    results = populated_db.search(
        query_vector=query_vector,
        top_k=populated_db.count(),
    )

    assert len(results) == populated_db.count()

    for rank, index in enumerate(expected_indices, start=1):
        result = results[rank - 1]

        assert result.items.id == (
            populated_db._knowledge_items[index].id
        )

        assert result.similarity_score == pytest.approx(
            expected_scores[index]
        )

        assert result.rank == rank


# UNIT-VDB-018
@pytest.mark.parametrize(
    "top_k",
    [1, 2, 5],
)
def test_top_k_boundaries(
    populated_db,
    query_vector,
    top_k,
):
    """Return no more results than available knowledge items."""

    results = populated_db.search(
        query_vector=query_vector,
        top_k=top_k,
    )

    assert len(results) == min(
        top_k,
        populated_db.count(),
    )


# UNIT-VDB-019
@pytest.mark.parametrize(
    "invalid_query",
    [
        None,
        np.array([]),
        np.array([0.1, 0.2]),
        np.array([[0.1, 0.2, 0.3, 0.4]]),
    ],
    ids=[
        "missing-query",
        "empty-query",
        "dimension-mismatch",
        "two-dimensional-query",
    ],
)
def test_invalid_query_vector(
    populated_db,
    invalid_query,
):
    """Reject invalid query vectors."""

    with pytest.raises(ValueError):
        populated_db.search(
            query_vector=invalid_query,
            top_k=1,
        )


# UNIT-VDB-020
def test_search_preserves_database_state(
    populated_db,
    query_vector,
):
    """Searching must not modify stored knowledge or embeddings."""

    original_count = populated_db.count()
    original_items = list(populated_db._knowledge_items)
    original_matrix = populated_db._embedding_matrix.copy()

    populated_db.search(
        query_vector=query_vector,
        top_k=2,
    )

    assert populated_db.count() == original_count
    assert populated_db._knowledge_items == original_items

    np.testing.assert_array_equal(
        populated_db._embedding_matrix,
        original_matrix,
    )


# UNIT-VDB-021
def test_empty_knowledge_batch(empty_db):
    """Reject an empty incoming knowledge collection."""

    with pytest.raises(ValueError):
        empty_db.add(
            knowledge_items=[],
            embedding_matrix=np.empty((0, 4)),
        )

    assert empty_db.count() == 0


# UNIT-VDB-022
def test_mixed_knowledge_storage(
    empty_db,
    knowledge_items,
    embedding_matrix,
):
    """Store document and resource knowledge through one interface."""

    resource_item = replace(
        knowledge_items[0],
        id="food-001",
        name="Sample Community Kitchen",
        program="Food Assistance",
        category="food",
        summary="Provides meals to community members.",
        text=None,
    )

    mixed_items = [
        knowledge_items[0],
        resource_item,
    ]

    empty_db.add(
        knowledge_items=mixed_items,
        embedding_matrix=embedding_matrix,
    )

    assert empty_db.count() == 2

    assert empty_db._knowledge_items[0].text is not None
    assert empty_db._knowledge_items[1].text is None

    assert all(
        item.searchable_text.strip()
        for item in empty_db._knowledge_items
    )
