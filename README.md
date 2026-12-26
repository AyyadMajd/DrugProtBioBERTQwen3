# DrugProt Relation Extraction with BioBERT and Qwen3

Given a PubMed abstract with one chemical and one protein marked, predict how the chemical affects the protein (inhibitor, activator, substrate, and so on), or that the text states no relation.

**Main result:** fine-tuning an entity-aware BioBERT raised positive micro-F1 from **66.35% to 86.20%** on 7,501 held-out pairs. It also beat a LoRA-adapted Qwen3-1.7B (84.58%).

[Report](docs/report.pdf) · [Slides](docs/slides.pdf) · [Video](TODO-video-link)

## Example

| Marked text | Label |
|---|---|
| **Quercetin** and rutin also increased **alkaline phosphatase** activity … | `ACTIVATOR` |

An abstract often mentions many chemicals and proteins, and the same two names can be related in one sentence and unrelated in another. The model therefore classifies specific mentions, not just names.

## Results

All scores are percentages on the same 7,501 test pairs. Precision, recall and micro-F1 cover the 13 relation types and exclude `NO_RELATION`.

| Model | Precision | Recall | Micro-F1 | Macro-F1 | Accuracy |
|---|---:|---:|---:|---:|---:|
| Majority class | 0.00 | 0.00 | 0.00 | 0.00 | 50.89 |
| Frozen BioBERT, `[CLS]` only | 41.78 | 28.75 | 34.06 | 19.49 | 55.81 |
| Frozen BioBERT, entity spans | 66.52 | 66.18 | 66.35 | 47.41 | 77.91 |
| **Fine-tuned BioBERT, entity spans** | 85.05 | **87.38** | **86.20** | **64.90** | **91.51** |
| Qwen3-1.7B + LoRA, direct answer | 84.15 | 85.02 | 84.58 | 63.46 | 90.44 |
| Qwen3-1.7B + LoRA, chain of thought | **86.58** | 76.90 | 81.45 | 61.14 | 86.14 |

![F1 by relation type](results/figures/f1_by_relation.webp)

**What we learned**

- Fine-tuning helped most on relations the frozen model found hard, such as `INDIRECT-DOWNREGULATOR` (42.01 to 79.13 F1).
- Asking the adapted Qwen3 to reason before answering reduced wrong-type errors by 175 but missed 474 more true relations.
- Of the best model's 637 errors, 62% were the wrong relation type, 27% were false alarms and 11% were missed relations.

## How it works

1. Pair chemical and protein mentions in each abstract, and mark the target pair with `[CHEM]` and `[PROT]`.
2. Encode the text with `dmis-lab/biobert-base-cased-v1.2`.
3. Join the `[CLS]` vector with the average chemical and protein token vectors (3 × 768 = 2,304 features).
4. Classify into 14 labels with a small neural network (2,304 → 256 → 14).

BioBERT and the classifier are trained together with AdamW, mixed precision and early stopping on validation loss.

For comparison, we adapted Qwen3-1.7B with LoRA (rank 8, 1.6 million trainable parameters) to choose one of 14 lettered answers, either directly or after writing out its reasoning.

## Data

We use [DrugProt v1.2](https://doi.org/10.5281/zenodo.5119892) from BioCreative VII. The first notebook downloads it, so it is not stored here.

| Split | Abstracts | Pairs | With a relation |
|---|---:|---:|---:|
| Train | 2,807 | 29,385 | 48.8% |
| Validation | 496 | 5,142 | 48.6% |
| Test (official development set) | 703 | 7,501 | 49.1% |

No abstract appears in more than one split. See [docs/data.md](docs/data.md) and [docs/scoring.md](docs/scoring.md).

## Repository structure

```text
├── notebooks/
│   ├── 01_data_and_frozen_biobert.ipynb
│   ├── 02_finetune_biobert.ipynb
│   └── 03_qwen3_lora_cot.ipynb
├── src/
│   ├── simple_baseline.py
│   └── score.py
├── results/
│   ├── per_relation_scores.csv
│   └── figures/
├── docs/
│   ├── report.pdf
│   ├── slides.pdf
│   ├── data.md
│   └── scoring.md
├── requirements.txt
└── README.md
```

The code here covers four of the six results above. The `[CLS]`-only baseline and Qwen3's direct-answer scores are documented in the [report](docs/report.pdf), but their evaluation code is not included.

## Reproduce

The notebooks are written for Google Colab with a T4 GPU and save to `MyDrive/CIS530_DrugProt/`.

1. Run `01_data_and_frozen_biobert.ipynb`. It downloads and prepares the data, then trains the frozen baseline.
2. Run `02_finetune_biobert.ipynb`. It uses the splits from step 1 and trains the best model.

`03_qwen3_lora_cot.ipynb` trains the Qwen3-1.7B LoRA adapter and evaluates it with chain of thought (up to 512 reasoning tokens). It is included to show the method and its saved results. **It cannot run from this repository alone:** it resumes from a training checkpoint (step 352 of 919) that is not included.

To run the majority baseline and scorer locally, copy the prepared splits from Drive into `data/processed/`, then:

```bash
pip install -r requirements.txt
python src/simple_baseline.py --train data/processed/train.jsonl --input data/processed/test.jsonl --out output/majority.jsonl
python src/score.py --gold data/processed/test.jsonl --pred output/majority.jsonl
```

## Limitations

- **Not comparable to the DrugProt leaderboard.** We sampled the negative pairs and tested on the official development set, not the hidden test set.
- The model needs chemical and protein mentions to be marked already.
- It got none of the 15 test examples of the three rarest relation types right. One of those types had no training examples.

## Team

Yanji Gao, Yongqi Huang, Jin Jiang and Majd Ayyad. Final project for CIS 5300, University of Pennsylvania.

**My contribution (Majd Ayyad):** TODO: list the parts you personally built.

## References

- Miranda-Escalada et al. (2023), [DrugProt overview](https://doi.org/10.1093/database/baad080)
- Lee et al. (2020), [BioBERT](https://doi.org/10.1093/bioinformatics/btz682)
- Wu and He (2019), [R-BERT](https://arxiv.org/abs/1905.08284)
- Yang et al. (2025), [Qwen3](https://arxiv.org/abs/2505.09388)
