
"""
File: tests/test_embeddings.py
Component: The System
Task ID: EVAL-003, AI-008
Milestone: MS-01
Author: Tue (Dolphin) Tran
Last Updated: 2027-01-02

Purpose
-------
Validate EmbeddingService initialization, model reuse,
document embedding, query embedding, input validation,
and numerical output consistency.

Design
------
- Independent pytest fixtures.
- Mock SentenceTransformer for deterministic unit testing.
- Lazy model initialization and model reuse validation.
- Separate unit and model-backed integration testing.
- Automated assertions instead of manual demonstrations.
- No model execution during test collection.

Input
-----
- Synthetic document text.
- Natural-language queries.
- Deterministic embedding matrices and vectors.
- Invalid document and query inputs.

Output
------
- Two-dimensional document embedding matrices.
- One-dimensional query embedding vectors.
- NumPy arrays with float32 data type.
- Finite and normalized model-generated embeddings.
- ValueError for invalid supported input conditions.

Dependencies
------------
- pytest
- numpy
- unittest.mock
- sentence_transformers
- system.rag.embeddings
- data.mock.mock_knowledge_items
- data.mock.mock_query

Execution and Validation
------------------------
Run from the repository root:

    python -m pytest tests/test_embeddings.py -v

Run lightweight unit tests:

    python -m pytest tests/test_embeddings.py -v -m unit

Run model-backed integration tests:

    python -m pytest tests/test_embeddings.py -v -m integration

Verify test collection:

    python -m pytest tests/test_embeddings.py --collect-only -q

Limitations
-----------
- Synthetic embeddings validate software behavior rather
  than semantic representation quality.
- Integration tests require access to the configured model.
- Does not establish semantic retrieval effectiveness.
- Does not evaluate alternative embedding models.
- Does not evaluate large-scale embedding performance.

Development Transparency
------------------------
Development: AI-assisted refactoring and test generation
AI Tool: OpenAI ChatGPT
Scope: Fixtures, dependency mocking, validation cases,
       integration tests, assertions, and documentation.
Human Reviewer: Tue (Dolphin) Tran
Review Status: Pending
Validation Status: Pending
Policy: docs/AI_USAGE.md

References
----------
- GitHub issue:
  https://github.com/SD-HEART-SANDI/SANDI/issues/36
- Architecture decision: ADR-001
- Related tasks: AI-005, AI-008, EVAL-003
- Related experiments: EXP-001, EXP-002
- Sentence Transformers:
  https://www.sbert.net/
"""

from unittest.mock import Mock

import numpy as np
import pytest

from system.rag import embeddings as embeddings_module
from system.rag.embeddings import EmbeddingService

from data.mock.mock_knowledge_items import mock_knowledge_items
from data.mock.mock_query import (
    mock_document_queries,
    mock_invalid_queries,
)


# ==========================================================
# SYNTHETIC TEST CONFIGURATION
# ==========================================================

USER_QUERY = mock_document_queries["DOC-Q001"]


# ==========================================================
# FIXTURES
# ==========================================================

@pytest.fixture
def document_texts():
    """Return searchable content from synthetic knowledge."""

    return [
        item.searchable_text
        for item in mock_knowledge_items
    ]


@pytest.fixture
def expected_document_embeddings():
    """Provide deterministic document embeddings."""

    return np.array(
        [
            [1.0, 0.0, 0.0, 0.0],
            [0.0, 1.0, 0.0, 0.0],
        ],
        dtype=np.float32,
    )


@pytest.fixture
def expected_query_embedding():
    """Provide a deterministic query embedding."""

    return np.array(
        [1.0, 0.0, 0.0, 0.0],
        dtype=np.float32,
    )


@pytest.fixture
def mock_model(
    expected_document_embeddings,
    expected_query_embedding,
):
    """
    Simulate SentenceTransformer encoding behavior
    without loading an actual model.
    """

    model = Mock()

    model.encode.return_value = (
        expected_document_embeddings.copy()
    )

    model.encode_query.return_value = (
        expected_query_embedding.reshape(1, -1).copy()
    )

    return model


@pytest.fixture
def mock_model_constructor(monkeypatch, mock_model):
    """
    Replace SentenceTransformer with a controlled
    mock constructor.
    """

    constructor = Mock(return_value=mock_model)

    monkeypatch.setattr(
        embeddings_module,
        "SentenceTransformer",
        constructor,
    )

    return constructor


@pytest.fixture
def embedding_service(mock_model_constructor):
    """Initialize an isolated EmbeddingService."""

    return EmbeddingService()


# ==========================================================
# MODEL INITIALIZATION AND REUSE
# ==========================================================

# UNIT-EMB-001
@pytest.mark.unit
def test_lazy_model_initialization(
    embedding_service,
    mock_model_constructor,
):
    """Verify that initialization does not load the model."""

    assert embedding_service._embedding_model is None

    mock_model_constructor.assert_not_called()


# UNIT-EMB-002
@pytest.mark.unit
def test_model_instance_reuse(
    embedding_service,
    mock_model_constructor,
    mock_model,
    document_texts,
):
    """Verify that the same model instance is reused."""

    embedding_service.embed_documents(document_texts)
    embedding_service.embed_query(USER_QUERY)

    mock_model_constructor.assert_called_once()

    assert embedding_service._embedding_model is mock_model


# ==========================================================
# DOCUMENT EMBEDDING VALIDATION
# ==========================================================

# UNIT-EMB-003
@pytest.mark.unit
def test_document_embedding_shape(
    embedding_service,
    document_texts,
    expected_document_embeddings,
):
    """Validate document embedding matrix dimensions."""

    result = embedding_service.embed_documents(
        document_texts
    )

    assert isinstance(result, np.ndarray)
    assert result.ndim == 2

    assert result.shape == (
        len(document_texts),
        4,
    )

    np.testing.assert_array_equal(
        result,
        expected_document_embeddings,
    )


# UNIT-EMB-004
@pytest.mark.unit
def test_query_embedding_shape(
    embedding_service,
    expected_query_embedding,
):
    """Validate one-dimensional query embedding output."""

    result = embedding_service.embed_query(USER_QUERY)

    assert isinstance(result, np.ndarray)
    assert result.ndim == 1
    assert result.shape == (4,)

    np.testing.assert_array_equal(
        result,
        expected_query_embedding,
    )


# ==========================================================
# INVALID INPUT VALIDATION
# ==========================================================

# UNIT-EMB-005
@pytest.mark.unit
@pytest.mark.parametrize(
    "invalid_documents",
    [None, []],
    ids=["missing-documents", "empty-documents"],
)
def test_invalid_document_input(
    embedding_service,
    mock_model_constructor,
    invalid_documents,
):
    """Reject missing or empty document collections."""

    with pytest.raises(ValueError):
        embedding_service.embed_documents(
            invalid_documents
        )

    # Invalid inputs should not trigger model loading.
    mock_model_constructor.assert_not_called()


# UNIT-EMB-006
@pytest.mark.unit
@pytest.mark.parametrize(
    "invalid_query",
    mock_invalid_queries,
    ids=[
        "missing-query",
        "empty-query",
        "whitespace-query",
        "newline-tab-query",
    ],
)
def test_invalid_query_input(
    embedding_service,
    mock_model_constructor,
    invalid_query,
):
    """Reject missing, empty, or whitespace-only queries."""

    with pytest.raises(ValueError):
        embedding_service.embed_query(invalid_query)

    mock_model_constructor.assert_not_called()


# ==========================================================
# QUERY PREPROCESSING
# ==========================================================

# UNIT-EMB-007
@pytest.mark.unit
def test_query_whitespace_normalization(
    embedding_service,
    mock_model,
):
    """Verify removal of surrounding query whitespace."""

    query = f"   {USER_QUERY}   \n"

    embedding_service.embed_query(query)

    mock_model.encode_query.assert_called_once_with(
        [USER_QUERY],
        normalize_embeddings=True,
        convert_to_numpy=True,
    )


# ==========================================================
# NUMERICAL OUTPUT VALIDATION
# ==========================================================

# UNIT-EMB-008
@pytest.mark.unit
def test_embedding_output_dtype(
    embedding_service,
    mock_model,
    document_texts,
):
    """Verify conversion of model output to float32 arrays."""

    mock_model.encode.return_value = np.array(
        [
            [1.0, 0.0, 0.0, 0.0],
            [0.0, 1.0, 0.0, 0.0],
        ],
        dtype=np.float64,
    )

    mock_model.encode_query.return_value = np.array(
        [[1.0, 0.0, 0.0, 0.0]],
        dtype=np.float64,
    )

    document_embeddings = (
        embedding_service.embed_documents(document_texts)
    )

    query_embedding = (
        embedding_service.embed_query(USER_QUERY)
    )

    assert document_embeddings.dtype == np.float32
    assert query_embedding.dtype == np.float32


# ==========================================================
# MODEL CONFIGURATION VALIDATION
# ==========================================================

# UNIT-EMB-009
@pytest.mark.unit
def test_document_encoding_configuration(
    embedding_service,
    mock_model,
    document_texts,
):
    """Verify correct document encoding parameters."""

    embedding_service.embed_documents(document_texts)

    mock_model.encode.assert_called_once_with(
        document_texts,
        normalize_embeddings=True,
        convert_to_numpy=True,
    )


# UNIT-EMB-010
@pytest.mark.unit
def test_query_encoding_configuration(
    embedding_service,
    mock_model,
):
    """Verify correct query-specific encoding parameters."""

    embedding_service.embed_query(USER_QUERY)

    mock_model.encode_query.assert_called_once_with(
        [USER_QUERY],
        normalize_embeddings=True,
        convert_to_numpy=True,
    )


# UNIT-EMB-011
@pytest.mark.unit
def test_custom_model_configuration(
    mock_model_constructor,
):
    """Verify that an explicitly selected model is respected."""

    custom_model_name = "synthetic-test-model"

    service = EmbeddingService(
        model_name=custom_model_name
    )

    service.embed_query(USER_QUERY)

    mock_model_constructor.assert_called_once_with(
        custom_model_name
    )


# UNIT-EMB-012
@pytest.mark.unit
def test_default_model_configuration(
    embedding_service,
    mock_model_constructor,
):
    """Verify use of the configured default embedding model."""

    embedding_service.embed_query(USER_QUERY)

    mock_model_constructor.assert_called_once_with(
        embeddings_module.settings.EMBEDDING_MODEL
    )


# ==========================================================
# MODEL-BACKED INTEGRATION FIXTURES
# ==========================================================

@pytest.fixture(scope="module")
def real_embedding_service():
    """
    Initialize one real embedding service for the
    model-backed integration tests.

    Model loading occurs only when these tests execute.
    """

    return EmbeddingService()


@pytest.fixture(scope="module")
def real_document_embeddings(real_embedding_service):
    """Generate actual document embeddings once per module."""

    texts = [
        item.searchable_text
        for item in mock_knowledge_items
    ]

    return real_embedding_service.embed_documents(texts)


@pytest.fixture(scope="module")
def real_query_embedding(real_embedding_service):
    """Generate an actual query embedding once per module."""

    return real_embedding_service.embed_query(USER_QUERY)


# ==========================================================
# MODEL-BACKED INTEGRATION TESTING
# ==========================================================

# INT-EMB-001
@pytest.mark.integration
def test_real_document_embeddings(
    real_document_embeddings,
):
    """Validate actual document embedding generation."""

    result = real_document_embeddings

    assert isinstance(result, np.ndarray)
    assert result.ndim == 2
    assert result.shape[0] == len(mock_knowledge_items)
    assert result.shape[1] > 0
    assert result.dtype == np.float32


# INT-EMB-002
@pytest.mark.integration
def test_real_query_embedding(
    real_query_embedding,
):
    """Validate actual query embedding generation."""

    result = real_query_embedding

    assert isinstance(result, np.ndarray)
    assert result.ndim == 1
    assert result.shape[0] > 0
    assert result.dtype == np.float32


# INT-EMB-003
@pytest.mark.integration
def test_document_query_dimension_compatibility(
    real_document_embeddings,
    real_query_embedding,
):
    """Verify compatible document and query dimensions."""

    assert (
        real_document_embeddings.shape[1]
        == real_query_embedding.shape[0]
    )


# INT-EMB-004
@pytest.mark.integration
def test_embedding_normalization_and_finite_values(
    real_document_embeddings,
    real_query_embedding,
):
    """Verify finite values and L2-normalized embeddings."""

    assert np.isfinite(real_document_embeddings).all()
    assert np.isfinite(real_query_embedding).all()

    document_norms = np.linalg.norm(
        real_document_embeddings,
        axis=1,
    )

    query_norm = np.linalg.norm(
        real_query_embedding
    )

    np.testing.assert_allclose(
        document_norms,
        np.ones(len(mock_knowledge_items)),
        rtol=1e-3,
        atol=1e-3,
    )

    assert query_norm == pytest.approx(
        1.0,
        abs=1e-3,
    )


# INT-EMB-005
@pytest.mark.integration
def test_similarity_calculation_compatibility(
    real_document_embeddings,
    real_query_embedding,
):
    """Verify compatibility with downstream vector search."""

    similarity_scores = (
        real_document_embeddings @ real_query_embedding
    )

    assert similarity_scores.ndim == 1

    assert similarity_scores.shape == (
        len(mock_knowledge_items),
    )

    assert np.isfinite(similarity_scores).all()

    # Normalized vector dot products approximate
    # cosine similarity within numerical tolerance.
    assert np.all(similarity_scores >= -1.001)
    assert np.all(similarity_scores <= 1.001)
