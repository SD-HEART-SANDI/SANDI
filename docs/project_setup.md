# SANDI — Environment Setup and Execution

## 1. Document Information

| Field | Description |
|---|---|
| Task ID | EVAL-003 |
| Milestone | MS-01 |
| Purpose | Establish consistent and reproducible system execution |
| Status | Under development |
| GitHub Issue | [#36](https://github.com/SD-HEART-SANDI/SANDI/issues/36) |

## 2. Environment Requirements

| Component | Version | Verification Status |
|---|---|---|
| Python | To be verified | Pending |
| Operating system | macOS / Linux / Windows | Record per execution |
| Package manager | pip | Record version |
| Dependencies | requirements.txt | Under review |
| Embedding model | Qwen3-Embedding-0.6B | Record model revision |
| Generation model | Qwen through Ollama | Planned |

## 3. Repository Setup

```bash
git clone https://github.com/SD-HEART-SANDI/SANDI.git
cd SANDI
```

## 4. Virtual Environment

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

## 5. Dependency Installation

```bash
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python -m pip check
```

## 6. Environment Verification

```bash
python --version
python -m pip --version
git rev-parse HEAD
git status --short
```

## 7. Software Testing

Execute all commands from the repository root.

Test collection:

```bash
python -m pytest --collect-only -q
```

Complete test suite:

```bash
python -m pytest -v
```

Individual components:

```bash
python -m pytest tests/test_ingestion.py -v
python -m pytest tests/test_chunking.py -v
python -m pytest tests/test_vector_db.py -v
python -m pytest tests/test_retrieval.py -v
python -m pytest tests/test_resources.py -v
python -m pytest tests/test_resource_ingestion.py -v
python -m pytest tests/test_spatial_retrieval.py -v
python -m pytest tests/test_retrieval_benchmark.py -v
```

## 8. Jupyter Notebook Execution

Notebook dependencies and execution procedures will be finalized under EVAL-006.

Notebooks should import reusable implementations from `system/` rather than duplicate core system logic.

## 9. Execution Record

| Field | Recorded Value |
|---|---|
| Run ID | |
| Execution date | |
| Contributor | |
| Git commit SHA | |
| Python version | |
| Operating system | |
| Hardware | |
| Dependency configuration | |
| Model and revision | |
| Dataset version | |
| Execution command | |
| Actual result | |
| Errors or warnings | |
| Limitations | |

## 10. Reproducibility Requirements

- Execute commands from the repository root.
- Use an isolated virtual environment.
- Record dependency and model versions.
- Preserve raw experimental outputs.
- Record dataset versions and configurations.
- Distinguish previously reported results from newly reproduced results.
- Avoid hardcoded machine-specific paths.
- Do not commit credentials, virtual environments, or sensitive data.

## 11. Known Issues

Record installation errors, dependency conflicts, unsupported environments, and unresolved execution problems here.

## 12. Verification Status

This document remains under development until a clean-environment installation and regression test execution have been successfully verified.