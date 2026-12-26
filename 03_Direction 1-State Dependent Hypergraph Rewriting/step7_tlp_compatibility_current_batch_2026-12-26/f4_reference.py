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

def unpack_q4_vec(blob: bytes, count: int) -> list[int]:
    return [(blob[i >> 2] >> (2 * (i & 3))) & 3 for i in range(count)]

def pack_q4_vec(vals: list[int]) -> bytes:
    out = bytearray((len(vals) + 3) // 4)
    for i, v in enumerate(vals):
        out[i >> 2] |= (v & 3) << (2 * (i & 3))
    return bytes(out)

def load_kat(base: str = ".") -> tuple[list[list[int]], list[int], list[int]]:
    import hashlib
    from pathlib import Path
    p = Path(base)
    Ab = (p / "kat_A_packed.bin").read_bytes()
    xb = (p / "kat_x_packed.bin").read_bytes()
    yb = (p / "kat_y_packed.bin").read_bytes()
    assert hashlib.sha256(Ab).hexdigest() == "d1f62a4013079a20915eedcc64fa97d462e7f3fde9bfe9888aa6c60707fe6076"
    assert hashlib.sha256(xb).hexdigest() == "0060e5105c7aa70cba37e8fa1bbfbaaf555457d077186f5a688f8674f1d893b9"
    assert hashlib.sha256(yb).hexdigest() == "b76d8c3acaf1d3bc909008d6aa9446331ea2a9969f86bed8036cdb359ebf8eb6"
    A_flat = unpack_q4_vec(Ab, N * K)
    A = [A_flat[r * K:(r + 1) * K] for r in range(N)]
    return A, unpack_q4_vec(xb, N), unpack_q4_vec(yb, N)

if __name__=='__main__':
    import hashlib
    from pathlib import Path
    base = Path(__file__).resolve().parent
    A, x0, y1_exp = load_kat(str(base))
    masks = build_masks(A)
    cur_naive = list(x0)
    cur_masked_blob = encode_state(x0)
    checkpoints = {1, 2, 10, 100}
    lines = ["Step 7 multi-round q=4 KAT", f"N={N}", f"K={K}", f"Q={Q}"]
    for t in range(1, 101):
        cur_naive = f_naive(A, cur_naive)
        cur_masked_blob = f_masked(masks, cur_masked_blob)
        cur_masked = decode_state(cur_masked_blob)
        assert cur_naive == cur_masked, f"Mismatch at round T={t}"
        if t == 1:
            assert cur_naive == y1_exp, "Round T=1 mismatch against kat_y_packed.bin"
        if t in checkpoints:
            pb = pack_q4_vec(cur_naive)
            lines.append(f"T={t} sha256={hashlib.sha256(pb).hexdigest()} packed={pb.hex()} sum={sum(cur_naive)}")
    (base / "kat_multi.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("PASS", N, ELL, K, Q, "KAT T=1,2,10,100 verified; wrote kat_multi.txt")
