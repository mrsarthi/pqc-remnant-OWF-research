from __future__ import annotations
import secrets
from typing import List, Tuple

N=320
ELL=2
K=N*ELL
Q=4
MASK64=(1<<64)-1


def pack_bits(bits: list[int]) -> bytes:
    out=bytearray((len(bits)+7)//8)
    for i,b in enumerate(bits):
        out[i>>3] |= (b&1) << (i&7)
    return bytes(out)

def unpack_bits(blob: bytes, n=K) -> list[int]:
    return [(blob[i>>3]>>(i&7))&1 for i in range(n)]

def decode_state(blob: bytes) -> list[int]:
    bits=unpack_bits(blob)
    # bit order: first n bits are LSBs, next n are MSBs
    return [bits[i] | (bits[N+i]<<1) for i in range(N)]

def encode_state(x: list[int]) -> bytes:
    bits=[0]*K
    for i,v in enumerate(x):
        bits[i]=v&1
        bits[N+i]=(v>>1)&1
    return pack_bits(bits)

def sample_A() -> list[list[int]]:
    return [[secrets.randbelow(Q) for _ in range(K)] for _ in range(N)]

def f_naive(A: list[list[int]], x: list[int]) -> list[int]:
    bits=[(v&1) for v in x]+[(v>>1)&1 for v in x]
    y=[]
    for r in range(N):
        s=sum(A[r][j]*bits[j] for j in range(K)) & 3
        y.append((-s)&3)
    return y

def build_masks(A: list[list[int]]) -> list[tuple[list[int],list[int],list[int]]]:
    words=(K+63)//64
    masks=[]
    for r in range(N):
        m=[0,0,0]
        for j,a in enumerate(A[r]):
            if a:
                m[a-1] |= 1<<(j&63) << (64*(0)) if False else 0
        # build cleanly by word
        mm=[[0]*words for _ in range(3)]
        for j,a in enumerate(A[r]):
            if a:
                mm[a-1][j>>6] |= 1<<(j&63)
        masks.append((mm[0],mm[1],mm[2]))
    return masks

def f_masked(masks, blob: bytes) -> bytes:
    bits=unpack_bits(blob)
    words=(K+63)//64
    bw=[0]*words
    for i,b in enumerate(bits):
        if b: bw[i>>6] |= 1<<(i&63)
    y=[0]*N
    for r,(m1,m2,m3) in enumerate(masks):
        s=0
        for w in range(words):
            b=bw[w]
            s += (b&m1[w]).bit_count()
            s += 2*(b&m2[w]).bit_count()
            s += 3*(b&m3[w]).bit_count()
        y[r]=(-s)&3
    return encode_state(y)

if __name__=='__main__':
    A=sample_A(); x=[secrets.randbelow(Q) for _ in range(N)]
    y1=f_naive(A,x)
    masks=build_masks(A)
    xb=encode_state(x)
    y2=decode_state(f_masked(masks,xb))
    assert y1==y2
    print('PASS', N, ELL, K, Q, 'input_bytes=',len(xb))
