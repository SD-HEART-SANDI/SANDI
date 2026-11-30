# SANDI Retrieval Benchmark (EVAL-001)

A fixed set of test questions to check how well SANDI's search finds the right resource.
We use it to see if a change to search makes things better or worse.

**All data here is synthetic.** The questions and the resources are made up for testing.
The scores test the search code. They are not findings about real services or real people.

## Files

| File | What it is |
|---|---|
| `data/eval/benchmark_resources.json` | 32 made-up downtown resources (food, shelter, health, hygiene, benefits, other) |
| `data/eval/retrieval_benchmark.json` | 30 labeled questions, each with the resource ID(s) that should be found |
| `system/eval/retrieval_benchmark.py` | Script that runs the questions and scores the results |
| `system/resources/resource_text.py` | Turns a resource into the text that gets searched |

## Question types

| Type | What it tests | Example |
|---|---|---|
| `direct` (8) | Plain, complete questions | "Where can I take a shower?" |
| `informal` (7) | Slang, typos, texting style | "my phone dead where can i charge it" |
| `geographic` (7) | The answer depends on where the person is | "shower near me" (person in Barrio Logan) |
| `constraint` (8) | Who the person is or when they need help | "I'm a veteran looking for housing help." |

Some geographic questions include a `user_location`. Meaning-only search ignores it.
GEO-001 (location-aware search) will use it and compare against the scores below.

A question can list more than one correct resource. Any of them counts as a hit.

## Scores

1. Search ranks all resources for each question, best match first.
2. We find the position (rank) of the first correct resource.
3. We score it:
   - **Hit@1**: share of questions where a correct resource is ranked 1st.
   - **Hit@3**: share of questions where a correct resource is in the top 3.
   - **MRR** (Mean Reciprocal Rank): average of 1 / rank. 1st = 1, 2nd = 0.5, 3rd = 0.33.
     1.0 means always first.

## Run

```bash
python -m system.eval.retrieval_benchmark
```

The first run downloads the embedding model (`Qwen/Qwen3-Embedding-0.6B`, about 1.2 GB).
The report goes to `data/processed/retrieval_benchmark_report.md` (not in git).
Options: `--questions`, `--resources`, `--model`, `--output-dir`.

## Baseline: meaning-only search

Run on 2026-11-29 with `Qwen/Qwen3-Embedding-0.6B` (synthetic data):

| Question type | Questions | Hit@1 | Hit@3 | MRR |
|---|---|---|---|---|
| all | 30 | 0.73 | 0.87 | 0.83 |
| direct | 8 | 0.88 | 0.88 | 0.91 |
| informal | 7 | 0.57 | 0.86 | 0.75 |
| geographic | 7 | 0.43 | 0.71 | 0.63 |
| constraint | 8 | 1.00 | 1.00 | 1.00 |

What this shows:
- **Geographic questions are the weakest.** "Shower near me" or "clinic close to me" cannot be
  answered from meaning alone. This is the gap GEO-001 should close.
- **Informal questions** often get a close-but-wrong match ranked first.
- **Constraint questions are too easy right now.** The made-up resource names contain the key
  words (for example "Veterans", "Senior", "Late Night"). Harder versions should be added later.
