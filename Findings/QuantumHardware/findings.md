# Experiment 6 — Physical Quantum Hardware Validation

## Objective and Setup

We tested how much of Grover's ideal amplification survives on a physical processor and whether the measured success rates still support a query advantage under the E4–E5 cost model. We ran the course's hardware cases, $N=4$ and $N=8$, and extended the same design to $N=16$ and $N=32$. [Project specification](../../Documents/Quantum_project.pdf)

All four jobs ran on IBM Quantum's `ibm_kingston` on December 7, 2026, using the Open Plan. Each circuit had one marked item. We tested every marked item separately for each integer iteration count from $0$ through $2k_{\mathrm{opt}}$, where $k_{\mathrm{opt}}$ is the theoretical probability optimum. Each $N$ was submitted as one job, with 1,000 shots per circuit. The four jobs produced 452,000 shots and used 178 QPU seconds out of the 600-second allocation. [Hardware runner](../../hardware.py) · [Configuration](../../config.toml)

We used the gate-based Grover circuits with Qiskit's default layout, optimization level 0, and transpiler seed 42. Transpilation targeted Kingston's gate set and connectivity. The Sampler used its defaults for qubit initialization, classified readout, and the delay between shots. Dynamical decoupling and twirling were disabled by default. [Qiskit transpiler settings](https://quantum.cloud.ibm.com/docs/en/qiskit/set-optimization) · [IBM Sampler options](https://quantum.cloud.ibm.com/docs/en/ibm-quantum-compute/sampler-options)

## Success Probability

For each circuit, we divided the number of times the marked item was returned by the number of shots. For fixed $N$ and $k$, we then averaged the resulting probabilities equally across all marked items. The plots use E3's stratified method for approximate 99% pointwise confidence intervals. Each marked item contributes its own estimate of shot variance. These intervals describe sampling uncertainty at each iteration within this sweep. The peak in the table is the highest observed mean, and its interval describes that particular iteration. [E3 methodology](../E3_Noise/findings.md)

[Figure 1](Figures/hardwareSuccessProbability.pdf) compares Kingston with ideal theory and the three nonzero depolarization levels tested in E3. At the theoretical peak for each $N$, the ideal E1 simulation agreed with theory to within 0.10 percentage points. The ideal theory line therefore gives the ideal reference on this scale. [E1 ideal simulation](../E1_Ideal/analysis.json)

| Search size $N$ | Ideal peak $k$ | Ideal peak probability | Hardware at ideal $k$ | Observed hardware peak $k$ | Hardware peak and pointwise 99% interval |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 4 | 1 | 100.00% | 89.53% | 1 | 89.53% [88.28%, 90.77%] |
| 8 | 2 | 94.53% | 61.19% | 2 | 61.19% [59.78%, 62.59%] |
| 16 | 3 | 96.13% | 12.47% | 2 | 23.39% [22.53%, 24.25%] |
| 32 | 4 | 99.92% | 3.44% | 1 | 7.56% [7.18%, 7.94%] |

For $N=4$, one iteration still produced a large increase in success probability, from 25.70% at $k=0$ to 89.53% at $k=1$. The $N=8$ curve flattened around its peak. One and two iterations gave 60.91% and 61.19%, respectively. The difference of 0.28 percentage points is descriptive because the plotted intervals apply to the individual means.

At $N=16$ and $N=32$, the observed peaks occurred earlier than the ideal ones. At $N=32$, one iteration gave 7.56% against a chance baseline of 3.125%, a gain of 4.43 percentage points. Continuing to the ideal optimum of four iterations reduced the measured rate to 3.44%. All four $k=0$ intervals contained their corresponding chance baseline. [Figure 2](Figures/hardwareSuccessAboveChance.pdf) plots the hardware probabilities minus $1/N$, with a separate vertical scale for each size so the small gains and intervals near chance are visible.

### Comparison With Depolarizing Simulations

E3 reproduces the general loss of amplification as gate noise increases. At $N=8$ and $k=2$, Kingston gave 61.19%, between the 83.74% at $p=0.001$ and the 33.13% at $p=0.01$. At $k=4$, Kingston gave 11.43%, below the 14.64% from the $p=0.01$ curve. The relative positions therefore change across the sweep. E3 supplies controlled reference curves, and these comparisons leave the effective device noise unresolved. [E3 simulation results](../E3_Noise/analysis.json)

The comparison also includes a difference in circuit implementation. At $N=8$ and $k=1$, the Kingston circuits used 76 CZ gates per marked item, compared with 28 in the unrestricted-connectivity circuits used in E3 and E4. At $N=32$, the corresponding counts were 425 and 164. The counts come from the archived hardware circuits and the E4 resource records. More two-qubit operations give errors more opportunities to accumulate, even though both implementations make the same number of calls to the logical oracle. [E4 resource records](../E4_Resources/results.json)

E3 includes gate-level depolarization. Readout errors, thermal relaxation, and crosstalk are potential contributors on Kingston. For example, the saved execution calibration for the physical qubits used at $N=32$ listed readout errors between 0.32% and 1.60%. Those values characterize individual qubits. The success counts combine preparation, gate, and measurement effects, so the contribution of each mechanism remains unresolved in this sweep. [E3 noise model](../E3_Noise/findings.md) · [IBM calibration data guidance](https://quantum.cloud.ibm.com/docs/en/ibm-quantum-compute/monitor-job#retrieve-backend-properties)

## Oracle-Query Costs

Classical sequential search without replacement costs $(N+1)/2$ expected queries for a uniformly distributed marked item. In the hardware-based estimate, each Grover attempt costs $k$ quantum oracle calls and one reliable classical verification call. We assume independent retries with the same marked item. For measured success probability $\hat P_i$ at marked item $i$, the estimated cost is $(k+1)/\hat P_i$. The reciprocal is calculated separately for each marked item before the costs are averaged. We use the lowest estimated cost across the tested $k$ values, with one shared $k$ for all marked items at each $N$. [E4 cost model](../E4_Resources/findings.md)

The query advantage factor is $A_Q=C_C/\overline C_Q$, with $C_C$ the classical cost and $\overline C_Q$ the lowest estimated Grover cost. An interval entirely above 1 favors Grover, an interval entirely below 1 favors classical search, and an interval containing 1 leaves the result inconclusive. To account for selecting the cheapest iteration, we apply Bonferroni-adjusted Clopper–Pearson intervals across all 452 circuit conditions. We propagate the probability bounds through the reciprocal costs and through the minimum across $k$. The resulting 99% simultaneous intervals apply under the binomial shot model for the measured circuits. [E5 interval construction](../E5_BreakEven/findings.md) · [Clopper and Pearson (1934)](https://doi.org/10.1093/biomet/26.4.404) · [NIST on Bonferroni intervals](https://www.itl.nist.gov/div898/handbook/prc/section4/prc473.htm)

| $N$ | Lowest-cost tested $k$ | Estimated Grover queries | Classical queries | $A_Q$ and simultaneous 99% interval | Conclusion |
| ---: | ---: | ---: | ---: | ---: | --- |
| 4 | 1 | 2.235 | 2.5 | 1.118 [1.060, 1.164] | Grover |
| 8 | 1 | 3.287 | 4.5 | 1.369 [1.218, 1.514] | Grover |
| 16 | 1 | 8.904 | 8.5 | 0.955 [0.729, 1.209] | Inconclusive |
| 32 | 1 | 26.778 | 16.5 | 0.616 [0.363, 0.959] | Classical |

One iteration minimized the estimated query cost at every size. For $N=8$, a second iteration barely improved the measured success rate and increased the cost from 3.287 to 4.904 expected queries because every attempt then required a third call. For $N=32$, amplitude amplification raised the measured success rate above chance, yet each one-iteration attempt cost two calls and succeeded only about 7.6% of the time. Even if every marked item had that same success probability, the expected cost would be about 26.5 queries. The observed variation between marked items raised the estimate to 26.778, compared with 16.5 for classical sequential search.

E5 also varies the relative price $\alpha$ of a quantum oracle call in units of a classical call. At $N=4,8,16,32$, the estimated break-even prices were 1.237, 1.738, 0.909, and 0.232, respectively. All four estimates came from $k=1$. For example, at $N=8$ a quantum oracle call could cost about 1.74 times a classical call before the point estimate reached break-even. At $N=32$, even the upper simultaneous confidence bound on this price was 0.914, below equal pricing. These comparisons hold the measured success probabilities fixed as the relative price varies. [Relative oracle cost in E5](../E5_BreakEven/findings.md) · [Full E6 estimates](analysis.json)

## Scope of the Results

The experiment covers one job per search size on one processor. The intervals capture finite-shot uncertainty under the statistical model. Between-job variation, calibration drift, and correlations between shots remain outside that uncertainty calculation. The query comparison assumes reliable classical verification and accounts for hardware errors through their effect on the expected number of attempts. A comparison of execution time would require timing the classical search and accounting for the quantum circuit, measurement, reset, and verification.

## Reproducibility

Run `.venv/bin/python analysis.py E6` from the repository root to regenerate the derived JSON and both figures from the saved hardware counts and E3 analysis. The hardware environment pins are separate from the environment used for analysis. The hardware archive preserves the original `circuits.qpy` and `calibration.json` for each job, including the recorded backend configuration and the transpilation and execution calibration snapshots. The job records below give the circuit order, requested options, timestamps, and IBM job IDs. [Hardware environment](../../Hardware/requirements.txt) · [E3 control results](../E3_Noise/analysis.json) · [E6 derived results](analysis.json)

| $N$ | Tested $k$ | Circuits | Shots | QPU seconds | Saved records |
| ---: | --- | ---: | ---: | ---: | --- |
| 4 | 0–2 | 12 | 12,000 | 5 | [Job](N4/job.json) · [Counts](N4/results.json) |
| 8 | 0–4 | 40 | 40,000 | 13 | [Job](N8/job.json) · [Counts](N8/results.json) |
| 16 | 0–6 | 112 | 112,000 | 38 | [Job](N16/job.json) · [Counts](N16/results.json) |
| 32 | 0–8 | 288 | 288,000 | 122 | [Job](N32/job.json) · [Counts](N32/results.json) |
| **Total** | | **452** | **452,000** | **178** | |
