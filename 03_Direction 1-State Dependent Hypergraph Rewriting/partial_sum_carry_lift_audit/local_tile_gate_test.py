#!/usr/bin/env python3
"""Exhaustive basis-level verification of one partial-sum/carry tile.

This checks the CNOT/Toffoli ANF realization for coefficient bit a in {0,1}.
It is a truth-table check, not a quantum circuit synthesis or cascade embedding.
"""
from __future__ import annotations
import json
from pathlib import Path


def cnot(control: int, target: int) -> int:
    return target ^ control


def toffoli(c1: int, c2: int, target: int) -> int:
    return target ^ (c1 & c2)


def tile_gadget(a: int, s: int, b: int, carry_in: int) -> tuple[int, int, dict]:
    """Compute sum/carry into fresh zero targets, preserving (s,b,carry_in)."""
    if a not in (0, 1):
        raise ValueError("a must be a bit")
    sum_out = 0
    carry_out = 0
    gate_log = []

    # t = a*b. Since a is a public constant bit, the term is b iff a=1.
    sum_out = cnot(s, sum_out)
    gate_log.append("CNOT(s -> sum)")
    if a:
        sum_out = cnot(b, sum_out)
        gate_log.append("CNOT(b -> sum)")
    sum_out = cnot(carry_in, sum_out)
    gate_log.append("CNOT(carry -> sum)")

    # Carry is the ANF of majority(s, t, carry_in).
    if a:
        carry_out = toffoli(s, b, carry_out)
        gate_log.append("Toffoli(s,b -> carry)")
        carry_out = toffoli(s, carry_in, carry_out)
        gate_log.append("Toffoli(s,carry -> carry)")
        carry_out = toffoli(b, carry_in, carry_out)
        gate_log.append("Toffoli(b,carry -> carry)")
    else:
        carry_out = toffoli(s, carry_in, carry_out)
        gate_log.append("Toffoli(s,carry -> carry)")

    t = a & b
    expected_sum = s ^ t ^ carry_in
    expected_carry = (s & t) ^ (s & carry_in) ^ (t & carry_in)
    if (sum_out, carry_out) != (expected_sum, expected_carry):
        raise AssertionError((a, s, b, carry_in, sum_out, carry_out,
                              expected_sum, expected_carry))
    return sum_out, carry_out, {"gate_log": gate_log, "gate_count": len(gate_log)}


def run() -> dict:
    rows = []
    total = 0
    for a in (0, 1):
        gate_counts = set()
        for s in (0, 1):
            for b in (0, 1):
                for c in (0, 1):
                    so, co, meta = tile_gadget(a, s, b, c)
                    gate_counts.add(meta["gate_count"])
                    rows.append({"a": a, "s": s, "b": b, "carry_in": c,
                                 "sum_out": so, "carry_out": co,
                                 "gate_count": meta["gate_count"],
                                 "gate_log": meta["gate_log"]})
                    total += 1
        if a == 0 and gate_counts != {3}:
            raise AssertionError(gate_counts)
        if a == 1 and gate_counts != {6}:
            raise AssertionError(gate_counts)
    return {
        "title": "Exact one-tile partial-sum/carry gate verification",
        "classification": "exhaustive 16-row Boolean truth-table check; not quantum synthesis or cascade theorem applicability",
        "definition": {
            "term_bit": "t = a AND b",
            "sum": "s XOR t XOR carry_in",
            "carry": "(s AND t) XOR (s AND carry_in) XOR (t AND carry_in)"
        },
        "results": {
            "rows_checked": total,
            "failed_rows": 0,
            "gate_count_if_a_zero": 3,
            "gate_count_if_a_one": 6,
            "sum_target_receives_multiple_gates": True,
            "carry_target_receives_multiple_gates_when_a_one": True
        },
        "rows": rows,
        "limitations": [
            "Inputs are classical computational-basis bits; the CNOT/Toffoli sequence is reversible and extends linearly to superpositions, but this script is only a truth-table verifier.",
            "The same sum target is hit by 2 or 3 CNOTs, and the same carry target is hit by 1 or 3 Toffolis.",
            "That repeated-target micro-gadget is not itself one cell of the 2026 MultiC1 cascade theorem.",
            "No exact multidimensional cascade embedding of the complete repeated lattice computation is constructed."
        ]
    }

if __name__ == "__main__":
    result = run()
    out = Path(__file__).with_name("local_tile_gate_results.json")
    out.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"output": str(out), "results": result["results"]}, indent=2))
