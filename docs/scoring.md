# Scoring

`src/score.py` compares one predicted label per pair with the gold label. It matches pairs by `pmid`, `chemical_id` and `protein_id`, not by row order.

## Metric

The main metric is **positive micro-F1**, which pools all 13 relation types and excludes `NO_RELATION`.

- **TP:** a predicted relation with exactly the right type.
- **FP:** a predicted relation that is absent or has a different type in the gold data.
- **FN:** a gold relation that was missed or given the wrong type.

A wrong type therefore counts as both an FP and an FN.

```text
Precision = TP / (TP + FP)
Recall    = TP / (TP + FN)
F1        = 2 * Precision * Recall / (Precision + Recall)
```

Undefined scores are set to 0. The script also reports accuracy over all 14 labels, macro-F1 over the relation types, and scores for each type.

**This is a simplified benchmark with one label per pair and sampled negatives. It is not the official DrugProt leaderboard scoring.**

## Run it

From the repository root, with the prepared splits in `data/processed/` (see [data.md](data.md)):

```bash
python src/simple_baseline.py --train data/processed/train.jsonl --input data/processed/test.jsonl --out output/majority.jsonl
python src/score.py --gold data/processed/test.jsonl --pred output/majority.jsonl
```

Add `--out scores.json` to the second command to save the scores.

Expected result for the majority baseline: accuracy 0.5089, and 0.0000 for positive micro-precision, micro-recall, micro-F1 and macro-F1.
