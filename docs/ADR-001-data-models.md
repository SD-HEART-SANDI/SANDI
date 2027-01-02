# ADR-001: Domain-Specific Data Models with a Shared Retrieval Interface

**Date:** January 2, 2027  
**Status:** Accepted design direction; implementation pending  
**Related Tasks:** AI-002, AI-008, AI-005, AI-011  
**Related Milestones:** MS-01, MS-02, MS-06  
**Research Alignment:** DSR-G5, DSR-G6

## Context

SANDI processes two distinct knowledge domains: document-based information and community resource information.

Documents represent textual knowledge, including policies, eligibility requirements, and application procedures. Resources represent community services or service locations with structured attributes, including geographic coordinates, operating hours, eligibility constraints, and verification information.

A document may contain information applicable to multiple resources, while a resource may be associated with multiple documents.

## Decision

Maintain separate Document and Resource models, ingestion mechanisms, and domain-specific metadata.

Establish a shared `searchable_text` property within the KnowledgeItem model to provide a consistent interface for downstream embedding, indexing, and semantic retrieval.

Initially maintain separate document and resource vector indexes using the same VectorDatabase implementation. Apply spatial contextualization specifically to resource retrieval and integrate retrieved evidence during context construction.

Document and resource knowledge were intentionally maintained as separate data representations to preserve their domain-specific properties. A shared computed property was introduced within the KnowledgeItem model to standardize searchable-text access without duplicating stored content. Thirteen unit test cases successfully validated content selection, invalid-content handling, and metadata preservation, supporting the architectural feasibility of shared downstream indexing.

## Alternatives Considered

| Alternative | Assessment |
|---|---|
| Unified Document and Resource model | Introduces unnecessary attributes and coupling between distinct information domains. |
| Fully independent pipelines | Preserves domain separation but duplicates common intelligence infrastructure. |
| Separate models with a shared retrieval interface | Preserves domain-specific information while enabling reusable indexing and retrieval mechanisms. Selected. |

## Rationale

- Separation of concerns.
- Preservation of domain-specific metadata.
- Independent information maintenance.
- Reduced implementation duplication.
- Compatibility with existing spatial retrieval.
- Support for controlled and reproducible experiments.
- Extensibility for additional knowledge sources.

## Tradeoffs

Separate knowledge domains require coordination during combined-source retrieval and context construction. Relationships between documents and resources may require explicit representation as the system expands.

## Validation

Validate that document-derived and resource-derived KnowledgeItems expose searchable content through the same property, preserve their original metadata, and reject missing or empty searchable content.

## Future Considerations

- Explicit many-to-many document-resource relationships.
- Query-aware retrieval across knowledge domains.
- Unified versus separate vector index evaluation.
- Source freshness and version management.
- Integration of external resource-directory APIs.