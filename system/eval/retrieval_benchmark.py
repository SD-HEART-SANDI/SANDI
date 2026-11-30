"""
File Name: retrieval_benchmark.py
Purpose: Measure how well SANDI search finds the right resource for a question
         (EVAL-001), and compare meaning-only with location-aware search (GEO-001)
Goals:
- Load labeled test questions, each with the resource ID(s) that should be found
- Rank every resource for every question, with each search method
- Score the ranking with Hit@1, Hit@3 and MRR, overall and per question type
- Write a Markdown report that compares the methods side by side
Run:
    python -m system.eval.retrieval_benchmark
Architecture Decision:
The scoring takes any ranker (a function: question -> ranked resource IDs), so both search
methods are scored the same way on the same questions
"""
import argparse
import json
from collections.abc import Callable
from dataclasses import dataclass
from datetime import date, time
from pathlib import Path
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

from system.config import settings
from system.models.resources import (
    SD_MAX_LATITUDE, SD_MAX_LONGITUDE, SD_MIN_LATITUDE, SD_MIN_LONGITUDE, Resource, Weekday,
)

EVAL_DIR = Path(__file__).parent.parent.parent / "data" / "eval"
DEFAULT_QUESTIONS = EVAL_DIR / "retrieval_benchmark.json"
DEFAULT_RESOURCES = EVAL_DIR / "benchmark_resources.json"

QuestionType = Literal["direct", "informal", "geographic", "constraint"]
QUESTION_TYPES: tuple[str, ...] = ("direct", "informal", "geographic", "constraint")


class UserLocation(BaseModel):
    """Where the person is. Meaning-only search ignores it; location-aware search uses it."""
    model_config = ConfigDict(frozen=True, extra="forbid")

    place: str
    latitude: float = Field(ge=SD_MIN_LATITUDE, le=SD_MAX_LATITUDE)
    longitude: float = Field(ge=SD_MIN_LONGITUDE, le=SD_MAX_LONGITUDE)


class NeededAt(BaseModel):
    """When the person needs help. Meaning-only search ignores it; location-aware search uses it."""
    model_config = ConfigDict(frozen=True, extra="forbid")

    day: Weekday
    time: time


class BenchmarkQuestion(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")

    id: str
    type: QuestionType
    question: str = Field(min_length=1)
    expected_ids: tuple[str, ...] = Field(min_length=1)  #any of these counts as a correct answer
    user_location: UserLocation | None = None
    needed_at: NeededAt | None = None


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


def build_rankers(resources: list[Resource], model_name: str | None = None) -> dict[str, Ranker]:
    """
    Both search methods, sharing one embedding model and one index:
    - "semantic": meaning only (EVAL-001 baseline)
    - "spatial": meaning + distance + open when needed (GEO-001)
    """
    #Imported here so the scoring code and its tests do not need to load the embedding model
    from system.rag.embeddings import EmbeddingService
    from system.rag.spatial_retrieval import SpatialRetrieval

    search = SpatialRetrieval(resources, EmbeddingService(model_name))

    def semantic(question: BenchmarkQuestion) -> list[str]:
        ranked = search.rank(question.question, use_location=False, use_hours=False)
        return [item.resource.id for item in ranked]

    def spatial(question: BenchmarkQuestion) -> list[str]:
        location, needed = question.user_location, question.needed_at
        ranked = search.rank(
            question.question,
            latitude=location.latitude if location else None,
            longitude=location.longitude if location else None,
            day=needed.day if needed else None,
            at=needed.time if needed else None,
        )
        return [item.resource.id for item in ranked]

    return {"semantic": semantic, "spatial": spatial}


"""
Writing output
"""
def write_report(results: dict[str, list[QuestionResult]], output_path: Path, model_name: str,
                 questions_file: str, resources_file: str) -> None:
    """results: one list of QuestionResult per search method, e.g. {"semantic": [...], "spatial": [...]}"""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    methods = list(results)
    lines = [
        "# Retrieval Benchmark Report",
        "",
        "**Synthetic data:** made-up questions and made-up resources. These numbers test the",
        "search code; they are not findings about real services or real users.",
        "",
        f"- Search methods: {', '.join(methods)}",
        f"- Embedding model: {model_name}",
        f"- Questions: `{questions_file}`",
        f"- Resources: `{resources_file}`",
        f"- Date: {date.today().isoformat()}",
        "",
        "## Scores",
        "",
        "| Question type | Questions | Method | Hit@1 | Hit@3 | MRR |",
        "|---|---|---|---|---|---|",
    ]
    by_method = {method: score_by_type(method_results) for method, method_results in results.items()}
    for question_type in ("all",) + QUESTION_TYPES:
        for method in methods:
            values = by_method[method][question_type]
            lines.append(f"| {question_type} | {values['questions']} | {method} | {values['hit@1']:.2f} "
                         f"| {values['hit@3']:.2f} | {values['mrr']:.2f} |")

    rank_headers = " | ".join(f"Rank ({method})" for method in methods)
    lines += ["", "## Every question", "",
              "Rank = position of the first correct resource (1 = top).", "",
              f"| ID | Type | Question | Expected | {rank_headers} | Top 3 ({methods[-1]}) |",
              "|---|---|---|---|" + "---|" * len(methods) + "---|"]
    for index, question in enumerate(results[methods[0]]):
        ranks = " | ".join(str(results[method][index].first_correct_rank or "not found")
                           for method in methods)
        top3 = ", ".join(results[methods[-1]][index].ranked_ids[:3])
        lines.append(f"| {question.question.id} | {question.question.type} | {question.question.question} "
                     f"| {', '.join(question.question.expected_ids)} | {ranks} | {top3} |")
    output_path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(description="Score and compare SANDI search methods on the labeled test questions.")
    parser.add_argument("--questions", type=Path, default=DEFAULT_QUESTIONS)
    parser.add_argument("--resources", type=Path, default=DEFAULT_RESOURCES)
    parser.add_argument("--model", default=None, help=f"embedding model (default: {settings.EMBEDDING_MODEL})")
    parser.add_argument("--output-dir", type=Path, default=Path(settings.PROCESSED_DATA_DIR),
                        help="where to write the report (default: data/processed)")
    args = parser.parse_args()

    questions = load_questions(args.questions)
    resources = load_resources(args.resources)
    model_name = args.model or settings.EMBEDDING_MODEL
    results = {method: run_benchmark(questions, ranker)
               for method, ranker in build_rankers(resources, model_name).items()}

    report_path = args.output_dir / "retrieval_benchmark_report.md"
    write_report(results, report_path, model_name, str(args.questions), str(args.resources))

    for method, method_results in results.items():
        for name, values in score_by_type(method_results).items():
            print(f"{method:<9} {name:<11} n={values['questions']:<3} Hit@1={values['hit@1']:.2f} "
                  f"Hit@3={values['hit@3']:.2f} MRR={values['mrr']:.2f}")
    print(f"Report: {report_path}")


if __name__ == "__main__":
    main()
