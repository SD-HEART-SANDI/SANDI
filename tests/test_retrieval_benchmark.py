"""
File Name: test_retrieval_benchmark.py
Purpose: Unit tests for the retrieval benchmark (EVAL-001)
Goals:
- Hit@1, Hit@3 and MRR are calculated correctly
- The question set is well formed: 20-30 questions, all four types, every answer ID exists
- The benchmark runs and writes a comparison report (with fake rankers, so no model download)
"""
from collections import Counter

import pytest

from system.eval.retrieval_benchmark import (
    QUESTION_TYPES, BenchmarkQuestion, QuestionResult, hit_at_k, load_questions,
    load_resources, reciprocal_rank, run_benchmark, score, score_by_type, write_report,
)
from system.resources.resource_text import resource_to_knowledge_item, resource_to_text


def make_question(expected=("food-001",), question_type="direct") -> BenchmarkQuestion:
    return BenchmarkQuestion(id="q", type=question_type, question="test", expected_ids=expected)


"""
Scores
"""
def test_hit_at_k():
    ranked = ["a", "b", "c", "d"]
    assert hit_at_k(ranked, ("a",), 1) == 1.0
    assert hit_at_k(ranked, ("c",), 1) == 0.0
    assert hit_at_k(ranked, ("c",), 3) == 1.0
    assert hit_at_k(ranked, ("d",), 3) == 0.0
    assert hit_at_k(ranked, ("x", "b"), 3) == 1.0  #any expected ID counts


def test_reciprocal_rank():
    ranked = ["a", "b", "c", "d"]
    assert reciprocal_rank(ranked, ("a",)) == 1.0
    assert reciprocal_rank(ranked, ("b",)) == 0.5
    assert reciprocal_rank(ranked, ("d", "c")) == pytest.approx(1 / 3)  #first correct one wins
    assert reciprocal_rank(ranked, ("x",)) == 0.0


def test_score_averages_over_questions():
    results = [
        QuestionResult(make_question(("a",)), ["a", "b", "c"]),  #rank 1
        QuestionResult(make_question(("c",)), ["a", "b", "c"]),  #rank 3
    ]
    values = score(results)
    assert values["questions"] == 2
    assert values["hit@1"] == 0.5
    assert values["hit@3"] == 1.0
    assert values["mrr"] == pytest.approx((1 + 1 / 3) / 2)


def test_score_by_type_splits_results():
    results = [
        QuestionResult(make_question(("a",), "direct"), ["a"]),
        QuestionResult(make_question(("a",), "informal"), ["b", "a"]),
    ]
    scores = score_by_type(results)
    assert scores["all"]["questions"] == 2
    assert scores["direct"]["mrr"] == 1.0
    assert scores["informal"]["mrr"] == 0.5
    assert scores["geographic"]["questions"] == 0


"""
Question set and resources
"""
def test_question_set_size_and_types():
    questions = load_questions()
    assert 20 <= len(questions) <= 30
    counts = Counter(q.type for q in questions)
    assert set(counts) == set(QUESTION_TYPES)
    assert all(count >= 5 for count in counts.values())


def test_question_ids_are_unique():
    ids = [q.id for q in load_questions()]
    assert len(ids) == len(set(ids))


def test_expected_ids_exist_in_resources():
    resource_ids = {resource.id for resource in load_resources()}
    for question in load_questions():
        missing = set(question.expected_ids) - resource_ids
        assert not missing, f"{question.id} points to unknown resources {missing}"


def test_benchmark_resources_are_valid_and_unique():
    resources = load_resources()  #Resource(**record) raises if a record is broken
    ids = [resource.id for resource in resources]
    assert len(ids) == len(set(ids))


def test_resource_text_has_key_facts():
    resource = load_resources()[0]
    text = resource_to_text(resource)
    assert resource.name in text
    assert resource.eligibility in text
    item = resource_to_knowledge_item(resource)
    assert item.id == resource.id and item.summary == text


"""
Running
"""
def test_run_benchmark_with_fake_ranker(tmp_path):
    questions = load_questions()
    resource_ids = [resource.id for resource in load_resources()]

    #Perfect ranker: puts the first expected answer on top
    def perfect(question):
        return [question.expected_ids[0]] + [i for i in resource_ids if i != question.expected_ids[0]]

    results = run_benchmark(questions, perfect)
    assert score(results) == {"questions": len(questions), "hit@1": 1.0, "hit@3": 1.0, "mrr": 1.0}

    #Worst ranker: reverses the perfect order
    worst = run_benchmark(questions, lambda question: list(reversed(perfect(question))))

    report = tmp_path / "report.md"
    write_report({"perfect": results, "worst": worst}, report, "fake (test)",
                 "questions.json", "resources.json")
    text = report.read_text()
    assert "Synthetic data" in text
    assert f"| all | {len(questions)} | perfect | 1.00 | 1.00 | 1.00 |" in text
    assert "| Rank (perfect) | Rank (worst) |" in text


def test_questions_with_time_load():
    timed = [q for q in load_questions() if q.needed_at is not None]
    assert timed, "some questions should say when help is needed"
    assert all(q.needed_at.day in ("mon", "tue", "wed", "thu", "fri", "sat", "sun") for q in timed)
