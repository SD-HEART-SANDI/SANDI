"""
File Name: retrieval_benchmark.py
Purpose: Measure how well SANDI search finds the right resource for a question (EVAL-001)
Goals:
- Load labeled test questions, each with the resource ID(s) that should be found
- Rank every resource for every question
- Score the ranking with Hit@1, Hit@3 and MRR, overall and per question type
- Write a Markdown report
Run:
    python -m system.eval.retrieval_benchmark
Architecture Decision:
The scoring takes any ranker (a function: question -> ranked resource IDs). Today it scores
meaning-only (semantic) search. GEO-001 can plug in a location-aware ranker and compare both
on the same questions.
"""
import argparse
import contextlib
import io
import json
from collections.abc import Callable
from dataclasses import dataclass
from datetime import date
from pathlib import Path
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

from system.config import settings
from system.models.resources import (
    SD_MAX_LATITUDE, SD_MAX_LONGITUDE, SD_MIN_LATITUDE, SD_MIN_LONGITUDE, Resource,
)
from system.resources.resource_text import resource_to_knowledge_item

EVAL_DIR = Path(__file__).parent.parent.parent / "data" / "eval"
DEFAULT_QUESTIONS = EVAL_DIR / "retrieval_benchmark.json"
DEFAULT_RESOURCES = EVAL_DIR / "benchmark_resources.json"

QuestionType = Literal["direct", "informal", "geographic", "constraint"]
QUESTION_TYPES: tuple[str, ...] = ("direct", "informal", "geographic", "constraint")


class UserLocation(BaseModel):
    """Where the person is. Meaning-only search ignores it; GEO-001 will use it."""
    model_config = ConfigDict(frozen=True, extra="forbid")

    place: str
    latitude: float = Field(ge=SD_MIN_LATITUDE, le=SD_MAX_LATITUDE)
    longitude: float = Field(ge=SD_MIN_LONGITUDE, le=SD_MAX_LONGITUDE)


class BenchmarkQuestion(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")

    id: str
    type: QuestionType
    question: str = Field(min_length=1)
    expected_ids: tuple[str, ...] = Field(min_length=1)  #any of these counts as a correct answer
    user_location: UserLocation | None = None


@dataclass
class QuestionResult:
    question: BenchmarkQuestion
    ranked_ids: list[str]  #every resource ID, best match first

    @property
    def first_correct_rank(self) -> int | None:
        #Position (1 = top) of the first correct resource, or None if it never shows up
        for rank, resource_id in enumerate(self.ranked_ids, start=1):
            if resource_id in self.question.expected_ids:
                return rank
        return None


"""
Scores
"""
def hit_at_k(ranked_ids: list[str], expected_ids: tuple[str, ...], k: int) -> float:
    #1 if a correct resource is in the top k, else 0
    return 1.0 if any(resource_id in expected_ids for resource_id in ranked_ids[:k]) else 0.0


def reciprocal_rank(ranked_ids: list[str], expected_ids: tuple[str, ...]) -> float:
    #1 / position of the first correct resource: 1st = 1, 2nd = 0.5, 3rd = 0.33, missing = 0
    for rank, resource_id in enumerate(ranked_ids, start=1):
        if resource_id in expected_ids:
            return 1.0 / rank
    return 0.0


def score(results: list[QuestionResult]) -> dict[str, float]:
    if not results:
        return {"questions": 0, "hit@1": 0.0, "hit@3": 0.0, "mrr": 0.0}
    count = len(results)
    return {
        "questions": count,
        "hit@1": sum(hit_at_k(r.ranked_ids, r.question.expected_ids, 1) for r in results) / count,
        "hit@3": sum(hit_at_k(r.ranked_ids, r.question.expected_ids, 3) for r in results) / count,
        "mrr": sum(reciprocal_rank(r.ranked_ids, r.question.expected_ids) for r in results) / count,
    }


def score_by_type(results: list[QuestionResult]) -> dict[str, dict[str, float]]:
    scores = {"all": score(results)}
    for question_type in QUESTION_TYPES:
        scores[question_type] = score([r for r in results if r.question.type == question_type])
    return scores


"""
Loading files
"""
def load_questions(file_path: Path = DEFAULT_QUESTIONS) -> list[BenchmarkQuestion]:
    with open(file_path, encoding="utf-8") as file:
        data = json.load(file)
    return [BenchmarkQuestion(**item) for item in data["questions"]]


def load_resources(file_path: Path = DEFAULT_RESOURCES) -> list[Resource]:
    with open(file_path, encoding="utf-8") as file:
        data = json.load(file)
    return [Resource(**item) for item in data["resources"]]


"""
Running
"""
Ranker = Callable[[BenchmarkQuestion], list[str]]


def run_benchmark(questions: list[BenchmarkQuestion], ranker: Ranker) -> list[QuestionResult]:
    return [QuestionResult(question, ranker(question)) for question in questions]


def build_semantic_ranker(resources: list[Resource], model_name: str | None = None) -> Ranker:
    """Meaning-only search: the existing EmbeddingService + VectorDatabase, nothing else."""
    #Imported here so the scoring code and its tests do not need to load the embedding model
    from system.rag.embeddings import EmbeddingService
    from system.rag.vector_db import VectorDatabase

    embedding_service = EmbeddingService(model_name)
    vector_db = VectorDatabase()
    items = [resource_to_knowledge_item(resource) for resource in resources]
    with contextlib.redirect_stdout(io.StringIO()):  #VectorDatabase prints debug lines
        vector_db.add(items, embedding_service.embed_documents([item.summary for item in items]))

    def rank(question: BenchmarkQuestion) -> list[str]:
        query_vector = embedding_service.embed_query(question.question)
        with contextlib.redirect_stdout(io.StringIO()):
            #Rank every resource (not just top-k) so MRR is exact
            results = vector_db.search(query_vector, top_k=vector_db.count())
        return [result.items.id for result in results]

    return rank


"""
Writing output
"""
def write_report(results: list[QuestionResult], output_path: Path, ranker_name: str,
                 questions_file: str, resources_file: str) -> None:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    scores = score_by_type(results)
    lines = [
        "# Retrieval Benchmark Report",
        "",
        "**Synthetic data:** made-up questions and made-up resources. These numbers test the",
        "search code; they are not findings about real services or real users.",
        "",
        f"- Ranker: {ranker_name}",
        f"- Questions: `{questions_file}`",
        f"- Resources: `{resources_file}`",
        f"- Date: {date.today().isoformat()}",
        "",
        "## Scores",
        "",
        "| Question type | Questions | Hit@1 | Hit@3 | MRR |",
        "|---|---|---|---|---|",
    ]
    for name, values in scores.items():
        lines.append(f"| {name} | {values['questions']} | {values['hit@1']:.2f} "
                     f"| {values['hit@3']:.2f} | {values['mrr']:.2f} |")
    lines += ["", "## Every question", "",
              "| ID | Type | Question | Expected | Rank of first correct | Top 3 |",
              "|---|---|---|---|---|---|"]
    for result in results:
        rank = result.first_correct_rank
        lines.append(f"| {result.question.id} | {result.question.type} | {result.question.question} "
                     f"| {', '.join(result.question.expected_ids)} | {rank if rank else 'not found'} "
                     f"| {', '.join(result.ranked_ids[:3])} |")
    output_path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(description="Score SANDI search on the labeled test questions.")
    parser.add_argument("--questions", type=Path, default=DEFAULT_QUESTIONS)
    parser.add_argument("--resources", type=Path, default=DEFAULT_RESOURCES)
    parser.add_argument("--model", default=None, help=f"embedding model (default: {settings.EMBEDDING_MODEL})")
    parser.add_argument("--output-dir", type=Path, default=Path(settings.PROCESSED_DATA_DIR),
                        help="where to write the report (default: data/processed)")
    args = parser.parse_args()

    questions = load_questions(args.questions)
    resources = load_resources(args.resources)
    model_name = args.model or settings.EMBEDDING_MODEL
    results = run_benchmark(questions, build_semantic_ranker(resources, model_name))

    report_path = args.output_dir / "retrieval_benchmark_report.md"
    write_report(results, report_path, f"semantic only ({model_name})",
                 str(args.questions), str(args.resources))

    for name, values in score_by_type(results).items():
        print(f"{name:<11} n={values['questions']:<3} Hit@1={values['hit@1']:.2f} "
              f"Hit@3={values['hit@3']:.2f} MRR={values['mrr']:.2f}")
    print(f"Report: {report_path}")


if __name__ == "__main__":
    main()
