from __future__ import annotations
from collections import Counter
from fractions import Fraction
from math import log2
import json, csv
from pathlib import Path
from decimal import Decimal, getcontext

def velocity(label: str, n: int = 12, precision: int = 50):
    if label in {'1','2'}: return Fraction(int(label))
    if label == 'fib':
        a,b=0,1
        for _ in range(n): a,b=b,a+b
        return Fraction(b,a)
    if label in {'1/phi','1/phi^2'}:
        getcontext().prec=precision
        phi=(Decimal(5).sqrt()+1)/2
        return Decimal(1)/phi if label=='1/phi' else Decimal(1)/(phi*phi)
    raise ValueError(label)

def block_counts(seq: str, size: int):
    return len(set(seq[i:i+size] for i in range(len(seq)-size+1))) if len(seq)>=size else 0

def symbolic_metrics(seq: str, max_block: int = 8) -> dict:
    counts=Counter(seq); total=len(seq)
    entropy=-sum((n/total)*log2(n/total) for n in counts.values()) if total else 0
    period=next((p for p in range(1,total+1) if total%p==0 and seq==seq[:p]*(total//p)), None)
    return {'length': total, 'period': period, 'distinct_symbols': len(counts),
            'empirical_entropy_bits': entropy,
            'block_counts': {str(n): block_counts(seq,n) for n in range(1,max_block+1)}}

def write_json(path, data):
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    with open(path,'w',encoding='utf8') as f: json.dump(data,f,indent=2,default=str)

def write_csv(path, rows):
    rows=list(rows)
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    with open(path,'w',newline='',encoding='utf8') as f:
        w=csv.DictWriter(f,fieldnames=rows[0].keys()); w.writeheader(); w.writerows(rows)

