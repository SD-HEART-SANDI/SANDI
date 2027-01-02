# SANDI

**Support and Navigation through Digital Intelligence**

*A human-centered AI-SMS approach to spatial and information accessibility for people experiencing homelessness.*

---

## 1. Overview

SANDI is an interdisciplinary research and development project investigating how artificial intelligence, geographic information retrieval, and human-centered computing can support access to community resources for people experiencing homelessness (PEH).

The project addresses challenges associated with fragmented resource information, complex bureaucratic eligibility requirements, geographic accessibility, and barriers to digital communication.

SANDI is designed as an SMS-oriented communication system through which individuals can request information, discover community resources, and receive source-grounded guidance without requiring a dedicated mobile application.

The system incorporates Retrieval-Augmented Generation (RAG), semantic retrieval, spatial contextualization, and conversational AI within a modular architecture supported by community resource-management infrastructure.

SANDI is currently under active research and development. The initial prototype focuses on establishing technical feasibility through controlled experiments, synthetic resource data, authoritative document sources, and simulated SMS interactions.

---

## 2. Research Objectives

SANDI investigates the intersection of:

- Human-Computer Interaction (HCI)
- Human-Centered Artificial Intelligence
- Spatial and Information Accessibility
- Geographic Information Retrieval (GIR)
- Retrieval-Augmented Generation (RAG)
- Conversational Information Systems
- Digital Inclusion
- Community Resource Navigation

### Research Questions

| ID | Research Question |
|---|---|
| RQ1 | How can a human-centered AI-SMS conversational system support spatial and information accessibility for people experiencing homelessness? |
| RQ2 | How can community-supported information infrastructure contribute to reliable and maintainable resource information? |
| RQ3 | How can spatial information be integrated into an AI-SMS system to improve the geographic relevance of resource recommendations? |

The research questions are subject to refinement through the Requirement Analysis Document (RAD), literature review, and experimental evaluation.

### Current Research Focus

The initial research phase investigates:

1. The technical feasibility of an integrated AI-SMS resource navigation system.
2. The effectiveness of semantic retrieval for bureaucratic eligibility information.
3. The contribution of spatial contextualization to resource retrieval.
4. The reliability of source-grounded response generation.
5. The technical and interaction constraints associated with SMS-oriented communication.
6. The design of community-supported resource information infrastructure.

---

## 3. Research Methodology

SANDI adopts Design Science Research (DSR) as a methodological foundation for the iterative design, development, and evaluation of the proposed system.

Following Hevner et al. (2004), the research is guided by seven principles:

| ID | Design Science Research Guideline | Application to SANDI |
|---|---|---|
| DSR-G1 | Design as an Artifact | Develop a functional, modular research prototype. |
| DSR-G2 | Problem Relevance | Identify accessibility barriers through existing research and requirements analysis. |
| DSR-G3 | Design Evaluation | Evaluate system components through controlled experiments and technical validation. |
| DSR-G4 | Research Contributions | Identify contributions to system design, methodology, and human-centered computing. |
| DSR-G5 | Research Rigor | Establish consistent evaluation protocols, metrics, datasets, and reproducibility standards. |
| DSR-G6 | Design as a Search Process | Investigate design alternatives and document iterative improvements. |
| DSR-G7 | Communication of Research | Communicate findings through documentation, demonstrations, conferences, and publications. |

Literature review is conducted alongside implementation to establish traceability between identified problems, design requirements, technical decisions, and evaluation outcomes.

The initial evaluation focuses on technical feasibility rather than demonstrated real-world accessibility outcomes.

---

## 4. System Architecture

SANDI consists of three interconnected core components.

### Core 1 — The Conversation

The Conversation represents the primary interaction layer between individuals and the system.

It is designed to support low-barrier, SMS-oriented communication through concise, actionable, and context-aware responses.

Planned capabilities include:

- Simulated SMS interaction.
- Natural-language queries.
- Multi-turn conversations.
- Optional geographic context.
- Conversation state management.
- Clarification and follow-up questions.
- SMS-oriented response formatting.
- Communication of uncertainty and source information.

The initial implementation will use a functional phone simulator connected to the backend through a provider-independent messaging interface.

Actual cellular SMS integration is reserved for a subsequent development phase.

### Core 2 — The System

The System represents the computational and intelligence infrastructure responsible for processing requests, retrieving relevant information, and generating responses.

Its architecture incorporates two complementary knowledge domains.

| Knowledge Domain | Description |
|---|---|
| Document Knowledge | Bureaucratic eligibility requirements, public assistance documentation, policies, and program information. |
| Resource Knowledge | Community service records, geographic locations, operating hours, eligibility constraints, and verification information. |

Core capabilities include:

- Document ingestion and page-level chunking.
- Structured resource ingestion.
- Knowledge representation.
- Embedding generation.
- Vector indexing and semantic retrieval.
- Spatially contextualized resource retrieval.
- Context construction.
- Source-grounded response generation.
- Response validation and uncertainty handling.

### Core 3 — The Network

The Network represents the community-supported information infrastructure responsible for maintaining resource information.

Potential participants include:

- Community service providers.
- Shelters and housing organizations.
- Food assistance organizations.
- Healthcare providers.
- Outreach organizations.
- Authorized administrators.
- Research and community partners.

The initial prototype will investigate resource management and verification through simulated provider workflows.

Future development may incorporate authorized resource-directory APIs, provider-supported updates, and regularly refreshed information.

---

## 5. Proposed System Pipeline

```text
                    THE CONVERSATION
              Simulated SMS / Phone Interface
                           |
                           v
                   Messaging Gateway
                           |
                           v
                   Conversation Service
                           |
                           v
                      THE SYSTEM
                           |
                 Query and Context Processing
                           |
              +------------+------------+
              |                         |
              v                         v
       Document Retrieval       Resource Retrieval
              |                         |
       Semantic Retrieval       Semantic Retrieval
              |                         |
              |                  Spatial Reranking
              |                         |
              +------------+------------+
                           |
                           v
                     Context Builder
                           |
                           v
                  Grounded LLM Generation
                           |
                           v
                   Response Validation
                           |
                           v
                    SMS Formatting
                           |
                           v
                    THE CONVERSATION


                       THE NETWORK
              Resource Management and Verification
                           |
                           v
                 Resource Data Infrastructure
                           |
                           v
                   Knowledge Indexing
```

This diagram represents the target Phase 1 architecture. Components are implemented incrementally and should not be interpreted as fully operational unless identified in the implementation status.

---

## 6. Knowledge Representation

### Document Knowledge Pipeline

```text
Source Document
    |
    v
Document
    |
    v
DocumentPage
    |
    v
TextChunk
    |
    v
KnowledgeItem
    |
    v
Embedding
    |
    v
VectorDatabase
```

Document ingestion combines caller-supplied metadata with automatically extracted PDF page text.

Page-level chunking is the initial retrieval granularity, allowing retrieved information to retain traceability to its original document and page.

### Resource Knowledge Pipeline

```text
CSV / JSON Resource Data
    |
    v
Resource Validation
    |
    v
Structured Resource
    |
    v
Searchable Knowledge Representation
    |
    v
Embedding and Retrieval
    |
    v
Spatial Contextualization
```

Document and resource knowledge maintain distinct metadata requirements while supporting integration through shared retrieval and generation infrastructure.

---

## 7. Development Scope

### Phase 1 — Research Prototype and Technical Feasibility

Phase 1 focuses on:

- Reproducible document and resource ingestion.
- Semantic and spatial retrieval.
- Controlled retrieval experiments.
- Source-grounded response generation.
- Simulated SMS communication.
- Multi-turn conversation management.
- Unified document and resource retrieval.
- Interactive three-core prototype.
- Simulated provider resource management.
- Technical documentation and research evaluation.

### Phase 2 — Real-World Integration and Human-Centered Evaluation

Potential subsequent development includes:

- Authorized real-world resource data integration.
- Resource-directory APIs and provider partnerships.
- Actual SMS gateway integration.
- Information freshness and verification mechanisms.
- Persistent production infrastructure.
- Human-centered and participatory evaluation.
- Accessibility and usability studies.
- Deployment feasibility and operational assessment.

Phase 1 does not require actual SMS delivery, live shelter availability, or production deployment.

---

## 8. Current Implementation Status

**Repository status: December 30, 2026**

| Component | Status |
|---|---|
| Document models | Implemented |
| PDF ingestion | Implemented; consistency review required |
| Page-level chunking | Implemented; regression validation required |
| Knowledge conversion | Implemented |
| Qwen3 embedding service | Implemented |
| NumPy vector database | Implemented; consistency review required |
| Semantic retrieval | Implemented |
| Resource schema | Implemented |
| CSV/JSON resource ingestion | Implemented |
| Spatial retrieval | Merged |
| Synthetic resource retrieval benchmark | Merged; independent reproduction pending |
| Document knowledge indexing | Under development |
| Document retrieval benchmark | Planned |
| Context construction | Planned |
| Grounded response generation | Placeholder; implementation pending |
| Response validation | Planned |
| Unified RAG orchestration | Planned |
| Mock SMS backend | Planned |
| Conversation state management | Planned |
| Interactive phone simulator | Planned |
| Provider resource-management interface | Planned |
| Real SMS integration | Deferred to Phase 2 |

Implementation status does not imply experimental validation or readiness for public deployment.

---

## 9. Technical Stack

| Layer | Technology | Status |
|---|---|---|
| Programming language | Python | In use |
| Data modeling | Python dataclasses and Pydantic | In use |
| PDF processing | PyMuPDF | Implemented |
| Embedding model | Qwen3-Embedding-0.6B | Implemented |
| Embedding framework | Sentence Transformers | In use |
| Vector storage | NumPy-based VectorDatabase | Implemented |
| Semantic retrieval | Embedding similarity search | Implemented |
| Spatial retrieval | Geographic proximity and operating-hour adjustments | Implemented |
| Language model | Qwen3 through Ollama | Planned generation backend |
| Backend API | FastAPI | Planned |
| Messaging | Provider-independent mock SMS gateway | Planned |
| Conversation storage | Local session storage | Planned |
| Testing | pytest | In use |
| Research execution | Python scripts and Jupyter notebooks | Notebooks planned |
| Persistent database | PostgreSQL, PostGIS, pgvector | Future consideration |

Technology selections are subject to controlled evaluation and documented architectural decisions.

---

## 10. Repository Structure

The current repository is organized as follows:

```text
SANDI/
├── README.md
├── requirements.txt
├── data/
│   ├── eval/
│   ├── mock/
│   └── raw/
├── docs/
│   ├── resource_schema.md
│   └── retrieval_benchmark.md
├── prompts/
│   ├── eligibility_answer.txt
│   └── system_policy.txt
├── system/
│   ├── config.py
│   ├── main.py
│   ├── models/
│   │   ├── documents.py
│   │   ├── knowledge_items.py
│   │   ├── resources.py
│   │   └── retrieved_results.py
│   ├── rag/
│   │   ├── ingestion.py
│   │   ├── chunking.py
│   │   ├── embeddings.py
│   │   ├── vector_db.py
│   │   ├── retrieval.py
│   │   ├── spatial_retrieval.py
│   │   ├── eligibility_rules.py
│   │   ├── generation.py
│   │   ├── response_validator.py
│   │   └── pipeline.py
│   ├── resources/
│   │   ├── resource_ingestion.py
│   │   └── resource_text.py
│   └── eval/
│       └── retrieval_benchmark.py
└── tests/
```

### Planned Repository Extensions

```text
docs/
├── PROJECT_INDEX.md
├── ROADMAP.md
├── architecture.md
├── requirements_traceability.md
├── decisions/
└── research/
    ├── methodology.md
    ├── literature_review.md
    ├── feature_justification.md
    ├── experiment_protocol.md
    ├── labeling_guidelines.md
    ├── metrics_registry.md
    ├── research_log.md
    └── limitations.md

system/
├── api/
├── messaging/
└── conversation/

notebooks/
experiments/
results/
prototype/
```

The planned directories will be introduced incrementally as their corresponding milestones are implemented.

---

## 11. Getting Started

### Clone the Repository

```bash
git clone https://github.com/SD-HEART-SANDI/SANDI.git
cd SANDI
```

### Create a Virtual Environment

```bash
python -m venv .venv
```

macOS / Linux:

```bash
source .venv/bin/activate
```

Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

### Install Dependencies

```bash
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

### Run Tests

```bash
python -m pytest --collect-only -q
python -m pytest -q
```

**Development notice:** Environment setup and dependency consistency are currently under review as part of MS-01. A clean installation and complete test execution have not yet been independently verified for the current repository snapshot.

Model-backed tests may require additional downloads, local model infrastructure, and computational resources.

The validated Python version, dependency configuration, and model setup instructions will be documented following completion of the reproducibility milestone.

---

## 12. Research Experiments

SANDI uses controlled comparative experiments to investigate the contribution of individual system components.

| Experiment ID | Experiment | Baseline | Experimental Configuration | Primary Metrics |
|---|---|---|---|---|
| EXP-001 | Document Retrieval | BM25 lexical retrieval | Dense semantic retrieval | MRR, Hit@K, nDCG@K |
| EXP-002 | Spatial Resource Retrieval | Semantic-only retrieval | Spatially contextualized retrieval | MRR, Hit@K, constraint violations |
| EXP-003 | Grounded Generation | Generation without retrieval | Evidence-grounded generation | Correctness, faithfulness, citation accuracy |
| EXP-004 | Conversational Feasibility | Stateless interaction | Stateful SMS-oriented interaction | Scenario pass rate, latency, message segments |
| EXP-005 | Resource Update Feasibility | Static resource records | Simulated resource-update workflow | Update accuracy, propagation latency |

Experimental configurations and evaluation criteria will be finalized before execution.

### Preliminary Spatial Retrieval Results

The existing synthetic resource retrieval benchmark compares semantic-only retrieval against spatially contextualized retrieval.

| Metric | Semantic-Only | Spatial-Aware |
|---|---:|---:|
| Hit@1 | 0.73 | 0.80 |
| Hit@3 | 0.87 | 0.97 |
| Mean Reciprocal Rank | 0.83 | 0.89 |

Benchmark configuration:

- 30 labeled synthetic queries.
- 32 synthetic resource records.
- Qwen3 embeddings.
- Semantic similarity and geographic contextualization.

These results were originally reported in [PR #32](https://github.com/SD-HEART-SANDI/SANDI/pull/32), contributed by Ritik Padhy.

The benchmark was merged on December 29, 2026. Independent reproduction and additional evaluation remain pending.

See [Retrieval Benchmark Documentation](docs/retrieval_benchmark.md) for the existing methodology and limitations.

These preliminary results demonstrate performance under controlled synthetic conditions and should not be interpreted as evidence of improved real-world accessibility.

---

## 13. Research Reproducibility

SANDI separates reusable system implementation from experimental execution.

| Directory | Responsibility |
|---|---|
| `system/` | Reusable system implementation |
| `tests/` | Automated software validation |
| `data/` | Source data, synthetic records, and benchmark datasets |
| `notebooks/` | Interactive demonstrations and experimental execution |
| `experiments/` | Experimental configurations and execution protocols |
| `results/` | Raw predictions, metrics, and research figures |
| `docs/` | Technical documentation, design decisions, and research methodology |

The notebook, experiment, and results directories are planned extensions.

Jupyter notebooks should import existing system modules rather than independently redefine the implementation.

Each experimental run should document:

- Experiment ID and research question.
- Dataset version and provenance.
- Ground-truth relevance judgments.
- Baseline and experimental configurations.
- Model identifier and revision.
- Parameters and random seeds, where applicable.
- Python version and dependencies.
- Hardware and execution environment.
- Git commit SHA.
- Raw outputs and calculated metrics.
- Error analysis and limitations.

Expected results must remain distinguishable from measured outcomes.

---

## 14. Development Roadmap

| Milestone | Description | Target |
|---|---|---|
| [MS-01](https://github.com/SD-HEART-SANDI/SANDI/milestone/5) | System Consistency and Reproducibility | January 2, 2027 |
| [MS-02](https://github.com/SD-HEART-SANDI/SANDI/milestone/6) | Document Knowledge Pipeline | January 5, 2027 |
| [MS-03](https://github.com/SD-HEART-SANDI/SANDI/milestone/7) | Retrieval Experimentation | January 9, 2027 |
| [MS-04](https://github.com/SD-HEART-SANDI/SANDI/milestone/8) | Grounded Response Generation | January 11, 2027 |
| [MS-05](https://github.com/SD-HEART-SANDI/SANDI/milestone/9) | Conversation and Mock SMS | January 14, 2027 |
| [MS-06](https://github.com/SD-HEART-SANDI/SANDI/milestone/10) | Three-Core Prototype Integration | January 16, 2027 |
| [MS-07](https://github.com/SD-HEART-SANDI/SANDI/milestone/11) | Research Consolidation | January 17, 2027 |

Milestones represent development targets and may be revised based on implementation complexity, evaluation findings, and research requirements.

### Current Priority — MS-01

| Task ID | Task | GitHub Issue |
|---|---|---|
| DOC-001 | Establish project index and documentation standards | [#33](https://github.com/SD-HEART-SANDI/SANDI/issues/33) |
| DOC-002 | Rewrite README and setup instructions | [#34](https://github.com/SD-HEART-SANDI/SANDI/issues/34) |
| AI-002 | Reconcile document ingestion and model contracts | [#20](https://github.com/SD-HEART-SANDI/SANDI/issues/20) |
| AI-008 | Audit vector database and knowledge contracts | [#35](https://github.com/SD-HEART-SANDI/SANDI/issues/35) |
| EVAL-003 | Establish reproducible execution environment | [#36](https://github.com/SD-HEART-SANDI/SANDI/issues/36) |

System consistency and reproducibility should be established before introducing additional functionality.

---

## 15. Documentation and Collaboration

SANDI maintains consistent identifiers across its requirements, implementation, testing, and research documentation.

| Prefix | Purpose | Example |
|---|---|---|
| REQ | Functional requirement | REQ-01 |
| NFR | Non-functional requirement | NFR-01 |
| MS | Development milestone | MS-01 |
| AI | Intelligence implementation | AI-005 |
| DATA | Data infrastructure | DATA-003 |
| GEO | Geographic retrieval | GEO-001 |
| SMS | Messaging infrastructure | SMS-001 |
| CONV | Conversation management | CONV-001 |
| NET | Network infrastructure | NET-001 |
| UI | User interface | UI-001 |
| EVAL | Evaluation infrastructure | EVAL-005 |
| EXP | Research experiment | EXP-001 |
| DOC | Documentation | DOC-001 |
| ADR | Architecture decision | ADR-001 |
| UNIT | Unit test | UNIT-VDB-001 |
| INT | Integration test | INT-RAG-001 |
| SYS | System validation | SYS-001 |

Existing identifiers should be preserved, and revisions should be recorded in the SANDI Index.

### Development Workflow

```text
Requirements Analysis
        |
        v
GitHub Issue
        |
        v
Literature Review and Design Decisions
        |
        v
Implementation
        |
        v
Testing and Evaluation
        |
        v
Documentation and Research Insights
        |
        v
Pull Request and Review
        |
        v
Technical Tracker Update
```

### Project Management Resources

- [GitHub Issues](https://github.com/SD-HEART-SANDI/SANDI/issues)
- [GitHub Milestones](https://github.com/SD-HEART-SANDI/SANDI/milestones)
- [Pull Requests](https://github.com/SD-HEART-SANDI/SANDI/pulls)
- [Resource Schema Documentation](docs/resource_schema.md)
- [Retrieval Benchmark Documentation](docs/retrieval_benchmark.md)

The Requirement Analysis Document and SANDI Technical Tracker provide additional project management and research traceability.

---

## 16. Responsible AI, Privacy, and Limitations

SANDI is designed with consideration for the sensitivity of resource navigation and the potential consequences of inaccurate information.

Design priorities include:

- Source-grounded information.
- Transparent uncertainty communication.
- Minimal collection of personal information.
- Optional geographic disclosure.
- Appropriate handling of incomplete or conflicting evidence.
- Information provenance and verification.
- Clear distinction between synthetic and verified information.
- Avoidance of unsupported eligibility determinations.

The current system is a research prototype and is not intended for operational public assistance, emergency response, medical diagnosis, or authoritative eligibility determination.

Synthetic resource records must not be interpreted as actual service availability.

Real-world accessibility, usability, trust, and service-navigation outcomes require further evaluation with appropriate research protocols and ethical safeguards.

---

## 17. Methodological References

1. Hevner, A. R., March, S. T., Park, J., & Ram, S. (2004). Design science in information systems research. *MIS Quarterly, 28*(1), 75–105. https://doi.org/10.2307/25148625

2. Peffers, K., Tuunanen, T., Rothenberger, M. A., & Chatterjee, S. (2007). A design science research methodology for information systems research. *Journal of Management Information Systems, 24*(3), 45–77. https://doi.org/10.2753/MIS0742-1222240302

3. Venable, J., Pries-Heje, J., & Baskerville, R. (2016). FEDS: A framework for evaluation in design science research. *European Journal of Information Systems, 25*, 77–89. https://doi.org/10.1057/ejis.2014.36

4. Thakur, N., et al. (2021). BEIR: A heterogeneous benchmark for zero-shot evaluation of information retrieval models. *NeurIPS Datasets and Benchmarks*. https://arxiv.org/abs/2104.08663

5. Es, S., et al. (2024). RAGAS: Automated evaluation of retrieval augmented generation. *EACL System Demonstrations*. https://aclanthology.org/2024.eacl-demo.16/

Additional domain-specific literature and experimental references will be maintained in the research documentation.

---

## 18. Contributors

SANDI is developed through interdisciplinary research and collaboration.

Contributions to system development, experimental methodology, data infrastructure, geographic retrieval, and documentation are maintained through GitHub issues, commits, and pull requests.

Research authorship and publication contributions are determined separately from repository contribution statistics.

---

## 20. AI Usage and Development Transparency

SANDI incorporates AI-assisted development practices to support
implementation, testing, documentation, and research exploration.

All AI-assisted contributions remain subject to human review,
verification, and appropriate validation.

See [AI Usage and Development Transparency](docs/AI_USAGE.md)
for development classifications, review procedures, ethical
considerations, and research integrity guidelines.

## 19. License

SANDI is currently under active research and development.

Formal licensing and distribution terms remain to be established.

---

**Project status:** Active research and development

**Current phase:** Research prototype and technical feasibility

**Last updated:** December 30, 2026
