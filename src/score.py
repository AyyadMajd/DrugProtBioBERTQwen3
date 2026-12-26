#!/usr/bin/env python3
"""Simplified DrugProt single-label evaluation. Positive-relation micro-F1 excludes NO_RELATION."""
import argparse
import json
from pathlib import Path
import pandas as pd
from sklearn.metrics import precision_recall_fscore_support, accuracy_score

KEYS = ['pmid', 'chemical_id', 'protein_id']
NEGATIVE = 'NO_RELATION'

def evaluate(gold_path, pred_path):
    gold = pd.read_json(gold_path, lines=True, dtype={k: str for k in KEYS})
    pred = pd.read_json(pred_path, lines=True, dtype={k: str for k in KEYS})
    assert all(k in gold.columns for k in KEYS + ['label']), 'Missing gold columns'
    assert all(k in pred.columns for k in KEYS + ['predicted_label']), 'Missing prediction columns'
    assert not gold.duplicated(KEYS).any(), 'Duplicate gold keys'
    assert not pred.duplicated(KEYS).any(), 'Duplicate prediction keys'
    if gold.label.isna().any() or pred.predicted_label.isna().any():
        raise ValueError('Missing gold/predicted labels')
    gkeys = set(map(tuple, gold[KEYS].astype(str).to_numpy()))
    pkeys = set(map(tuple, pred[KEYS].astype(str).to_numpy()))
    if gkeys != pkeys:
        raise ValueError(f'Mismatched example sets: missing={len(gkeys-pkeys)}, extra={len(pkeys-gkeys)}')
    df = gold[KEYS+['label']].merge(pred[KEYS+['predicted_label']], on=KEYS, validate='one_to_one')
    gold_values, predicted_values = df.label.tolist(), df.predicted_label.tolist()
    positive = sorted((set(gold_values)|set(predicted_values)) - {NEGATIVE})
    if positive:
        p,r,f,_ = precision_recall_fscore_support(gold_values,predicted_values, labels=positive, average='micro',zero_division=0)
        _,_,macro_f,_ = precision_recall_fscore_support(gold_values,predicted_values,labels=positive,average='macro',zero_division=0)
        pp,rr,ff,support = precision_recall_fscore_support(gold_values,predicted_values,labels=positive,average=None,zero_division=0)
    else:
        p=r=f=macro_f=0.0
        pp=rr=ff=support=[]
    result = {'n_examples':len(df),'accuracy':float(accuracy_score(gold_values,predicted_values)),
              'positive_micro_precision':float(p),'positive_micro_recall':float(r),
              'positive_micro_f1':float(f),'positive_macro_f1':float(macro_f),
              'per_class':{lab:{'precision':float(pi),'recall':float(ri),'f1':float(fi),'support':int(si)}
                           for lab,pi,ri,fi,si in zip(positive,pp,rr,ff,support)}}
    return result

if __name__ == '__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('--gold',required=True)
    ap.add_argument('--pred',required=True)
    ap.add_argument('--out')
    args=ap.parse_args()
    result=evaluate(args.gold,args.pred)
    print(json.dumps(result,indent=2))
    if args.out:
        Path(args.out).parent.mkdir(parents=True,exist_ok=True)
        Path(args.out).write_text(json.dumps(result,indent=2),encoding='utf-8')
