# Preliminary Investigation

**Date:** 2026-11-13

## Objective

The preliminary investigation aims to establish the theoretical and computational foundations of the research by implementing Grover's algorithm, validating its ideal success probability prediction, and examining the effects of finite-shot measurement uncertainty.

## Methodology

Grover's algorithm was implemented in Qiskit using explicit unitary matrix representations of the oracle and diffusion operators. An auxiliary qubit initialized to the $|-\rangle$ state was used to implement phase inversion through phase kickback.

The simulations were executed using Qiskit Aer without noise.

| Parameter | Value |
| --- | --- |
| Search-space sizes | 4, 8 |
| Marked item for N = 4 | 2 |
| Marked item for N = 8 | 7 |
| Iteration range for N = 4 | 0–3 |
| Iteration range for N = 8 | 0–4 |
| Measurement shots per condition | 1000 |
| Total measurement shots | 9000 |
| Random seed | 42 |
| Confidence level | 95% |
| Confidence interval method | Wilson score interval |

The iteration sweep was determined using the asymptotic approximation of the optimal iteration count.

## Theoretical Predictions

For a search space of size $N$ containing exactly one marked item, the ideal success probability after $k$ Grover iterations is given by

$$
P_{\mathrm{ideal}}(N,k)=\sin^2((2k+1)\theta),
\qquad
\theta=\arcsin\left(\frac{1}{\sqrt{N}}\right).
$$

The first continuous maximum occurs at

$$
k_{\mathrm{continuous}}=\frac{\pi}{4\theta}-\frac{1}{2}.
$$

For sufficiently large search spaces, the optimal iteration count is approximated by

$$
\tilde{k}_{\mathrm{opt}}=\frac{\pi}{4}\sqrt{N}.
$$

The theoretical values are summarized below.

| N | Asymptotic approximation | First continuous maximum | First optimal integer k | Peak success probability |
| ---: | ---: | ---: | ---: | ---: |
| 4 | 1.5708 | 1.0000 | 1 | 100.00% |
| 8 | 2.2214 | 1.6734 | 2 | 94.53% |

The theoretical predictions follow Grover (1996) and Boyer et al. (1998).

## Results

The measured success probability was calculated as the proportion of measurement outcomes corresponding to the marked item. Pointwise 95% Wilson confidence intervals were calculated to characterize finite-shot measurement uncertainty (Wilson, 1927).

### N = 4

| k | Successful shots | Ideal probability | Measured probability | 95% Wilson CI | Deviation (pp) |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 0 | 262 | 25.00% | 26.20% | [23.57%, 29.01%] | +1.20 |
| 1 | 1000 | 100.00% | 100.00% | [99.62%, 100.00%] | 0.00 |
| 2 | 246 | 25.00% | 24.60% | [22.03%, 27.36%] | -0.40 |
| 3 | 252 | 25.00% | 25.20% | [22.61%, 27.98%] | +0.20 |

![Preliminary results for N = 4](Figures/preliminaryResults_N4.png)

One Grover iteration achieved a measured success probability of 100%, matching the theoretical prediction. Subsequent iterations reduced the success probability to its initial theoretical value of 25%.

The theoretical probabilities at k = 2 and k = 3 are identical. Their measured difference is consistent with finite-shot sampling variation.

### N = 8

| k | Successful shots | Ideal probability | Measured probability | 95% Wilson CI | Deviation (pp) |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 0 | 135 | 12.50% | 13.50% | [11.52%, 15.76%] | +1.00 |
| 1 | 777 | 78.12% | 77.70% | [75.02%, 80.17%] | -0.42 |
| 2 | 942 | 94.53% | 94.20% | [92.58%, 95.49%] | -0.33 |
| 3 | 308 | 33.01% | 30.80% | [28.02%, 33.73%] | -2.21 |
| 4 | 6 | 1.22% | 0.60% | [0.28%, 1.30%] | -0.62 |

![Preliminary results for N = 8](Figures/preliminaryResults_N8.png)

Two Grover iterations achieved the highest measured success probability of 94.20%, compared with the theoretical prediction of 94.53%.

Unlike the N = 4 case, the first continuous maximum does not occur at an integer iteration count. Consequently, the best integer iteration count near the first maximum does not achieve unit success probability.

Continuing beyond the optimal iteration count substantially reduced the success probability, reaching 0.60% after four iterations.

## Findings and Interpretation

- All nine theoretical success probabilities fell within their corresponding pointwise 95% Wilson confidence intervals.
- The observed optimal iteration counts matched the theoretical integer optima for both search-space sizes.
- The root mean square deviation from the theoretical probabilities was approximately 0.95 percentage points.
- The largest absolute deviation was approximately 2.21 percentage points, observed for N = 8 at k = 3.
- Success probability exhibited the expected oscillatory behavior rather than increasing monotonically with the iteration count.
- The asymptotic approximation differed noticeably from the first continuous maximum, demonstrating the importance of determining the exact integer optimum for small search spaces.

The reduction in success probability beyond the first optimum is explained by the geometric interpretation of amplitude amplification. Each Grover iteration rotates the quantum state toward the marked-state direction by an angle of $2\theta$. Continuing beyond the first maximum rotates the state away from that direction, reducing the probability of measuring the marked item.

Overall, the observed results are consistent with ideal amplitude amplification theory and finite-shot measurement uncertainty. However, agreement with the pointwise confidence intervals alone does not establish statistical equivalence or constitute an exhaustive validation of the circuit implementation.

## Limitations

- Only two search-space sizes were investigated.
- Only one marked item was evaluated per search-space size.
- Only one measurement shot count was considered.
- Noise, elementary gate decomposition, and implementation costs were not considered.
- Complete raw measurement distributions were not retained.
- The iteration sweep was based on the asymptotic approximation rather than the exact integer optimum.
- Confidence intervals were evaluated individually, without adjustment for multiple comparisons.

## Reproducibility

The preliminary investigation can be reproduced using

```bash
python preliminary.py
```

The original numerical results and figures were reproduced following subsequent modifications to the circuit implementation, confirming backward compatibility.

The successful-shot counts reported above were reconstructed from the recorded measurement frequencies and the known number of shots per condition.

The original 95% confidence level is retained for this investigation, independently of the 99% confidence level adopted for the subsequent formal experiments.

## Conclusion

The preliminary investigation establishes a computational baseline consistent with the theoretical behavior of Grover's algorithm. It provides the foundation for the subsequent investigation of larger search spaces, finite-shot sampling, depolarizing noise, resource accounting, and quantum query advantage.