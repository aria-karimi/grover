# Experiment 5 — Break-Even Analysis

## Objective

Determine when the tested Grover searches require fewer expected oracle calls than classical sequential search, and how sensitive that advantage is to the relative cost of a quantum oracle call.

## Methodology

For each search size and noise level, we take the lowest estimated Grover query cost across the tested iteration counts. The selected $k$ is used for every marked item at that setting. The query advantage factor $A_Q$ is the classical expected cost divided by this minimum Grover cost. A factor above 1 favors Grover, a factor below 1 favors classical search, and 1 is break-even. Both types of oracle call count as one query in this comparison. [E4 cost model](../E4_Resources/findings.md)

### Sampling Uncertainty

The intervals are simultaneous because we examine several iterations before reporting the cheapest one. If the simulations were repeated with fresh seeds, the interval procedure would cover all 1,808 underlying success probabilities together in at least 99% of repetitions. To achieve this, we calculate an exact Clopper–Pearson interval for each marked-item circuit condition and give it at most $0.01/1808$ probability of missing. The Bonferroni inequality bounds the chance that any interval misses by the sum of these allowances, which is 1%. [Clopper and Pearson (1934)](https://doi.org/10.1093/biomet/26.4.404) · [NIST/SEMATECH, Bonferroni's method](https://www.itl.nist.gov/div898/handbook/prc/section4/prc473.htm)

For each candidate $k$, the upper success-probability bounds give a lower cost bound because higher success means fewer retries. The lower probability bounds give an upper cost bound. We apply the reciprocal within each marked item before averaging, as in E4.

The true cheapest Grover cost lies between the smallest lower bound and the smallest upper bound across the candidate iterations. The cheapest cost has to be at least as large as the lowest lower bound, and the iteration with the lowest upper bound gives a cost it cannot exceed. Dividing the classical cost by these endpoints in reverse order gives the plotted interval for $A_Q$. An interval entirely above or below 1 supports the corresponding search strategy. An interval containing 1 leaves the comparison inconclusive.

## Results

All four search sizes show a query advantage for Grover at $p=0$ and $p=0.001$. At $p=0.01$, the intervals favor classical search for $N=4,16,32$. For $N=8$, the best estimated Grover cost is 4.737 queries versus 4.5 classical queries. The advantage factor is 0.950 with a simultaneous interval of [0.8997, 1.0008], which leaves that comparison inconclusive. Classical search is favored for all four sizes at $p=0.05$.

Figure 1 shows query advantage by search size and tested noise level when one quantum oracle call costs the same as one classical oracle call ($\alpha=1$). [Figure 1](Figures/queryAdvantageByNoise.pdf)

For $N=4,16,32$, the supported comparison changes between the tested levels $p=0.001$ and $p=0.01$. For $N=8$, the first tested level that favors classical search is $p=0.05$. The noise sweep brackets these changes at the resolution of the tested levels.

### Relative Oracle Cost

Let $\alpha$ be the cost of one quantum oracle call in units of a classical oracle call. An attempt then costs $\alpha k+1$, including verification. With $\bar R_k$ expected attempts on average, the total cost is $(\alpha k+1)\bar R_k$. For each $k>0$, equating this with the classical cost $C_C$ gives the break-even price $\alpha=(C_C/\bar R_k-1)/k$. The table shows the highest estimated break-even price among those iterations. At a price below that value, at least one tested iteration has a lower estimated cost than classical search. The $k=0$ strategy uses only verification, so its query cost is independent of $\alpha$.

| Search size $N$ | $p=0$ | $p=0.001$ | $p=0.01$ | $p=0.05$ |
| ---: | ---: | ---: | ---: | ---: |
| 4 | 1.500 | 1.425 | 0.851 | None |
| 8 | 2.515 | 2.285 | 0.900 | None |
| 16 | 3.365 | 2.423 | 0.086 | None |
| 32 | 4.594 | 1.868 | None | None |

For example, at $N=32$ and $p=0.001$, the estimated break-even price is 1.868 classical calls per quantum oracle call, with a simultaneous interval of [1.591, 2.161]. In each setting marked **None**, even the upper bound on the break-even price is negative. Verification alone then costs more than classical sequential search for every tested $k>0$.

## Limitations

The comparison applies to the tested circuits, noise levels, and repeat-until-verified policy. The oracle-price calculation varies the price of a coherent oracle call at the measured success probabilities. A hardware-time comparison would also require timings for preparation, diffusion, measurement, reset, and classical search.

## Reproducibility

Run `python analysis.py E5` from the repository root to regenerate the estimates and figure. [E4 query costs](../E4_Resources/analysis.json) · [E3 measurement counts](../E3_Noise/results.json) · [E5 derived results](analysis.json)
