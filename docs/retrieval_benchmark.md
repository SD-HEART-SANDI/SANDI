# SANDI Retrieval Benchmark (EVAL-001) and Location-Aware Search (GEO-001)

A fixed set of test questions to check how well SANDI's search finds the right resource.
We use it to see if a change to search makes things better or worse. It compares two methods:

- **Meaning-only search** (EVAL-001 baseline): ranks resources by how close their meaning is to the question.
- **Location-aware search** (GEO-001): the same, plus where the person is and whether the place is open when they need it.

**All data here is synthetic.** The questions and the resources are made up for testing.
The scores test the search code. They are not findings about real services or real people.

## Files

| File | What it is |
|---|---|
| `data/eval/benchmark_resources.json` | 32 made-up downtown resources (food, shelter, health, hygiene, benefits, other) |
| `data/eval/retrieval_benchmark.json` | 30 labeled questions, each with the resource ID(s) that should be found |
| `system/eval/retrieval_benchmark.py` | Script that runs the questions with both methods and scores the results |
| `system/rag/spatial_retrieval.py` | Location-aware search |
| `system/resources/resource_text.py` | Turns a resource into the text that gets searched |

## Question types

| Type | What it tests | Example |
|---|---|---|
| `direct` (8) | Plain, complete questions | "Where can I take a shower?" |
| `informal` (7) | Slang, typos, texting style | "my phone dead where can i charge it" |
| `geographic` (7) | The answer depends on where the person is | "shower near me" (person in Barrio Logan) |
| `constraint` (8) | Who the person is or when they need help | "I'm a veteran looking for housing help." |

Some questions include extra facts that meaning-only search ignores:
- `user_location`: where the person is (6 geographic questions).
- `needed_at`: the day and time they need help (5 questions, such as "tonight" or "on Sunday").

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
It runs both methods. The report goes to `data/processed/retrieval_benchmark_report.md` (not in git).
Options: `--questions`, `--resources`, `--model`, `--output-dir`.

## Results

### Baseline: meaning-only search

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

### Location-aware search (GEO-001)

How it works:
1. Start with the meaning score for each resource (same as above).
2. Find where the person is: their shared location, or a downtown neighborhood named in the
   question (for example "around Columbia"). Neighborhood centers are approximate.
3. Add up to **0.15** for being close. The boost halves about every 700 m (1 km scale).
4. Take away **0.10** if the place is known to be closed when the person needs it.
   Places with unknown hours are not penalized.
5. Rank by the final score. Far or closed places move down but are never removed, because
   hours and locations in the data can be wrong.

The weights (0.15 and 0.10) were set from the size of the meaning scores (the gap between the
1st and 3rd match is usually about 0.15), before looking at the comparison results.

Run on 2026-11-29 with `Qwen/Qwen3-Embedding-0.6B` (synthetic data):

| Question type | Questions | Meaning-only MRR | Location-aware MRR | Meaning-only Hit@1 | Location-aware Hit@1 | Meaning-only Hit@3 | Location-aware Hit@3 |
|---|---|---|---|---|---|---|---|
| all | 30 | 0.83 | **0.89** | 0.73 | **0.80** | 0.87 | **0.97** |
| direct | 8 | 0.91 | 0.91 | 0.88 | 0.88 | 0.88 | 0.88 |
| informal | 7 | 0.75 | **0.79** | 0.57 | 0.57 | 0.86 | **1.00** |
| geographic | 7 | 0.63 | **0.86** | 0.43 | **0.71** | 0.71 | **1.00** |
| constraint | 8 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 |

What this shows:
- **Geographic questions improve the most** (MRR 0.63 to 0.86). "Shower near me" and
  "food near me" now rank the closest match first.
- **No question type got worse.**
- **Distance can pull up the wrong kind of place.** For "help with benefits around Columbia",
  a nearby mental health center is now 1st and the benefits desk is 2nd.
- **Closed penalty is gentle.** For "grub tonight" (Friday 6 pm), a Saturday-only grocery
  giveaway still ranks 1st.

Weight check: we also tried distance weights from 0.05 to 0.30 and closed penalties from 0.05
to 0.20. Location-aware MRR stayed between 0.88 and 0.93 every time, so the gain does not
depend on one lucky setting. With only 30 made-up questions, we did not tune the weights to
the best score; that would overfit.
