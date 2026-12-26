# Data

All experiments use **DrugProt v1.2**, released for BioCreative VII Track 1 ([Zenodo, DOI 10.5281/zenodo.5119892](https://doi.org/10.5281/zenodo.5119892)). It contains PubMed abstracts with chemical and protein mentions and labeled relations between them.

The data is not stored in this repository. `notebooks/01_data_and_frozen_biobert.ipynb` downloads `drugprot-training-development-test-background.zip` (13.4 MB) and prepares it.

## Source files

Each split has three tab-separated files with no header row:

| File | Fields, in order |
|---|---|
| `drugprot_<split>_abstracs.tsv` | PMID, title, abstract |
| `drugprot_<split>_entities.tsv` | PMID, entity ID, entity type, start offset, end offset, mention text |
| `drugprot_<split>_relations.tsv` | PMID, relation label, `Arg1:<chemical ID>`, `Arg2:<protein ID>` |

The spelling `abstracs` comes from the original archive. Entity IDs such as `T1` are only unique within one abstract, and end offsets are exclusive.

| Official split | Abstracts | Entity mentions | Relations | Used here for |
|---|---:|---:|---:|---|
| Training | 3,500 | 89,529 | 17,274 | Training and validation |
| Development | 750 | 18,858 | 3,761 | Final test |

The archive's test and background files have no public labels, so we do not use them.

## Preparation

1. Pair every chemical mention with every protein mention in the same abstract.
2. Keep the labeled pairs, and sample unlabeled pairs as `NO_RELATION`: about one per labeled pair, with at least 1 (when available) and at most 40 per abstract.
3. Skip pairs with more than one label (201 training, 30 development) and pairs with overlapping or mismatched offsets (274 training, 64 development).
4. Mark the target pair in the text with `[CHEM] … [/CHEM]` and `[PROT] … [/PROT]`.
5. Split the official training abstracts 85/15 into training and validation (seed 530). No abstract appears in more than one split.

Abstracts with no remaining pairs drop out, so the counts below are lower than the official ones.

## Label counts

| Label | Train | Validation | Test |
|---|---:|---:|---:|
| `NO_RELATION` | 15,058 | 2,642 | 3,817 |
| `INHIBITOR` | 4,602 | 721 | 1,137 |
| `SUBSTRATE` | 1,687 | 297 | 490 |
| `DIRECT-REGULATOR` | 1,685 | 398 | 434 |
| `ACTIVATOR` | 1,191 | 172 | 231 |
| `INDIRECT-DOWNREGULATOR` | 1,132 | 173 | 325 |
| `INDIRECT-UPREGULATOR` | 1,125 | 228 | 299 |
| `PRODUCT-OF` | 816 | 104 | 156 |
| `ANTAGONIST` | 788 | 132 | 213 |
| `PART-OF` | 721 | 158 | 254 |
| `AGONIST` | 533 | 103 | 130 |
| `AGONIST-ACTIVATOR` | 26 | 2 | 10 |
| `SUBSTRATE_PRODUCT-OF` | 21 | 3 | 3 |
| `AGONIST-INHIBITOR` | 0 | 9 | 2 |
| **Total pairs** | **29,385** | **5,142** | **7,501** |
| **Abstracts** | **2,807** | **496** | **703** |

`AGONIST-INHIBITOR` has no training examples, so the models cannot learn it from this split.

## Prepared format

The notebook writes `train.jsonl`, `validation.jsonl` and `test.jsonl`, with one pair per line:

| Field | Meaning |
|---|---|
| `pmid`, `chemical_id`, `protein_id` | Together, a unique key for the pair |
| `chemical`, `protein` | Mention text |
| `text` | Title and abstract with the target pair marked |
| `label` | One of the 14 labels above |

## Reference

Miranda-Escalada et al. (2023), [Overview of DrugProt task at BioCreative VII](https://doi.org/10.1093/database/baad080), *Database*.
