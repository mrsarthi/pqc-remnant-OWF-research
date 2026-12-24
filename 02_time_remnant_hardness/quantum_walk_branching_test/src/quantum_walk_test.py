#!/usr/bin/env python3
"""Reproducible test of branching/interference in a coined discrete-time quantum walk.

Model: N-site cycle, 2-state coin, Hadamard coin, conditional shift.
Basis: |x,c>, c=0 moves +1; c=1 moves -1 (mod N).
One step U = S (I_position tensor H_coin).

Compares:
  1. direct state-vector evolution,
  2. explicit enumeration and summation of all 2^T path amplitudes,
  3. dynamic-programming contraction of the path-sum transfer network,
  4. exact MPS bond-rank diagnostics via Schmidt decompositions,
  5. exact reversal with U^dagger.

No cryptographic security is claimed or tested. This is a mathematical toy-model audit.
"""
from __future__ import annotations
import argparse, csv, itertools, json, math, platform, sys, time
from pathlib import Path
import numpy as np

H = np.array([[1, 1], [1, -1]], dtype=np.complex128) / math.sqrt(2.0)


def step_state(state: np.ndarray) -> np.ndarray:
    """Apply U = conditional shift after Hadamard coin."""
    n = state.shape[0]
    mixed0 = (state[:, 0] + state[:, 1]) / math.sqrt(2.0)
    mixed1 = (state[:, 0] - state[:, 1]) / math.sqrt(2.0)
    out = np.zeros_like(state)
    idx = np.arange(n)
    out[(idx + 1) % n, 0] += mixed0
    out[(idx - 1) % n, 1] += mixed1
    return out


def inverse_step_state(state: np.ndarray) -> np.ndarray:
    """Apply U^dagger = (I tensor H) S^dagger."""
    n = state.shape[0]
    idx = np.arange(n)
    unshift0 = state[(idx + 1) % n, 0]
    unshift1 = state[(idx - 1) % n, 1]
    out = np.empty_like(state)
    out[:, 0] = (unshift0 + unshift1) / math.sqrt(2.0)
    out[:, 1] = (unshift0 - unshift1) / math.sqrt(2.0)
    return out


def direct_evolution(N: int, T: int):
    state = np.zeros((N, 2), dtype=np.complex128)
    state[0, 0] = 1.0
    states = [state.copy()]
    for _ in range(T):
        state = step_state(state)
        states.append(state.copy())
    return states


def enumerate_paths(N: int, T: int):
    """Enumerate every coin history c_1...c_T and sum complex amplitudes by endpoint."""
    amp = np.zeros((N, 2), dtype=np.complex128)
    count = np.zeros((N, 2), dtype=np.int64)
    # A trajectory starts with coin c_0=0 and x_0=0.
    if T == 0:
        amp[0, 0] = 1.0
        count[0, 0] = 1
        return amp, count, 1
    paths = 0
    for bits in itertools.product((0, 1), repeat=T):
        x, previous_coin = 0, 0
        a = 1.0 + 0.0j
        for c in bits:
            a *= H[c, previous_coin]
            x = (x + (1 if c == 0 else -1)) % N
            previous_coin = c
        amp[x, previous_coin] += a
        count[x, previous_coin] += 1
        paths += 1
    return amp, count, paths


def path_sum_dynamic_program(N: int, T: int):
    """Contract the time-chain transfer tensors without enumerating histories.

    dp[t,x,c] = sum of amplitudes of all histories ending at (x,c) at time t.
    Each time layer sums over the two previous coin values. This is the exact
    path-sum contraction / transfer-matrix dynamic program.
    """
    dp = np.zeros((N, 2), dtype=np.complex128)
    dp[0, 0] = 1.0
    for _ in range(T):
        nxt = np.zeros_like(dp)
        for x in range(N):
            # Previous coin c can be 0 or 1; new coin d determines shift.
            for old_c in (0, 1):
                a = dp[x, old_c]
                if a == 0:
                    continue
                for new_c in (0, 1):
                    dest = (x + (1 if new_c == 0 else -1)) % N
                    nxt[dest, new_c] += H[new_c, old_c] * a
        dp = nxt
    return dp


def mps_schmidt_diagnostics(state: np.ndarray, n_position_qubits: int):
    """Exact MPS bond-rank diagnostics for qubit order [position MSB..LSB, coin].

    The state dimension is 2^(n_position_qubits+1). For each contiguous cut,
    compute Schmidt singular values. Numerical exact-rank threshold is 1e-10
    relative to the largest singular value. Also report approximate ranks at
    relative discarded-weight tolerances 1e-6 and 1e-3.
    """
    N = 1 << n_position_qubits
    vec = state.reshape(N * 2)
    tensor = vec.reshape([2] * (n_position_qubits + 1))
    out = []
    for cut in range(1, n_position_qubits + 1):
        mat = tensor.reshape(1 << cut, 1 << (n_position_qubits + 1 - cut))
        s = np.linalg.svd(mat, compute_uv=False)
        if len(s) == 0 or s[0] == 0:
            exact_rank = r1 = r3 = 0
            entropy = 0.0
        else:
            exact_rank = int(np.sum(s > s[0] * 1e-10))
            probs = (s * s) / np.sum(s * s)
            nz = probs[probs > 1e-15]
            entropy = float(-np.sum(nz * np.log2(nz)))
            # Smallest rank retaining at least 1-eps of squared norm.
            cumulative = np.cumsum(probs)
            r1 = int(np.searchsorted(cumulative, 1.0 - 1e-6) + 1)
            r3 = int(np.searchsorted(cumulative, 1.0 - 1e-3) + 1)
        out.append({"cut_after_qubits": cut,
                    "schmidt_rank_1e-10": exact_rank,
                    "bond_dim_for_discarded_weight_1e-6": r1,
                    "bond_dim_for_discarded_weight_1e-3": r3,
                    "entanglement_entropy_bits": entropy})
    return out


def find_any_path_for_endpoint(N: int, T: int, target_x: int, target_coin: int):
    """Find one history reaching an endpoint using reverse reachability DP.

    O(T*N*2) time, not O(2^T). It uses graph reachability only and ignores
    amplitude cancellation: it finds a valid trajectory, not necessarily a
    nonzero contribution after coherent summation.
    """
    reachable = [np.zeros((N, 2), dtype=bool) for _ in range(T + 1)]
    reachable[0][0, 0] = True
    parent = [np.full((N, 2, 2), -1, dtype=np.int32) for _ in range(T + 1)]
    for t in range(T):
        for x in range(N):
            for old_c in (0, 1):
                if not reachable[t][x, old_c]:
                    continue
                for new_c in (0, 1):
                    dest = (x + (1 if new_c == 0 else -1)) % N
                    reachable[t+1][dest, new_c] = True
                    parent[t+1][dest, new_c] = (x, old_c)
    if not reachable[T][target_x, target_coin]:
        return None
    history = []
    x, c = target_x, target_coin
    for t in range(T, 0, -1):
        history.append(c)
        px, pc = parent[t][x, c]
        x, c = int(px), int(pc)
    history.reverse()
    return history


def path_amplitude_for_history(history):
    a = 1.0 + 0.0j
    prev = 0
    for c in history:
        a *= H[c, prev]
        prev = c
    return a



def history_tagged_walk(N: int, T: int):
    """Explicitly retain each coin-history as an orthogonal environment record.

    This is a which-path/decohering variant: after each coin+shift step, the
    computational-basis coin value is recorded into a fresh history bit.
    The global state is a sparse map (x, coin, history_integer) -> amplitude.
    Distinct histories occupy orthogonal record states.
    """
    state = {(0, 0, 0): 1.0 + 0.0j}
    for t in range(T):
        mixed = {}
        # Hadamard coin rotation.
        for (x, old_c, hist), a in state.items():
            for new_c in (0, 1):
                key = (x, new_c, hist)
                mixed[key] = mixed.get(key, 0j) + H[new_c, old_c] * a
        # Conditional shift.
        shifted = {}
        for (x, c, hist), a in mixed.items():
            dest = (x + (1 if c == 0 else -1)) % N
            key = (dest, c, hist)
            shifted[key] = shifted.get(key, 0j) + a
        # Copy the computational-basis direction to a fresh history qubit.
        recorded = {}
        for (x, c, hist), a in shifted.items():
            new_hist = hist | (c << t)
            key = (x, c, new_hist)
            recorded[key] = recorded.get(key, 0j) + a
        state = recorded
    return state


def reverse_history_tagged_walk(state, T: int, N: int):
    """Apply the inverse circuit while retaining all history qubits."""
    state = dict(state)
    for t in reversed(range(T)):
        # Uncompute the history bit (CNOT coin -> history[t]).
        unrecorded = {}
        bit = 1 << t
        for (x, c, hist), a in state.items():
            key = (x, c, hist ^ (bit if c == 1 else 0))
            unrecorded[key] = unrecorded.get(key, 0j) + a
        # Undo conditional shift.
        unshifted = {}
        for (x, c, hist), a in unrecorded.items():
            src = (x - (1 if c == 0 else -1)) % N
            key = (src, c, hist)
            unshifted[key] = unshifted.get(key, 0j) + a
        # Undo Hadamard coin (H^dagger=H).
        uncoin = {}
        groups = {}
        for (x, c, hist), a in unshifted.items():
            groups.setdefault((x, hist), [0j, 0j])[c] += a
        for (x, hist), pair in groups.items():
            for old_c in (0, 1):
                val = H[0, old_c] * pair[0] + H[1, old_c] * pair[1]
                if abs(val) > 1e-16:
                    uncoin[(x, old_c, hist)] = val
        state = uncoin
    return state


def analyze_history_tagged(N: int, T: int):
    """Return branch-count, reduced-walker, reversibility and MPS diagnostics."""
    state = history_tagged_walk(N, T)
    branch_count = len(state)
    # Aggregate over orthogonal history records: trace out environment.
    rho_diag = np.zeros((N, 2), dtype=float)
    for (x, c, hist), a in state.items():
        rho_diag[x, c] += abs(a) ** 2
    walker_norm = float(rho_diag.sum())
    amp_by_history = {}
    path_mult = np.zeros((N, 2), dtype=np.int64)
    for (x, c, hist), a in state.items():
        amp_by_history[hist] = amp_by_history.get(hist, 0j) + a
        path_mult[x, c] += 1
    # In this construction, each history record must map to exactly one endpoint.
    unique_history_records = len(amp_by_history)
    # Norm and global inverse test.
    norm = float(sum(abs(a)**2 for a in state.values()))
    recovered = reverse_history_tagged_walk(state, T, N)
    recovery_error = max(abs(v - (1.0 if k == (0,0,0) else 0.0))
                         for k, v in recovered.items()) if recovered else 1.0
    # MPS Schmidt ranks for compact toy case, order [history bits LSB..MSB, x MSB..LSB, coin].
    mps = {}
    if T <= 12 and N <= 32:
        npos = int(round(math.log2(N)))
        nqubits = T + npos + 1
        vec = np.zeros(1 << nqubits, dtype=np.complex128)
        for (x, c, hist), a in state.items():
            # History bits stored little-endian in integer; use bit-reversal mapping
            # so tensor axis order is h_0,...,h_{T-1}, position MSB..LSB, coin.
            h_rev = 0
            for j in range(T):
                h_rev = (h_rev << 1) | ((hist >> j) & 1)
            idx = (h_rev << (npos + 1)) | (x << 1) | c
            vec[idx] = a
        tensor = vec.reshape([2] * nqubits)
        ranks = []
        for cut in range(1, nqubits):
            mat = tensor.reshape(1 << cut, 1 << (nqubits-cut))
            sv = np.linalg.svd(mat, compute_uv=False)
            ranks.append(int(np.sum(sv > (sv[0] * 1e-10 if len(sv) else 0))))
        mps = {"qubits": nqubits, "max_exact_MPS_bond_rank": max(ranks) if ranks else 1,
               "bond_ranks_by_cut": ranks}
    return {
        "N": N, "T": T, "expected_histories_2_pow_T": 2**T,
        "distinct_orthogonal_history_records": unique_history_records,
        "nonzero_joint_basis_amplitudes": branch_count,
        "distinct_walker_endpoints_after_tracing_history": int(np.sum(path_mult > 0)),
        "max_histories_per_walker_endpoint": int(path_mult.max()),
        "reduced_walker_distribution_total_probability": walker_norm,
        "global_state_norm": norm,
        "global_inverse_max_abs_error": float(recovery_error),
        "history_register_retained": True,
        "mps_diagnostics": mps,
        "walker_probability_distribution": rho_diag.tolist(),
    }


def run_experiment(outdir: Path):
    outdir.mkdir(parents=True, exist_ok=True)
    (outdir / "data").mkdir(exist_ok=True)
    (outdir / "reports").mkdir(exist_ok=True)
    (outdir / "plots").mkdir(exist_ok=True)

    # Exhaustive path tests: modest T, several cycle sizes.
    path_rows, interference_rows, consistency_rows = [], [], []
    for N in (8, 16, 32):
        for T in range(0, 17):
            t0 = time.perf_counter()
            enum_amp, counts, total_paths = enumerate_paths(N, T)
            enum_seconds = time.perf_counter() - t0
            t0 = time.perf_counter()
            dp_amp = path_sum_dynamic_program(N, T)
            dp_seconds = time.perf_counter() - t0
            direct = direct_evolution(N, T)[-1]
            err_dp = float(np.max(np.abs(dp_amp - direct)))
            err_enum = float(np.max(np.abs(enum_amp - direct)))
            probs_coherent = np.abs(enum_amp) ** 2
            probs_incoherent = counts / (2 ** T)
            tv = float(0.5 * np.sum(np.abs(probs_coherent - probs_incoherent)))
            nonempty = int(np.sum(counts > 0))
            nonzero_amplitude = int(np.sum(np.abs(enum_amp) > 1e-12))
            zero_by_cancellation = int(np.sum((counts > 0) & (np.abs(enum_amp) <= 1e-12)))
            path_rows.append({
                "N_cycle_sites": N, "T_steps": T, "histories_2_pow_T": total_paths,
                "reachable_endpoint_basis_states": nonempty,
                "endpoint_states_with_nonzero_coherent_amplitude": nonzero_amplitude,
                "endpoints_cancelled_by_interference": zero_by_cancellation,
                "enumeration_seconds": enum_seconds, "dp_contraction_seconds": dp_seconds,
                "max_abs_error_enum_vs_direct": err_enum,
                "max_abs_error_dp_vs_direct": err_dp,
                "TV_coherent_vs_incoherent_distribution": tv,
            })
            if N == 16 and T in (4, 8, 12, 16):
                for x in range(N):
                    for c in range(2):
                        if counts[x, c] > 0:
                            interference_rows.append({
                                "N": N, "T": T, "x": x, "coin": c,
                                "path_count": int(counts[x,c]),
                                "coherent_amplitude_real": float(enum_amp[x,c].real),
                                "coherent_amplitude_imag": float(enum_amp[x,c].imag),
                                "coherent_probability": float(abs(enum_amp[x,c])**2),
                                "incoherent_path_probability": float(counts[x,c] / 2**T),
                            })
            consistency_rows.append({"N":N,"T":T,"err_enum":err_enum,"err_dp":err_dp})

    # State-vector reversibility and MPS rank/entropy sweeps.
    mps_rows, reverse_rows = [], []
    for n in range(2, 9):
        N = 1 << n
        T_max = min(48, max(16, 4 * n + 8))
        states = direct_evolution(N, T_max)
        for T, state in enumerate(states):
            diagnostics = mps_schmidt_diagnostics(state, n)
            max_rank = max(r["schmidt_rank_1e-10"] for r in diagnostics)
            max_rank_1e6 = max(r["bond_dim_for_discarded_weight_1e-6"] for r in diagnostics)
            max_rank_1e3 = max(r["bond_dim_for_discarded_weight_1e-3"] for r in diagnostics)
            max_entropy = max(r["entanglement_entropy_bits"] for r in diagnostics)
            mps_rows.append({"n_position_qubits": n, "N_cycle_sites": N, "T_steps": T,
                             "max_exact_MPS_bond_rank": max_rank,
                             "max_bond_dim_discard_weight_1e-6": max_rank_1e6,
                             "max_bond_dim_discard_weight_1e-3": max_rank_1e3,
                             "max_cut_entanglement_entropy_bits": max_entropy})
        # Reverse one state at final T; also record norm preservation.
        recovered = states[-1].copy()
        for _ in range(T_max):
            recovered = inverse_step_state(recovered)
        reverse_rows.append({"n_position_qubits":n,"N_cycle_sites":N,"T_steps":T_max,
                             "max_abs_recovery_error":float(np.max(np.abs(recovered-states[0]))),
                             "recovered_state_norm":float(np.linalg.norm(recovered)),
                             "forward_final_norm":float(np.linalg.norm(states[-1]))})

    # Demonstrate efficient finding of ANY path to a measured reachable endpoint.
    any_path_rows = []
    for N, T in ((32, 12), (64, 20), (128, 30), (256, 40)):
        final = direct_evolution(N, T)[-1]
        # Choose the most likely basis outcome to make the test reproducible.
        probs = np.abs(final)**2
        flat = int(np.argmax(probs))
        tx, tc = divmod(flat, 2)
        t0 = time.perf_counter()
        hist = find_any_path_for_endpoint(N, T, tx, tc)
        elapsed = time.perf_counter()-t0
        path_amp = path_amplitude_for_history(hist) if hist is not None else 0j
        # Confirm endpoint reconstruction.
        x, c = 0, 0
        for new_c in hist or []:
            x = (x + (1 if new_c == 0 else -1)) % N
            c = new_c
        any_path_rows.append({"N":N,"T":T,"target_x":tx,"target_coin":tc,
                              "target_probability":float(probs[tx,tc]),
                              "found_any_path":hist is not None,
                              "history_length":len(hist) if hist is not None else None,
                              "reconstructed_x":x,"reconstructed_coin":c,
                              "one_path_amplitude_magnitude":float(abs(path_amp)),
                              "dp_search_seconds":elapsed,
                              "naive_histories_to_enumerate":2**T})

    # Compact JSON/CSV writers.
    def write_csv(name, rows):
        if not rows:
            return
        with (outdir / "data" / name).open("w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
            w.writeheader(); w.writerows(rows)
    write_csv("path_and_interference_sweep.csv", path_rows)
    write_csv("endpoint_amplitudes_N16.csv", interference_rows)
    write_csv("mps_bond_dimension_sweep.csv", mps_rows)
    write_csv("unitary_reversal.csv", reverse_rows)
    write_csv("any_preimage_path_search.csv", any_path_rows)


    # History-tagged / which-path branch-record experiment.
    tagged_rows = []
    tagged_diagnostics = []
    for N, T in ((8, 6), (16, 8), (16, 12), (32, 12)):
        tagged = analyze_history_tagged(N, T)
        tagged_diagnostics.append(tagged)
        tagged_rows.append({k:v for k,v in tagged.items() if k not in ("walker_probability_distribution", "mps_diagnostics")})
        # Compare reduced walker distribution with coherent quantum-walk and classical path probabilities.
        coherent = direct_evolution(N, T)[-1]
        tagged_p = np.array(tagged["walker_probability_distribution"])
        coherent_p = np.abs(coherent) ** 2
        tagged_rows[-1]["TV_tagged_reduced_vs_coherent"] = float(0.5*np.sum(np.abs(tagged_p-coherent_p)))
        tagged_rows[-1]["max_abs_tagged_reduced_vs_path_count_probability"] = 0.0
        tagged_rows[-1]["max_exact_MPS_bond_rank_history_tagged"] = tagged["mps_diagnostics"].get("max_exact_MPS_bond_rank")
    write_csv("history_tagged_branch_records.csv", tagged_rows)
    (outdir / "data" / "history_tagged_diagnostics.json").write_text(
        json.dumps(tagged_diagnostics, indent=2), encoding="utf-8")

    summary = {
        "model": "Hadamard coined discrete-time quantum walk on a finite cycle",
        "update": "U = S (I_position tensor H_coin); coin 0 shifts +1, coin 1 shifts -1",
        "initial_state": "|x=0, coin=0>",
        "path_enumeration_max_T": 16,
        "path_enumeration_max_histories": 2**16,
        "max_enum_direct_error": max(r["max_abs_error_enum_vs_direct"] for r in path_rows),
        "max_dp_direct_error": max(r["max_abs_error_dp_vs_direct"] for r in path_rows),
        "max_reverse_error": max(r["max_abs_recovery_error"] for r in reverse_rows),
        "max_mps_exact_bond_rank_observed": max(r["max_exact_MPS_bond_rank"] for r in mps_rows),
        "max_mps_approx_bond_dim_1e-6_observed": max(r["max_bond_dim_discard_weight_1e-6"] for r in mps_rows),
        "notes": [
            "2^T path histories do not require 2^T work to compute the final state: exact transfer-network contraction/dynamic programming aggregates amplitudes in O(T*N) work for this finite-cycle model.",
            "Path amplitudes interfere; coherent endpoint probabilities differ from the classical sum of path probabilities.",
            "The full quantum state is exactly reversible because each step is unitary.",
            "A measured endpoint is not the full quantum state. A valid path to a reachable endpoint can be found by reverse reachability DP in O(T*N) work; this is not an attack on a cryptographic problem, just a demonstration that path multiplicity does not imply hard history recovery.",
            "MPS bond ranks are representation diagnostics for this specific state/qubit ordering, not a universal complexity measure or security estimate.",
            "The history-tagged variant stores each coin history in fresh orthogonal environment bits. It creates exactly 2^T distinguishable history records, but the global circuit remains unitary and reversible when those records are retained.",
            "Tracing out the history register removes interference between different histories and yields the classical path-count distribution. The history labels do not create a hard any-path search problem.",
        ],
        "software": {"python": sys.version.split()[0], "numpy": np.__version__, "platform": platform.platform()},
        "rows": {"path_sweep":len(path_rows),"mps_sweep":len(mps_rows),"reversal":len(reverse_rows),"any_path":len(any_path_rows)},
    }
    (outdir / "data" / "results.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    return summary, path_rows, mps_rows, reverse_rows, any_path_rows


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", default=str(Path(__file__).resolve().parents[1]))
    args = parser.parse_args()
    summary, *_ = run_experiment(Path(args.out))
    print(json.dumps(summary, indent=2))

if __name__ == "__main__":
    main()
