"""Standalone, dependency-free binary CSS witness checker. Reference implementation."""
from __future__ import annotations
import json
from pathlib import Path

MAX_Q = 450

def _integer(x, name, lo, hi):
    if type(x) is not int or not lo <= x <= hi:
        raise ValueError(f"{name} must be an integer in [{lo}, {hi}]")
    return x

def _support(seq, m, name):
    if not isinstance(seq, list) or len(seq) != 3:
        raise ValueError(f"{name} requires exactly three distinct cyclic terms")
    terms = tuple(_integer(x, name, 0, m-1) for x in seq)
    if len(set(terms)) != 3: raise ValueError(f"{name} has duplicate terms")
    return terms

def _basis(rows):
    pivots = {}
    for row in rows:
        while row:
            bit = row.bit_length()-1
            if bit in pivots: row ^= pivots[bit]
            else:
                pivots[bit] = row
                break
    return pivots

def _reduce(row, pivots):
    for bit, vector in sorted(pivots.items(), reverse=True):
        if (row >> bit) & 1: row ^= vector
    return row

def _css(m, a, b):
    # H_X = [A B], H_Z = [B^T A^T], all rows represented as GF(2) bitsets.
    hx, hz = [0]*m, [0]*m
    for i in range(m):
        for t in a:
            j = (i+t) % m
            hx[i] ^= 1 << j
            hz[j] ^= 1 << (m+i)
        for t in b:
            j = (i+t) % m
            hx[i] ^= 1 << (m+j)
            hz[j] ^= 1 << i
    return hx, hz

def _vector(indices,n):
    if not isinstance(indices,list) or not indices:
        raise ValueError("logical witness must contain at least one index")
    xs=[_integer(i,"witness index",0,n-1) for i in indices]
    if len(set(xs)) != len(xs): raise ValueError("duplicate witness indices")
    return sum(1 << i for i in xs)

def check(fixture):
    if not isinstance(fixture,dict): raise ValueError("fixture must be an object")
    m=_integer(fixture.get("m"),"m",3,MAX_Q)
    a=_support(fixture.get("A"),m,"A")
    b=_support(fixture.get("B"),m,"B")
    hx,hz=_css(m,a,b)
    n=2*m
    commutes=all((x&z).bit_count()%2==0 for x in hx for z in hz)
    if not commutes: raise ValueError("CSS matrices do not commute")
    ex,ez=_basis(hx),_basis(hz)
    k=n-len(ex)-len(ez)
    out={"n":n,"k":k,"rank_hx":len(ex),"rank_hz":len(ez),"commutes":True,
         "witness":None,"distance_upper_bound":None,"distance_lower_bound":None}
    if "expected_k" in fixture:
        expected=_integer(fixture["expected_k"],"expected_k",0,n)
        out["expected_k_matches"] = (k==expected)
    if "witness" in fixture:
        w=fixture["witness"]
        if not isinstance(w,dict) or w.get("type") not in ("X","Z"):
            raise ValueError("witness type must be X or Z")
        v=_vector(w.get("indices"),n)
        synd,stabs=(hz,ex) if w["type"]=="X" else (hx,ez)
        syndrome_zero=all((v&r).bit_count()%2==0 for r in synd)
        outside_stabilizer=bool(_reduce(v,stabs))
        valid = syndrome_zero and outside_stabilizer
        out["witness"]={"type":w["type"],"weight":v.bit_count(),
                        "syndrome_zero":syndrome_zero, "outside_stabilizer":outside_stabilizer,
                        "valid":valid}
        if valid: out["distance_upper_bound"]=v.bit_count()
    return out

def main():
    import argparse
    import sys
    p=argparse.ArgumentParser(description="Check cyclic CSS code dimensions and logical witnesses; not a distance lower-bound solver")
    p.add_argument("fixture",type=Path)
    args=p.parse_args()
    try:
        out=check(json.loads(args.fixture.read_text(encoding="utf-8")))
    except (ValueError, OSError) as exc:
        print(json.dumps({"error":str(exc)}),file=sys.stderr)
        return 2
    print(json.dumps(out,indent=2))
    return 0 if out.get("expected_k_matches",True) and (out["witness"] is None or out["witness"]["valid"]) else 1

if __name__=="__main__":
    raise SystemExit(main())
