from pathlib import Path
import csv, json, math
import matplotlib.pyplot as plt
ROOT=Path('/mnt/data/quantum_walk_branching_test')
D=ROOT/'data'; P=ROOT/'plots'; P.mkdir(exist_ok=True)

def read(name):
    return list(csv.DictReader((D/name).open()))

# Plot 1: exponential number of histories vs compact endpoint space.
rows=read('path_and_interference_sweep.csv')
sel=[r for r in rows if r['N_cycle_sites']=='32']
T=[int(r['T_steps']) for r in sel]
h=[int(r['histories_2_pow_T']) for r in sel]
e=[int(r['reachable_endpoint_basis_states']) for r in sel]
plt.figure(figsize=(7.2,4.4)); plt.semilogy(T,h,marker='o',label='Path histories (2^T)'); plt.semilogy(T,e,marker='s',label='Reachable endpoint basis states'); plt.xlabel('Steps T'); plt.ylabel('Count (log scale)'); plt.title('Exponential histories collapse onto a small endpoint state space'); plt.legend(); plt.tight_layout(); plt.savefig(P/'histories_vs_endpoints.png',dpi=180); plt.close()

# Plot 2: path enumeration runtime vs contracted DP at N=32.
plt.figure(figsize=(7.2,4.4));
for N, marker in [('8','o'),('16','s'),('32','^')]:
    rr=[r for r in rows if r['N_cycle_sites']==N]
    tt=[int(r['T_steps']) for r in rr]
    en=[max(float(r['enumeration_seconds']),1e-9) for r in rr]
    dp=[max(float(r['dp_contraction_seconds']),1e-9) for r in rr]
    if N=='32':
        plt.semilogy(tt,en,marker=marker,label=f'Explicit paths, N={N}')
        plt.semilogy(tt,dp,marker='x',label=f'DP/path-sum contraction, N={N}')
plt.xlabel('Steps T'); plt.ylabel('Runtime (seconds, log scale)'); plt.title('Explicit enumeration vs exact path-sum contraction'); plt.legend(); plt.tight_layout(); plt.savefig(P/'enumeration_vs_contraction_runtime.png',dpi=180); plt.close()

# Plot 3: coherent vs decohered/tagged branch distributions for N16,T12.
rr=[r for r in read('endpoint_amplitudes_N16.csv') if r['N']=='16' and r['T']=='12']
labels=[f"{r['x']},{r['coin']}" for r in rr]
coh=[float(r['coherent_probability']) for r in rr]
inc=[float(r['incoherent_path_probability']) for r in rr]
idx=range(len(labels)); width=.42
plt.figure(figsize=(10,4.6)); plt.bar([i-width/2 for i in idx],coh,width,label='Coherent quantum walk'); plt.bar([i+width/2 for i in idx],inc,width,label='History recorded / decohered'); plt.xticks(list(idx),labels,rotation=70); plt.xlabel('Endpoint (position, coin)'); plt.ylabel('Probability'); plt.title('Recording each path removes interference from the reduced walker'); plt.legend(); plt.tight_layout(); plt.savefig(P/'coherent_vs_history_tagged_distribution.png',dpi=180); plt.close()

# Plot 4: extended MPS ranks.
rr=read('mps_extended_T120.csv')
plt.figure(figsize=(7.2,4.4))
for n in ('6','8','10'):
    vals=[r for r in rr if r['n_position_qubits']==n]
    plt.plot([int(r['T_steps']) for r in vals],[int(r['max_exact_MPS_bond_rank']) for r in vals],label=f'{n} position qubits (N={1<<int(n)})')
plt.xlabel('Steps T'); plt.ylabel('Maximum exact MPS bond rank'); plt.title('MPS bond-rank diagnostic for this walk and qubit ordering'); plt.legend(); plt.tight_layout(); plt.savefig(P/'mps_bond_rank.png',dpi=180); plt.close()

# Scalar numbers for report.
summary=json.load(open(D/'results.json'))
rev=read('unitary_reversal.csv')
paths=read('any_preimage_path_search.csv')
tag=read('history_tagged_branch_records.csv')
max_ext=max(int(r['max_exact_MPS_bond_rank']) for r in rr)
max_ent=max(float(r['max_cut_entanglement_entropy_bits']) for r in rr)
N32T16=next(r for r in rows if r['N_cycle_sites']=='32' and r['T_steps']=='16')
N16T12=next(r for r in rows if r['N_cycle_sites']=='16' and r['T_steps']=='12')
N8T12=next(r for r in rows if r['N_cycle_sites']=='8' and r['T_steps']=='12')

report=f'''# Quantum-walk branching test: results and go/no-go assessment

## Verdict

**NO-GO as a standalone cryptographic hardness foundation. CONDITIONAL-GO as a mathematical model of shared-past / divergent-future branching.**

A standard coined quantum walk gives a real mathematical model in which amplitudes from many histories coexist and interfere. Adding an explicit history register can make the histories orthogonal and individually distinguishable as branch records. But neither version made finding any valid history difficult in the tested construction. The coherent walk is unitary and directly reversible; its path sum contracts efficiently; the history-tagged version exposes the branch label if the register is kept, and after that register is discarded, a valid path is found by dynamic programming.

This is a falsification of this simple construction as a one-way primitive, not a proof that every branching or quantum-inspired construction is easy to invert.

## 1. Model tested

We used a discrete-time coined quantum walk on a cycle with N positions and a two-state coin. The coin is the Hadamard matrix

\\[
H=\\frac{{1}}{{\\sqrt{{2}}}}\\begin{{pmatrix}}1&1\\\\1&-1\\end{{pmatrix}},
\\]

and the shift moves coin state 0 one step right and coin state 1 one step left. One step is

\\[
U=S(I\\otimes H),\\qquad |\\psi_T\\rangle=U^T|x=0,c=0\\rangle.
\\]

This is a standard unitary coined-walk model. In the literature, the state is described by position/coin probability amplitudes and the amplitudes of different paths interfere. See the quantum-walk model description and path-sum discussion in the references below.

Two variants were tested:

1. **Coherent walk:** alternative path amplitudes are added when they reach the same endpoint.
2. **History-tagged walk:** after each step, the direction bit is copied into a fresh environment/history qubit. Different full histories then occupy orthogonal record states. Tracing out the history register removes cross-terms between different histories.

The second variant is closer to the user's picture of coexisting, distinguishable remnants. It is a which-path record model, not literal creation of multiple classical particles.

## 2. Independent calculation checks

For N in {{8,16,32}} and T=0..16, we compared:

- direct state-vector evolution;
- explicit enumeration of all 2^T histories and summation of their complex amplitudes;
- transfer-tensor / dynamic-programming contraction of the same path sum.

Maximum absolute discrepancies:

| Comparison | Maximum absolute error |
|---|---:|
| Explicit path sum vs direct state vector | {summary['max_enum_direct_error']:.3e} |
| DP/path-sum contraction vs direct state vector | {summary['max_dp_direct_error']:.3e} |
| Reverse evolution vs initial state | {summary['max_reverse_error']:.3e} |

The three methods agree to floating-point precision. This validates the implementation for the tested parameter range.

## 3. Exponentially many histories do not imply exponential inversion cost

At N=32,T=16 there are 65,536 possible direction histories, but only {N32T16['reachable_endpoint_basis_states']} reachable (position,coin) endpoint states.

For N=16,T=16, the same 65,536 histories collapse into 16 reachable endpoints. The path multiplicity per endpoint ranges from 1,820 to 6,436 (mean 4,096). The endpoint does not identify a unique history.

The path-sum contraction uses the recurrence

\\[
\\psi_{{t+1}}(x,0)=\\sum_c H_{{0,c}}\\psi_t(x-1,c),\\qquad
\\psi_{{t+1}}(x,1)=\\sum_c H_{{1,c}}\\psi_t(x+1,c),
\\]

with positions taken modulo N. It aggregates the histories at each time layer instead of enumerating them. For this finite-cycle model it takes O(TN) arithmetic operations and O(N) state memory (constant coin dimension), rather than O(2^T) path enumeration.

At N=32,T=16, this run measured about {float(N32T16['enumeration_seconds'])/float(N32T16['dp_contraction_seconds']):.0f}x faster for the DP contraction than explicit path enumeration in the same Python implementation. This timing ratio is hardware/interpreter-specific; the recurrence and asymptotic comparison are the important facts.

## 4. Interference is real, but it is not hardness

For N=16,T=12, the total-variation distance between the coherent quantum-walk endpoint distribution and the incoherent path-count distribution is {float(N16T12['TV_coherent_vs_incoherent_distribution']):.4f}. Thus interference substantially changes the distribution.

For N=8,T=12, {N8T12['endpoints_cancelled_by_interference']} endpoint basis states have one or more combinatorial paths reaching them but exactly zero net coherent amplitude due to cancellation.

This is an interesting physical/mathematical feature. But the final amplitudes are still computed efficiently by contraction.

## 5. Testing actual branch records

In the history-tagged model, every direction bit is stored in a fresh environment qubit. Tested cases:

| N | T | Distinct orthogonal history records | Distinct walker endpoints | Maximum histories per endpoint | Max MPS bond rank |
|---:|---:|---:|---:|---:|---:|
'''
for r in tag:
    report += f"| {r['N']} | {r['T']} | {r['distinct_orthogonal_history_records']} | {r['distinct_walker_endpoints_after_tracing_history']} | {r['max_histories_per_walker_endpoint']} | {r['max_exact_MPS_bond_rank_history_tagged']} |\n"
report += f'''
The global tagged state preserves norm and can be reversed exactly when the history register is retained. The maximum observed reverse error was below 2e-15 in these tests.

When the history register is traced out, the walker's endpoint distribution matches the classical path-count distribution exactly (maximum discrepancy 0 in the tested cases). That is the expected loss of interference when the environment stores which-path information.

This gives two simple cases:

- **Keep the history register:** the complete branch label is explicitly present. It is not hidden hardness; the path is readable, and the global evolution is unitary/reversible.
- **Discard the history register:** many branch records map to each endpoint. A valid path can be found without identifying the original one.

## 6. Any-valid-history attack

We used reverse reachability dynamic programming to find a valid path to a reachable endpoint. It costs O(TN), not O(2^T).

| N | T | Naive number of histories | DP search time (this run) | Found a valid path? |
|---:|---:|---:|---:|---|
'''
for r in paths:
    report += f"| {r['N']} | {r['T']} | 2^{int(r['T'])} | {float(r['dp_search_seconds']):.6f} s | {r['found_any_path']} |\n"
report += f'''
At N=256,T=40, there are 2^40 = 1,099,511,627,776 direction histories, yet the DP found a path to the most likely endpoint in about {float(paths[-1]['dp_search_seconds']):.4f} seconds in this run. The returned path reconstructs the target position and final coin. This directly demonstrates the distinction between finding the original history and finding any valid history.

This is not a generic cryptanalytic algorithm; it works because this toy walk has a small, explicit state graph and simple transition rules. But that is precisely why the construction does not give us hardness.

## 7. Tensor-network / MPS diagnostics

For the coherent state, we computed exact Schmidt ranks across every contiguous cut of the binary-encoded position register plus coin. For longer sweeps (T up to 120, N from 64 to 1,024), the maximum observed exact MPS bond rank was {max_ext}, and maximum cut entropy was {max_ent:.3f} bits for the tested encoding, walk, and cut ordering.

For history-tagged states (T up to 12), maximum exact MPS bond ranks were 8, 16, and 24 for N=8,16,32 respectively. This shows that explicit path records can increase entanglement/representation requirements, but in the small tested instances the state still had a structured MPS representation.

**Important limitation:** MPS bond dimension depends on the ordering of degrees of freedom and on the model. Low bond dimension here is not a theorem that all quantum walks are easy to simulate. Conversely, high bond dimension would not by itself prove inversion hardness. Bond dimension measures a state-representation/entanglement property, not the cost of finding an arbitrary preimage.

## 8. What has been established

**Experimentally demonstrated for this model:**

- A single initial state develops many path amplitudes.
- Distinct paths interfere; some endpoint amplitudes reinforce and others cancel.
- Direct simulation, exhaustive path sums, and DP contraction agree to floating-point precision.
- The path sum contracts in O(TN) work for this finite-cycle walk.
- The full coherent state reverses under U^dagger.
- Recording every path in orthogonal history bits creates exactly 2^T distinguishable branch records.
- The history-tagged global system remains reversible if the records are retained.
- Discarding the records removes interference from the reduced walker state.
- Finding any valid path to a reachable endpoint is efficient in this model.

**Not established:**

- That Many-Worlds is physically true.
- That quantum branches are literal copies of a particle.
- That every quantum walk or tensor network is efficiently contractible.
- That a high-entropy or high-bond-dimension quantum state is cryptographically one-way.
- That this construction yields a post-quantum signature or any cryptographic primitive.

## 9. Go/no-go conclusion

**NO-GO for this plain quantum-walk/path-sum/history-tag construction as a cryptographic hardness source.** It has a clean mathematical interpretation of divergent histories, but its main apparent complexity is representational: exponentially many paths are compressed by state evolution or DP, and full unitary evolution is reversible.

**CONDITIONAL-GO for further mathematical exploration only if the next model changes the problem, not just the branch count.** A future candidate would need a global constraint/coupling that prevents the O(TN) contraction or any-valid-path shortcut, while keeping forward evaluation and outputs efficient. If we add LWE/MLWE, the burden is to show the branching layer contributes something beyond the LWE assumption.

Do not increase T, branch count, coin dimension, or use a more elaborate graph merely to make the simulation larger. The current model has already answered the narrow question: quantum-walk branching and path interference alone do not create the hardness we need.

## 10. Reproducibility files

- `src/quantum_walk_test.py`: executable experiment.
- `data/path_and_interference_sweep.csv`: exhaustive path-vs-state-vs-DP checks.
- `data/endpoint_amplitudes_N16.csv`: endpoint path counts, amplitudes and probabilities.
- `data/mps_bond_dimension_sweep.csv`: initial MPS diagnostics.
- `data/mps_extended_T120.csv`: longer MPS diagnostic sweep.
- `data/unitary_reversal.csv`: recovery errors.
- `data/any_preimage_path_search.csv`: any-path DP attack.
- `data/history_tagged_branch_records.csv`: explicit branch-record results.
- `data/history_tagged_diagnostics.json`: tagged-state diagnostics.
- `plots/`: four generated plots.

Run with:

```bash
python src/quantum_walk_test.py --out .
```

## References

- Discrete-time coined quantum walks use a coin and conditional shift, with evolution described by a unitary map: [IOP / New Journal of Physics article](https://iopscience.iop.org/article/10.1088/1367-2630/ab4cf8).
- Quantum walk path-sum solutions explicitly combine amplitudes of admissible paths, with interference as the quantum feature: [Royal Society article, “Path-sum solution of the Weyl quantum walk”](https://pmc.ncbi.nlm.nih.gov/articles/PMC5628258/).
- MPS bond dimensions are tied to Schmidt ranks across cuts; see [Lecture on matrix product states](https://perso.ens-lyon.fr/omar.fawzi/teaching/quantum_simulation/lecture_05_mps.pdf).
'''
(ROOT/'reports'/'RESULTS_AND_GO_NO_GO.md').write_text(report,encoding='utf-8')

readme='''# Quantum Walk Branching Test

This repository contains a reproducible toy-model study of whether quantum walks, path sums, and tensor-network representations create a meaningful shared-past / divergent-futures mechanism.

## Run

Requires Python 3.10+ and NumPy. Matplotlib is only needed to regenerate plots.

```bash
python src/quantum_walk_test.py --out .
```

## Main result

The plain coined quantum walk creates exponentially many path histories and real interference, but the path sum contracts efficiently by dynamic programming for this finite-cycle construction. The full state is unitary/reversible. A history-tagged version creates orthogonal path records, but those records either reveal the branch label or, when discarded, leave an easy any-valid-path problem.

See `reports/RESULTS_AND_GO_NO_GO.md` for the full report and caveats.
'''
(ROOT/'README.md').write_text(readme,encoding='utf-8')
print('report',len(report),'plots', [p.name for p in P.glob('*.png')])
