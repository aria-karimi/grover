# Research Log

This document records research progress, significant findings, methodological decisions, and limitations. Detailed experimental results are maintained in the corresponding directories under `Findings/`.

## 2026-12-04 - Analysis Methodology

### Statistical Analysis

- A 99% confidence level is adopted for the formal investigation to provide more conservative statistical conclusions.
- Wilson score intervals are used for individual success probabilities and aggregated ideal measurements (Wilson, 1927; Brown et al., 2001).
- Stratified variance estimates and normal approximations are used for aggregated noisy success probabilities to account for heterogeneous oracle instances.
- Newcombe's method is used to assess success probability differences between adjacent iterations under ideal conditions (Newcombe, 1998).

### Resource Accounting and Break-Even Analysis

- Classical search is performed sequentially without replacement.
- Quantum search attempts are repeated independently until verified success, with one additional reliable classical oracle query per attempt (Brassard et al., 2002).
- Expected resource costs are calculated independently for each marked item before uniform aggregation.
- Expected oracle queries constitute the primary comparison metric.
- Gate counts and accumulated circuit depth are evaluated as secondary implementation-level resource metrics.
- Break-even analysis includes sensitivity to the relative cost of quantum and classical oracle queries.
- Query advantage is distinguished from physical execution-time advantage.

### Physical Hardware Validation

- An additional investigation using IBM Quantum hardware is planned
  for N = 4 and N = 8, subject to the available QPU usage budget.
- Hardware measurements will be compared against ideal theoretical
  predictions and simulated noise results.

## 2026-12-04 - Exhaustive Marked-Item Evaluation

- Every possible marked item is evaluated independently for each experimental condition, with exactly one marked item per circuit.
- Exhaustive evaluation eliminates dependence on arbitrary marked-item selection and captures variations in noise sensitivity and resource costs.
- Marked items are weighted uniformly when aggregating results, consistent with the classical sequential search baseline.

## 2026-12-04 - Noise Model

- Gate-level depolarizing noise is applied after physical single-qubit gates (X, SX) and two-qubit gates (CZ).
- Virtual Z rotations (RZ) are assumed noiseless (McKay et al., 2017).
- A common depolarization parameter p is used for both single-qubit and two-qubit channels to maintain a controlled single-parameter investigation and avoid arbitrary hardware-specific error ratios.
- Additional noise mechanisms, including readout errors, thermal relaxation, crosstalk, and correlations between separate gate-error events, are excluded to isolate the effects of gate-level depolarization.

## 2026-11-13 - Preliminary Investigation

### Completed Work

- Derived the theoretical success probability of Grover's algorithm.
- Implemented the oracle and diffusion operators using unitary transformations.
- Conducted ideal simulations for N = 4 and N = 8 with 1000 shots.
- Calculated 95% Wilson confidence intervals.
- Presented the preliminary results.

### Findings

- For N = 4, one Grover iteration achieved a measured success probability of 100%, matching the theoretical prediction.
- For N = 8, two iterations achieved a measured success probability of 94.2%, compared with the theoretical prediction of 94.53%.
- All nine theoretical probabilities fell within their corresponding 95% Wilson confidence intervals.
- Continuing iterations beyond the first optimum can reduce the success probability, consistent with amplitude amplification theory.

### Limitations

- Only two search-space sizes were investigated.
- Only one measurement shot count was used.
- Noise and implementation costs were not considered.
- Complete raw measurement counts were not retained.
- The iteration sweep was based on the asymptotic optimum.

## Remaining Work

- [x] Establish the theoretical baseline for all search-space sizes.
- [x] Refine and validate the circuit implementation.
- [x] Define the experimental configuration.
- [x] E1: Ideal search and theoretical validation.
- [x] E2: Finite-shot sampling.
- [x] E3: Noisy search.
- [x] E4: Classical and quantum resource accounting.
- [x] E5: Break-even analysis.
- [ ] Final presentation.
- [ ] Final report.
