
"""
File: tests/test_retrieval.py
Component: The System
Task ID: AI-008
Milestone: MS-01
Author: Tue (Dolphin) Tran
Created: 2027-01-02
Last Updated: 2027-01-02

Purpose
-------
Validate the semantic retrieval pipeline, including query
embedding, vector database search, result ranking, and
knowledge metadata preservation.

Design
------
- Dependency injection for EmbeddingService and VectorDatabase.
- Deterministic synthetic embeddings for unit testing.
- Independent pytest fixtures to prevent shared mutable state.
- Separate model-backed integration testing.
- Automated assertions instead of interactive input.

Input
-----
- Synthetic KnowledgeItem objects.
- Synthetic document embedding matrix.
- Synthetic query vectors.
- Fixed natural-language queries.

Output
------
- Ranked list of RetrievedResults objects.
- Similarity scores and ranking positions.
- Validation errors for invalid retrieval inputs.

Dependencies
------------
- pytest
- numpy
- system.config
- system.rag.retrieval
- system.rag.embeddings
- system.rag.vector_db
- system.models.retrieved_results
- data.mock.mock_knowledge_items

Execution and Validation
------------------------
Run lightweight unit tests:

    python -m pytest tests/test_retrieval.py -v -m "not integration"

Run model-backed integration tests:

    python -m pytest tests/test_retrieval.py -v -m integration

Verify test collection:

    python -m pytest tests/test_retrieval.py --collect-only -q

Limitations
-----------
- Synthetic data does not represent verified eligibility information.
- Deterministic embeddings validate retrieval mechanics,
  not semantic model quality.
- Model-backed tests require access to the configured embedding model.
- Retrieval effectiveness requires a separate labeled benchmark.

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

import numpy as np
import pytest

from system.config import settings
from system.rag.retrieval import Retrieval
from system.rag.embeddings import EmbeddingService
from system.rag.vector_db import VectorDatabase
from system.models.retrieved_results import RetrievedResults

from data.mock.mock_knowledge_items import mock_knowledge_items


# ==========================================================
# SYNTHETIC TEST CONFIGURATION
# ==========================================================

USER_QUERY = "What are the CalFresh eligibility requirements?"


# ==========================================================
# FIXTURES
# ==========================================================

@pytest.fixture
def knowledge_items():
    """Return an independent list of synthetic knowledge items."""

    return list(mock_knowledge_items)


@pytest.fixture
def document_embeddings():
    """
    Construct deterministic document embeddings.

    Row 0 represents CalFresh.
    Row 1 represents Medi-Cal.
    """

    return np.array(
        [
            [1.0, 0.0, 0.0, 0.0],
            [0.0, 1.0, 0.0, 0.0],
        ],
        dtype=np.float32,
    )


@pytest.fixture
def query_embedding():
    """Construct a query vector aligned with the first item."""

    return np.array(
        [1.0, 0.0, 0.0, 0.0],
        dtype=np.float32,
    )


@pytest.fixture
def vector_db(knowledge_items, document_embeddings):
    """Initialize a fresh vector database for each test."""

    db = VectorDatabase()

    db.add(
        knowledge_items=knowledge_items,
        embedding_matrix=document_embeddings,
    )

    return db


@pytest.fixture
def embedding_service(monkeypatch, query_embedding):
    """
    Mock query embedding to avoid loading an external model.
    """

    service = EmbeddingService()

    def mock_embed_query(query):
        return query_embedding.copy()

    monkeypatch.setattr(
        service,
        "embed_query",
        mock_embed_query,
    )

    return service


@pytest.fixture
def retrieval(embedding_service, vector_db, monkeypatch):
    """Initialize retrieval with controlled dependencies."""

    monkeypatch.setattr(settings, "TOP_K", 2)

    return Retrieval(
        embedding_service=embedding_service,
        vector_db=vector_db,
    )


# ==========================================================
# QUERY EMBEDDING VALIDATION
# ==========================================================

# UNIT-RET-001
def test_query_embedding(retrieval, query_embedding):
    """Validate the returned query embedding."""

    result = retrieval.embed_query(
        user_input=USER_QUERY,
    )

    assert isinstance(result, np.ndarray)
    assert result.ndim == 1
    assert result.shape == (4,)

    np.testing.assert_array_equal(
        result,
        query_embedding,
    )


# UNIT-RET-002
def test_missing_query_rejected(retrieval):
    """Reject a missing user query."""

    with pytest.raises(ValueError):
        retrieval.embed_query(user_input=None)


# ==========================================================
# RETRIEVAL VALIDATION
# ==========================================================

# UNIT-RET-003
def test_retrieval_result_type(retrieval, query_embedding):
    """Validate the structure of retrieval results."""

    results = retrieval.retrieve(query_embedding)

    assert isinstance(results, list)
    assert len(results) > 0

    assert all(
        isinstance(result, RetrievedResults)
        for result in results
    )


# UNIT-RET-004
def test_retrieval_result_count(retrieval, query_embedding):
    """Validate the number of returned results."""

    results = retrieval.retrieve(query_embedding)

    assert len(results) == 2


# UNIT-RET-005
def test_most_relevant_item_ranked_first(
    retrieval,
    query_embedding,
):
    """Verify that the highest-scoring item ranks first."""

    results = retrieval.retrieve(query_embedding)

    assert results[0].items.id == "CF-001"
    assert results[0].rank == 1


# UNIT-RET-006
def test_similarity_scores_descending(
    retrieval,
    query_embedding,
):
    """Verify descending similarity-score ordering."""

    results = retrieval.retrieve(query_embedding)

    scores = [
        result.similarity_score
        for result in results
    ]

    assert scores == sorted(scores, reverse=True)


# UNIT-RET-007
def test_similarity_score_values(
    retrieval,
    query_embedding,
):
    """Verify expected deterministic similarity scores."""

    results = retrieval.retrieve(query_embedding)

    assert results[0].similarity_score == pytest.approx(1.0)
    assert results[1].similarity_score == pytest.approx(0.0)


# UNIT-RET-008
def test_rank_sequence(retrieval, query_embedding):
    """Verify that ranking positions begin at one."""

    results = retrieval.retrieve(query_embedding)

    ranks = [
        result.rank
        for result in results
    ]

    assert ranks == [1, 2]


# UNIT-RET-009
def test_knowledge_metadata_preserved(
    retrieval,
    query_embedding,
    knowledge_items,
):
    """Verify that retrieval preserves original knowledge."""

    results = retrieval.retrieve(query_embedding)

    retrieved_item = results[0].items
    original_item = knowledge_items[0]

    assert retrieved_item == original_item

    assert retrieved_item.id == original_item.id
    assert retrieved_item.source == original_item.source

    assert (
        retrieved_item.searchable_text
        == original_item.searchable_text
    )

    assert retrieved_item.text == original_item.text


# ==========================================================
# INVALID RETRIEVAL INPUTS
# ==========================================================

# UNIT-RET-010
def test_invalid_query_dimension(retrieval):
    """Reject a query with incompatible embedding dimensions."""

    invalid_query = np.array(
        [1.0, 0.0],
        dtype=np.float32,
    )

    with pytest.raises(ValueError):
        retrieval.retrieve(invalid_query)


# UNIT-RET-011
def test_invalid_query_shape(retrieval):
    """Reject a two-dimensional query vector."""

    invalid_query = np.array(
        [[1.0, 0.0, 0.0, 0.0]],
        dtype=np.float32,
    )

    with pytest.raises(ValueError):
        retrieval.retrieve(invalid_query)


# UNIT-RET-012
def test_empty_vector_database(embedding_service):
    """Reject retrieval from an uninitialized vector database."""

    empty_db = VectorDatabase()

    retrieval = Retrieval(
        embedding_service=embedding_service,
        vector_db=empty_db,
    )

    query = np.array(
        [1.0, 0.0, 0.0, 0.0],
        dtype=np.float32,
    )

    with pytest.raises(ValueError):
        retrieval.retrieve(query)


# ==========================================================
# MODEL-BACKED INTEGRATION TEST
# ==========================================================

# INT-RET-001
@pytest.mark.integration
def test_semantic_retrieval_integration(knowledge_items):
    """
    Validate integration between the real embedding model,
    vector database, and retrieval service.
    """

    embedding_service = EmbeddingService()
    vector_db = VectorDatabase()

    documents_text = [
        item.searchable_text
        for item in knowledge_items
    ]

    embedded_documents = embedding_service.embed_documents(
        texts=documents_text,
    )

    assert isinstance(embedded_documents, np.ndarray)
    assert embedded_documents.ndim == 2
    assert embedded_documents.shape[0] == len(knowledge_items)
    assert np.isfinite(embedded_documents).all()

    vector_db.add(
        knowledge_items=knowledge_items,
        embedding_matrix=embedded_documents,
    )

    assert vector_db.count() == len(knowledge_items)

    retrieval = Retrieval(
        embedding_service=embedding_service,
        vector_db=vector_db,
    )

    embedded_query = retrieval.embed_query(
        user_input=USER_QUERY,
    )

    assert embedded_query.ndim == 1

    assert (
        embedded_query.shape[0]
        == embedded_documents.shape[1]
    )

    assert np.isfinite(embedded_query).all()

    results = retrieval.retrieve(embedded_query)

    assert len(results) > 0

    assert len(results) == min(
        settings.TOP_K,
        len(knowledge_items),
    )

    valid_ids = {
        item.id
        for item in knowledge_items
    }

    assert all(
        result.items.id in valid_ids
        for result in results
    )

    assert all(
        np.isfinite(result.similarity_score)
        for result in results
    )

    scores = [
        result.similarity_score
        for result in results
    ]

    assert scores == sorted(scores, reverse=True)

    assert [result.rank for result in results] == list(
        range(1, len(results) + 1)
    )
