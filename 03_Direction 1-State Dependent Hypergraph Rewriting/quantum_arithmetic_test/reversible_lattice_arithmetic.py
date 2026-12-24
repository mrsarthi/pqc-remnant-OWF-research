#!/usr/bin/env python3
"""Reversible arithmetic-circuit audit for F_A(x)=-A G^{-1}(x) mod 2^ell.

This is a classical simulator for exact reversible CNOT/Toffoli networks. It is
not a quantum-state simulator, fault-tolerant compiler, or security proof.
It constructs clean out-of-place modular adders (ripple and reversible prefix
carry-lookahead), assembles a full one-step F_A oracle from controlled constant
terms, checks every basis input in small instances, and estimates resource
scaling when the same clean one-step oracle is iterated.

The carry-lookahead implementation is a reversible Brent-Kung/Blelloch-style
prefix network with explicit fanout copies. It is an independently written
transparent prefix adder, not a reproduction of the DKRS circuit.
"""
from __future__ import annotations
import argparse, json, math, random
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable

@dataclass(frozen=True)
class Gate:
    kind: str                 # 'CNOT' or 'TOFFOLI'
    controls: tuple[int, ...]
    target: int

class Circuit:
    def __init__(self):
        self.gates: list[Gate] = []
        self.qubit_labels: list[str] = []
    def reg(self, name: str, count: int) -> list[int]:
        out=[]
        for i in range(count):
            out.append(len(self.qubit_labels))
            self.qubit_labels.append(f"{name}[{i}]")
        return out
    def cnot(self, c: int, t: int): self.gates.append(Gate('CNOT',(c,),t))
    def tof(self, a: int, b: int, t: int): self.gates.append(Gate('TOFFOLI',(a,b),t))
    def extend(self, gates: Iterable[Gate]): self.gates.extend(gates)
    def reverse(self, gates: Iterable[Gate]): self.gates.extend(reversed(list(gates)))
    def copy(self):
        c=Circuit(); c.gates=list(self.gates); c.qubit_labels=list(self.qubit_labels); return c

def apply_gates(bits: list[int], gates: Iterable[Gate]) -> None:
    for g in gates:
        if g.kind == 'X':
            bits[g.target] ^= 1
        elif g.kind == 'CNOT':
            if bits[g.controls[0]]: bits[g.target] ^= 1
        else:
            if bits[g.controls[0]] and bits[g.controls[1]]: bits[g.target] ^= 1

def schedule(gates: list[Gate]) -> dict:
    """ASAP layer schedule with strict no-shared-wire layers."""
    last: dict[int,int] = {}
    depth=0; per_layer={}
    for g in gates:
        wires=(*g.controls,g.target)
        layer=1+max((last.get(w,0) for w in wires), default=0)
        for w in wires: last[w]=layer
        depth=max(depth,layer)
        per_layer[layer]=per_layer.get(layer,0)+1
    return {'depth':depth,'max_gates_in_layer':max(per_layer.values(),default=0),
            'layer_gate_counts':per_layer}

def gate_stats(c: Circuit) -> dict:
    s=schedule(c.gates)
    return {'qubits':len(c.qubit_labels),'gates':len(c.gates),
            'X':sum(g.kind=='X' for g in c.gates),
            'CNOT':sum(g.kind=='CNOT' for g in c.gates),
            'Toffoli':sum(g.kind=='TOFFOLI' for g in c.gates),
            'depth_disjoint_gate_layers':s['depth'],
            'max_gates_in_layer':s['max_gates_in_layer']}

def clean_adder(c: Circuit, a: list[int], b: list[int], out: list[int], kind: str) -> None:
    """Append |a>|b>|0> -> |a>|b>|a+b mod 2^ell>, clean ancillas."""
    ell=len(a)
    if len(b)!=ell or len(out)!=ell: raise ValueError('register length mismatch')
    p=c.reg(f'{kind}.p',ell)
    g=c.reg(f'{kind}.g',ell)
    work=[]
    base=[]
    for i in range(ell):
        base.append(Gate('CNOT',(a[i],),p[i]))
        base.append(Gate('CNOT',(b[i],),p[i]))
        base.append(Gate('TOFFOLI',(a[i],b[i]),g[i]))
    c.extend(base)
    prefix=[]
    if kind=='ripple':
        carries=[None]+c.reg('ripple.carry',max(0,ell-1))
        for i in range(ell-1):
            if i==0:
                prefix.append(Gate('CNOT',(g[i],),carries[i+1]))
            else:
                prefix.append(Gate('CNOT',(g[i],),carries[i+1]))
                prefix.append(Gate('TOFFOLI',(p[i],carries[i]),carries[i+1]))
        c.extend(prefix)
        for i in range(ell):
            c.cnot(p[i],out[i])
            if i>0: c.cnot(carries[i],out[i])
        c.reverse(prefix)
    elif kind=='cla':
        # Reversible Brent-Kung/Blelloch-style prefix scan.  The associative
        # generate/propagate pair is (P,G), with
        # combine(high,low) = (P_high & P_low,
        #                     G_high XOR (P_high & G_low)).
        # Pad to a power of two with the identity (P=1,G=0).
        scan_gates=[]
        size=1
        while size<ell: size*=2
        pairs=[(p[i],g[i]) for i in range(ell)]
        for i in range(ell,size):
            pd=c.reg(f'cla.padP{i}',1)[0]
            gd=c.reg(f'cla.padG{i}',1)[0]
            scan_gates.append(Gate('X',(),pd))
            pairs.append((pd,gd))
        use_count={}
        def port(wire: int) -> int:
            count=use_count.get(wire,0)
            use_count[wire]=count+1
            if count==0: return wire
            cp=c.reg('cla.fanout',1)[0]
            scan_gates.append(Gate('CNOT',(wire,),cp))
            return cp
        def combine(high: tuple[int,int], low: tuple[int,int], tag: str) -> tuple[int,int]:
            # Allocate one-bit outputs, computed cleanly from the two input pairs.
            po=c.reg(f'cla.{tag}.P',1)[0]
            go=c.reg(f'cla.{tag}.G',1)[0]
            hp_p=port(high[0]); lp_p=port(low[0])
            hp_g=port(high[0]); gl_g=port(low[1]); gh_g=port(high[1])
            scan_gates.append(Gate('CNOT',(gh_g,),go))
            scan_gates.append(Gate('TOFFOLI',(hp_g,gl_g),go))
            scan_gates.append(Gate('TOFFOLI',(hp_p,lp_p),po))
            return (po,go)
        # Upsweep: compute complete aggregates at right endpoints.
        d=1; level=0
        while d<size:
            for end_idx in range(2*d-1,size,2*d):
                pairs[end_idx]=combine(pairs[end_idx],pairs[end_idx-d],f'up{level}_{end_idx}')
            d*=2; level+=1
        # Downsweep: convert selected aggregates into all inclusive prefixes.
        d=size//4; level=0
        while d>=1:
            for end_idx in range(3*d-1,size,2*d):
                pairs[end_idx]=combine(pairs[end_idx],pairs[end_idx-d],f'down{level}_{end_idx}')
            d//=2; level+=1
        c.extend(scan_gates)
        # pairs[i][1] is carry into bit i+1; output addition modulo 2^ell.
        for i in range(ell):
            c.cnot(p[i],out[i])
            if i>0: c.cnot(pairs[i-1][1],out[i])
        c.reverse(scan_gates)
    else: raise ValueError('adder kind must be ripple or cla')
    c.reverse(base)

def bits_of_int(v: int, width: int) -> list[int]: return [(v>>i)&1 for i in range(width)]
def int_of_bits(v: list[int]) -> int: return sum(bit<<i for i,bit in enumerate(v))

def append_f_oracle(c: Circuit, A: list[list[int]], n: int, ell: int,
                    input_reg: list[int], output_reg: list[int], kind: str) -> dict:
    """Append clean oracle |x>|0> -> |x>|F_A(x)>; return resource metadata.
    A has shape n x (n*ell); G^-1 is little-endian coordinate-wise.
    """
    q=1<<ell; m=n*ell; k=m
    if len(input_reg)!=k or len(output_reg)!=k: raise ValueError('state width mismatch')
    if len(A)!=n or any(len(row)!=m for row in A): raise ValueError('A shape mismatch')
    # F_A is sum of one-bit-controlled constant vectors; negate coefficients mod q.
    coeff=[ [(-A[i][j])%q for j in range(m)] for i in range(n) ]
    demands=[sum(coeff[i][j].bit_count() for i in range(n)) for j in range(m)]
    fanout_gates=[]; copy_pool=[]
    # Balanced coherent CNOT fanout trees. The CNOT copies are valid on superpositions;
    # they create entanglement and are uncomputed after the arithmetic.
    for j,demand in enumerate(demands):
        if demand==0:
            copy_pool.append([]); continue
        nodes=[input_reg[j]]; frontier=[input_reg[j]]
        while len(nodes)<demand:
            nxt=[]
            for parent in frontier:
                for _ in range(2):
                    if len(nodes)>=demand: break
                    child=c.reg(f'fanout.input{j}',1)[0]
                    fanout_gates.append(Gate('CNOT',(parent,),child))
                    nodes.append(child); nxt.append(child)
                if len(nodes)>=demand: break
            frontier=nxt
            if not frontier and len(nodes)<demand: raise RuntimeError('fanout construction failed')
        copy_pool.append(nodes[:demand])
    c.extend(fanout_gates)
    fan_idx=[0]*m
    prep=[]; adder_groups=[]; roots=[]
    for row in range(n):
        row_prep_start=len(prep)
        terms=[c.reg(f'row{row}.term{j}',ell) for j in range(m)]
        for j in range(m):
            co=coeff[row][j]
            for r in range(ell):
                if (co>>r)&1:
                    src=copy_pool[j][fan_idx[j]]; fan_idx[j]+=1
                    prep.append(Gate('CNOT',(src,),terms[j][r]))
        c.extend(prep[row_prep_start:])
        current=terms
        row_adders=[]
        level=0
        while len(current)>1:
            nxt=[]
            for pair in range(0,len(current),2):
                if pair+1==len(current):
                    nxt.append(current[pair]); continue
                out=c.reg(f'row{row}.sumL{level}',ell)
                before=len(c.gates)
                clean_adder(c,current[pair],current[pair+1],out,kind)
                row_adders.append((before,len(c.gates)))
                nxt.append(out)
            current=nxt; level+=1
        roots.append(current[0])
        adder_groups.append(row_adders)
    # Copy each row root into the output register.
    for row,root in enumerate(roots):
        for r in range(ell): c.cnot(root[r],output_reg[row*ell+r])
    # Reverse all arithmetic and term-preparation work, keeping output intact.
    # Determine gate suffix from after fanout to before output-copy operations.
    # Output copy gates are the final n*ell gates; remove them from the reversible compute region.
    output_copy_count=n*ell
    compute_region=c.gates[len(fanout_gates):-output_copy_count]
    c.reverse(compute_region)
    c.reverse(fanout_gates)
    return {'terms_per_output_coordinate':m,'output_coordinates':n,
            'fanout_copies':sum(max(0,d-1) for d in demands),
            'demand_counts_per_input_bit':demands,
            'adder_count':sum(len(v) for v in adder_groups),
            'tree_levels':math.ceil(math.log2(m)) if m>1 else 0}

def f_value(x: list[int], A: list[list[int]], n: int, ell: int) -> list[int]:
    q=1<<ell; bits=[]
    for v in x:
        bits.extend(bits_of_int(v,ell))
    return [(-sum(A[i][j]*bits[j] for j in range(n*ell)))%q for i in range(n)]

def verify_adder(kind: str, max_ell: int=32, exhaustive_limit: int=8, random_pairs: int=1000, seed: int=20261224) -> list[dict]:
    out=[]
    for ell in range(2,max_ell+1):
        c=Circuit(); a=c.reg('a',ell); b=c.reg('b',ell); s=c.reg('s',ell)
        clean_adder(c,a,b,s,kind)
        checked=0
        if ell<=exhaustive_limit:
            pairs=((av,bv) for av in range(1<<ell) for bv in range(1<<ell))
            method='exhaustive'
        else:
            rr=random.Random(seed+ell+(0 if kind=='ripple' else 1000))
            pairs=((rr.randrange(1<<ell),rr.randrange(1<<ell)) for _ in range(random_pairs))
            method='random'
        for av,bv in pairs:
                state=[0]*len(c.qubit_labels)
                for i,v in enumerate(bits_of_int(av,ell)): state[a[i]]=v
                for i,v in enumerate(bits_of_int(bv,ell)): state[b[i]]=v
                apply_gates(state,c.gates)
                got=int_of_bits([state[z] for z in s])
                expected=(av+bv)%(1<<ell)
                scratch=[state[q] for q in range(len(state)) if q not in a+b+s]
                if got!=expected or any(scratch):
                    raise AssertionError(f'{kind} adder failed ell={ell}, a={av}, b={bv}, got={got}, expected={expected}, dirty={sum(scratch)}')
                checked+=1
        out.append({'ell':ell,'pairs_checked':checked,'verification_method':method,**gate_stats(c)})
    return out

def verify_f(kind: str, n: int, ell: int, instances: int, seed: int, exhaustive_width_limit: int=12, random_samples: int=128) -> list[dict]:
    rng=random.Random(seed); results=[]; q=1<<ell; k=n*ell; m=k
    for inst in range(instances):
        A=[[rng.randrange(q) for _ in range(m)] for _ in range(n)]
        c=Circuit(); xreg=c.reg('x',k); yreg=c.reg('y',k)
        build=append_f_oracle(c,A,n,ell,xreg,yreg,kind)
        tested=0
        if k<=exhaustive_width_limit:
            input_values=range(1<<k); method='exhaustive'
        else:
            rr=random.Random(seed+inst+777)
            input_values=[rr.randrange(1<<k) for _ in range(random_samples)]; method='random'
        for state_index in input_values:
            xv=bits_of_int(state_index,k)
            state=[0]*len(c.qubit_labels)
            for i,v in enumerate(xv): state[xreg[i]]=v
            apply_gates(state,c.gates)
            got=[int_of_bits([state[yreg[row*ell+r]] for r in range(ell)]) for row in range(n)]
            xcoord=[int_of_bits(xv[row*ell:(row+1)*ell]) for row in range(n)]
            expected=f_value(xcoord,A,n,ell)
            if got!=expected:
                raise AssertionError(f'{kind} F oracle failed {kind} n={n} ell={ell} instance={inst} x={xcoord} got={got} expected={expected}')
            dirty=[state[z] for z in range(len(state)) if z not in xreg+yreg]
            if any(dirty): raise AssertionError(f'{kind} F oracle left dirty scratch on instance={inst}, x={xcoord}')
            tested+=1
        results.append({'instance':inst,'A':A,'inputs_checked':tested,'verification_method':method,
                        'F_metadata':build,**gate_stats(c)})
    return results

def cascade_scaling(one_step_stats: dict, n:int, ell:int, T_values:list[int]) -> list[dict]:
    k=n*ell; s=one_step_stats
    out=[]
    # Arithmetic scratch returns clean after every one-step oracle and can be reused.
    # The x_t registers cannot generally be erased because F_A is not guaranteed injective.
    for T in T_values:
        out.append({'T':T,'upper_bound_serial_depth':T*s['depth_disjoint_gate_layers'],
                    'gate_count':T*s['gates'],
                    'live_state_qubits':k*(T+1),
                    'reusable_arithmetic_workspace_qubits':s['qubits']-2*k,
                    'total_qubits_with_workspace_reused':k*(T+1)+(s['qubits']-2*k),
                    'depth_per_iteration':s['depth_disjoint_gate_layers']})
    return out

def main():
    p=argparse.ArgumentParser()
    p.add_argument('--out',default='quantum_arithmetic_results.json')
    p.add_argument('--seed',type=int,default=20261224)
    p.add_argument('--n',type=int,default=2)
    p.add_argument('--ell',type=int,default=2)
    p.add_argument('--instances',type=int,default=2)
    p.add_argument('--f-exhaustive-width-limit',type=int,default=12)
    p.add_argument('--f-random-samples',type=int,default=128)
    p.add_argument('--max-adder-ell',type=int,default=32)
    p.add_argument('--adder-exhaustive-limit',type=int,default=8)
    p.add_argument('--adder-random-pairs',type=int,default=1000)
    args=p.parse_args()
    result={'title':'Reversible arithmetic circuit test for exact-binary lattice iteration',
      'classification':'gate-level CNOT/Toffoli basis-state simulator; exact for tested basis inputs; not full quantum-state simulation or quantum security proof',
      'definition':'F_A(x) = -A G^{-1}(x) mod q; q=2^ell; A in Z_q^(n x n*ell); state bits are little-endian',
      'adder_validation':{},'full_F_oracle_validation':{},'iterated_resource_projection':{},
      '2D_cascade_assessment':{
       'paper_structure':'2026 2D theorem requires a specific n-by-c grid cascade of multi-controlled single-qubit gates, with local predecessor structure; theorem gives O(n log c) MultiC1 depth (or corresponding stated models).',
       'arithmetic_circuit_observation':'Our full F oracle is assembled from vector modular dot products, with carry networks and tree reductions. A single row is not itself an n-by-c 2D cascade. Across iterations, every next-state bit can depend on all previous-state bits; this is dense row-to-row dependence, not the local two-predecessor grid required by the theorem.',
       'decision':'No valid embedding into the paper’s 2D-cascade class was constructed. The theorem cannot be applied by simply relabeling the arithmetic-circuit wires.'}}
    for kind in ('ripple','cla'):
        result['adder_validation'][kind]=verify_adder(kind,args.max_adder_ell,args.adder_exhaustive_limit,args.adder_random_pairs,args.seed)
        fr=verify_f(kind,args.n,args.ell,args.instances,args.seed,args.f_exhaustive_width_limit,args.f_random_samples)
        result['full_F_oracle_validation'][kind]=fr
        result['iterated_resource_projection'][kind]=cascade_scaling(fr[0],args.n,args.ell,[1,2,4,8,16])
    result['limitations']=[
      'The carry-lookahead adder is an explicit reversible prefix-scan design, not a reproduced or optimized implementation of the DKRS QCLA paper.',
      'The simulator verifies computational-basis truth tables, not arbitrary quantum amplitudes; CNOT and Toffoli circuits are classical reversible permutations, so basis verification plus gate reversibility validates the Boolean mapping but not fault-tolerant compilation costs.',
      'Gate depth uses a conservative greedy ASAP schedule with a strict no-shared-wire layer rule; it is an upper bound for this given gate order, not an optimal schedule.',
      'The full F circuit uses a pairwise sum tree and coherent CNOT fanout. Parameters are deliberately tiny because exhaustive verification is exponential in state width.',
      'Iterated depth is projected as T times the clean one-step oracle depth. This establishes an upper-bound construction, not a lower bound; no faster circuit has been ruled out.',
      'Arithmetic workspace can be reused after each clean oracle, but the previous state registers are retained. A generic non-injective F_A cannot simply be applied in-place as a unitary.'
    ]
    Path(args.out).write_text(json.dumps(result,indent=2))
    print(json.dumps({k:v for k,v in result.items() if k!='full_F_oracle_validation'},indent=2))
    print('FULL F ORACLE STATS:')
    for kind, rows in result['full_F_oracle_validation'].items():
        print(kind, [{k:v for k,v in row.items() if k!='A' and k!='F_metadata'} for row in rows])
if __name__=='__main__': main()
