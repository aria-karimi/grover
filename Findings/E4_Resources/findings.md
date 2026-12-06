# Experiment 4 — Classical and Quantum Resource Accounting

## Cost Model

Classical sequential search checks items without replacement until it finds the marked item. With a uniformly distributed marked item, the expected cost is $(N+1)/2$ oracle queries.

A Grover attempt uses $k$ quantum oracle calls and one reliable classical verification call after measurement. Each call counts as one query. The marked item stays fixed, and failed attempts are repeated independently. For marked item $i$ with measured success probability $\hat P_i$, the estimated cost is $(k+1)/\hat P_i$ queries. The costs are then averaged uniformly across marked items. [Boyer et al. (1998), Section 6](https://arxiv.org/html/quant-ph/9605034v1#S6) · [Brassard et al. (2002)](https://arxiv.org/abs/quant-ph/0005055)

At $p>0$, depolarization acts on the physical gates in the transpiled circuit. The circuit design therefore affects the measured success probability and, through the expected number of retries, the expected query cost.

Gate counts and depth describe the full transpiled quantum attempt, including state preparation, oracle, and diffusion up to final measurement. Depth counts sequential layers of gates. For each marked item, we multiply the gate counts and depth by the estimated number of attempts $1/\hat P_i$ before averaging. The qubit count includes the auxiliary qubit. The table groups X and SX as physical single-qubit gates, lists CZ as the two-qubit gate, and reports virtual RZ instructions separately. [McKay et al. (2017)](https://arxiv.org/abs/1612.00858)

## Results

### Expected Queries

The figure compares expected oracle queries per verified result. The table gives the number of Grover iterations per attempt ($k$) that minimizes the estimated query cost in each setting. These are the iteration counts used for the plotted Grover points. [Figure 1. Expected oracle queries at the four tested noise levels](Figures/queryCostsByNoise.pdf)

| Search size $N$ | $p=0$ | $p=0.001$ | $p=0.01$ | $p=0.05$ |
| ---: | ---: | ---: | ---: | ---: |
| 4 | 1 | 1 | 1 | 0 |
| 8 | 1 | 1 | 1 | 0 |
| 16 | 2 | 2 | 1 | 0 |
| 32 | 3 | 2 | 0 | 0 |

Grover's estimated query cost is below the classical baseline at $p=0$ and $p=0.001$ for all four sizes and above it at $p=0.01$ and $p=0.05$. At $p=0.05$, all four sizes select $k=0$. Each attempt then samples a uniform candidate and spends one query to verify it. The expected cost is close to $N$ queries because independent attempts can revisit candidates. Classical sequential search checks each candidate at most once and averages $(N+1)/2$ queries.

### Circuit Resources at $p=0$

The circuit resources below are for the query-minimizing iterations at $p=0$. Gate counts and depth are accumulated over the expected number of attempts.

| $N$ | Query-minimizing $k$ | Qubits | Virtual RZ gates | Physical one-qubit gates (X + SX) | Entangling gates (CZ) | Accumulated depth |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 4 | 1 | 3 | 84.0 | 43.0 | 12.0 | 92.5 |
| 8 | 1 | 4 | 217.6 | 103.7 | 35.8 | 272.7 |
| 16 | 2 | 5 | 1097.6 | 483.9 | 158.4 | 1238.3 |
| 32 | 3 | 6 | 3770.7 | 1635.3 | 549.2 | 2872.7 |

For $N=8,16,32$, the noiseless query-minimizing iteration was one below the theoretical probability optimum. The gain in success probability from the extra iteration was too small to offset the extra query per attempt.

## Reproducibility

Run `python analysis.py E4` from the repository root to regenerate the estimates and figure. [E3 measurement counts](../E3_Noise/results.json) · [E4 circuit resources](results.json) · [Derived costs](analysis.json)
