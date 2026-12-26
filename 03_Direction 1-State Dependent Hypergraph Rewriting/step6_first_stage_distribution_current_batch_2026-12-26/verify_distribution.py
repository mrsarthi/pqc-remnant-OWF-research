from __future__ import annotations

import csv
from collections import Counter, defaultdict
from itertools import combinations, product
from pathlib import Path


BASE = Path(__file__).resolve().parent


def dot(a: tuple[int, ...], b: tuple[int, ...]) -> int:
    return sum(x & y for x, y in zip(a, b)) & 1


def rank(rows: list[tuple[int, ...]], columns: int) -> int:
    matrix = [sum(bit << j for j, bit in enumerate(row)) for row in rows]
    r = 0
    for c in range(columns):
        pivot = next((i for i in range(r, len(matrix)) if (matrix[i] >> c) & 1), None)
        if pivot is None:
            continue
        matrix[r], matrix[pivot] = matrix[pivot], matrix[r]
        for i in range(len(matrix)):
            if i != r and ((matrix[i] >> c) & 1):
                matrix[i] ^= matrix[r]
        r += 1
    return r


def solve(A: list[tuple[int, ...]], y: tuple[int, int]) -> tuple[tuple[int, int, int, int] | None, list[tuple[int, int, int, int]]]:
    solutions = []
    for b in product((0, 1), repeat=4):
        if tuple(dot(row, b) for row in A) == y:
            solutions.append(b)
    if not solutions:
        return None, []

    pivots = []
    aug = [list(row) + [y[i]] for i, row in enumerate(A)]
    r = 0
    for c in range(4):
        pivot = next((i for i in range(r, len(aug)) if aug[i][c]), None)
        if pivot is None:
            continue
        aug[r], aug[pivot] = aug[pivot], aug[r]
        for i in range(len(aug)):
            if i != r and aug[i][c]:
                aug[i] = [x ^ z for x, z in zip(aug[i], aug[r])]
        pivots.append(c)
        r += 1

    basis = []
    for f in (c for c in range(4) if c not in pivots):
        v = [0] * 4
        v[f] = 1
        for i, c in enumerate(pivots):
            v[c] = aug[i][f]
        basis.append(tuple(v))
    return solutions[0], basis


def polynomial_table(a0: tuple[int, ...], a1: tuple[int, ...], b0: tuple[int, int, int, int],
                     V: list[tuple[int, int, int, int]]) -> tuple[int, ...]:
    table = []
    for z in product((0, 1), repeat=2):
        b = tuple(b0[j] ^ sum(V[f][j] * z[f] for f in range(2)) for j in range(4))
        s = sum(a0[j] * b[j] for j in range(4))
        t = sum(a1[j] * b[j] for j in range(4))
        table.append(((s + 2 * t) & 3) >> 1)
    return tuple(table)


def check_exact_n2() -> list[tuple[int, int, int, bool, bool, int, int, int]]:
    full_rank_A0 = []
    vectors = list(product((0, 1), repeat=4))
    for rows in product(vectors, repeat=2):
        if rows[0] == rows[1]:
            continue
        if rank(list(rows), 4) == 2:
            full_rank_A0.append(rows)

    results = []
    for A0 in full_rank_A0:
        for y_int in (1, 2, 3):
            y = ((y_int >> 0) & 1, (y_int >> 1) & 1)
            b0, V = solve(list(A0), y)
            assert b0 is not None
            combined = [tuple(v[j] for v in V) + (b0[j],) for j in range(4)]
            assert rank(combined, 3) == 3

            for row in range(2):
                a0 = A0[row]
                tables = [polynomial_table(a0, a1, b0, V) for a1 in product((0, 1), repeat=4)]

                counts = Counter(tables)
                assert len(counts) == 8
                assert set(counts.values()) == {2}

                shift_ok = True
                for s in product((0, 1), repeat=2):
                    shifted_tables = []
                    for table in tables:
                        shifted = tuple(
                            table[((z0 ^ s[0]) * 2) + (z1 ^ s[1])]
                            for z0, z1 in product((0, 1), repeat=2)
                        )
                        shifted_tables.append(shifted)
                    if Counter(shifted_tables) != counts:
                        shift_ok = False
                        break

                for x1, x2 in combinations(range(4), 2):
                    pairs = Counter(
                        (table[x1], table[x2]) for table in tables
                    )
                    if set(pairs.values()) != {4}:
                        shift_ok = False
                        break

                results.append((y_int, row, 2, True, shift_ok, 8, 2, 2))

    return results


def validate_csv(results: list[tuple[int, int, int, bool, bool, int, int, int]]) -> None:
    grouped = defaultdict(list)
    with (BASE / "exact_n2_distribution_audit.csv").open(newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    assert len(rows) == 1260, f"expected 1260 CSV rows, got {len(rows)}"

    for row in rows:
        key = (int(row["y0_int"]), int(row["row"]))
        grouped[key].append(row)
        assert int(row["d"]) == 2
        assert int(row["rank_[V_b0]"]) == 3
        assert row["shift_invariant"] == "True"
        assert row["two_wise"] == "True"
        assert int(row["unique_polynomials"]) == 8
        assert int(row["min_multiplicity"]) == 2
        assert int(row["max_multiplicity"]) == 2

    assert len(results) == 1260
    for y_int, row_no, d, rank_ok, two_wise_ok, unique, minimum, maximum in results:
        assert d == 2 and rank_ok and two_wise_ok
        assert unique == 8 and minimum == maximum == 2
        assert len(grouped[(y_int, row_no)]) == 210


def validate_polar_rank_screen() -> None:
    with (BASE / "quadratic_polar_rank_screen.csv").open(newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    assert len(rows) == 9
    for row in rows:
        n = int(row["n"])
        d = int(row["d"])
        minimum = int(row["min_rank"])
        maximum = int(row["max_rank"])
        mean = float(row["mean_rank"])
        zero_fraction = float(row["zero_fraction"])
        assert d == n
        assert 0 <= minimum <= maximum <= n
        assert minimum <= mean <= maximum
        assert 0.0 <= zero_fraction <= 1.0


def main() -> None:
    results = check_exact_n2()
    validate_csv(results)
    validate_polar_rank_screen()
    print(
        "PASS: exact n=2 exhaustive distribution check "
        "(210 full-rank A0 matrices x 3 nonzero y0 x 2 rows); "
        "CSV and polar-rank screen validated"
    )


if __name__ == "__main__":
    main()
