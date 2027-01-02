
"""
File: data/mock/mock_query.py
Component: The System
Task ID: AI-008
Milestone: MS-01
Author: Tue (Dolphin) Tran
Last Updated: 2027-01-02

Purpose
-------
Provide reproducible synthetic queries and query vectors
for embedding, vector database, and retrieval testing.

Design
------
- Natural-language queries for model-backed integration tests.
- Deterministic NumPy vectors for lightweight unit tests.
- Invalid inputs for validation and error-handling tests.
- Preserve compatibility with existing test fixtures.

Output
------
- Natural-language queries as strings.
- Synthetic query embeddings as NumPy arrays.
- Invalid query inputs for validation testing.

Dependencies
------------
- numpy

Limitations
-----------
- Synthetic vectors do not represent actual semantic embeddings.
- Four-dimensional vectors are intended for controlled testing.
- Natural-language queries are not a labeled research benchmark.

References
----------
- ADR-001
- AI-008: Vector database and knowledge contracts
- EVAL-003: Reproducible execution environment
"""

import numpy as np


# ==========================================================
# DOCUMENT QUERIES
# ==========================================================

mock_document_queries = {
    "DOC-Q001": (
        "What information is needed to verify my identity "
        "when applying for CalFresh?"
    ),
    "DOC-Q002": (
        "Does household income affect Medi-Cal eligibility?"
    ),
}


# ==========================================================
# RESOURCE QUERIES
# ==========================================================

mock_resource_queries = {
    "RES-Q001": "Where can I find food assistance near me?",
    "RES-Q002": "Where can I receive basic healthcare services?",
}


# ==========================================================
# COMBINED KNOWLEDGE QUERIES
# ==========================================================

mock_combined_queries = {
    "MIX-Q001": (
        "What are the CalFresh eligibility requirements "
        "and where can I apply?"
    ),
    "MIX-Q002": (
        "Am I eligible for Medi-Cal and where can I "
        "receive enrollment assistance?"
    ),
}


# ==========================================================
# DETERMINISTIC QUERY VECTORS
# ==========================================================

# Original query vector for backward compatibility
mock_query_vector = np.array(
    [0.12, 0.22, 0.32, 0.42],
    dtype=np.float32,
)

# Query vectors for orthogonal document embeddings
mock_calfresh_query_vector = np.array(
    [1.0, 0.0, 0.0, 0.0],
    dtype=np.float32,
)

mock_medical_query_vector = np.array(
    [0.0, 1.0, 0.0, 0.0],
    dtype=np.float32,
)


# ==========================================================
# INVALID QUERY INPUTS
# ==========================================================

mock_invalid_queries = [
    None,
    "",
    "   ",
    "\n\t",
]

mock_invalid_query_vectors = {
    "missing": None,

    "empty": np.array(
        [],
        dtype=np.float32,
    ),

    "dimension_mismatch": np.array(
        [1.0, 0.0],
        dtype=np.float32,
    ),

    "invalid_shape": np.array(
        [[1.0, 0.0, 0.0, 0.0]],
        dtype=np.float32,
    ),
}


# ==========================================================
# DEFAULT QUERY
# ==========================================================

# Preserve compatibility with existing embedding tests
query = mock_document_queries["DOC-Q001"]
