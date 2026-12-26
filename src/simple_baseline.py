#!/usr/bin/env python3
"""Majority-class prediction on the simplified DrugProt candidate-pair dataset."""
import argparse
from pathlib import Path
import pandas as pd
KEYS=['pmid','chemical_id','protein_id']

def make_predictions(train_path, input_path, output_path):
    train=pd.read_json(train_path,lines=True,dtype={k:str for k in KEYS})
    inputs=pd.read_json(input_path,lines=True,dtype={k:str for k in KEYS})
    majority=train.label.value_counts().idxmax()
    out=inputs[KEYS].copy()
    out['predicted_label']=majority
    output_path=Path(output_path)
    output_path.parent.mkdir(parents=True,exist_ok=True)
    out.to_json(output_path,orient='records',lines=True,force_ascii=False)
    return majority,len(out)

if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('--train',required=True)
    ap.add_argument('--input',required=True)
    ap.add_argument('--out',required=True)
    args=ap.parse_args()
    maj,count=make_predictions(args.train,args.input,args.out)
    print(f'Majority label from training: {maj}; wrote {count} predictions to {args.out}')
