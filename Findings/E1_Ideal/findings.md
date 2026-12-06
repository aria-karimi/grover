# Experiment 1 — Ideal Search and Theoretical Validation

## Objective

Compare the measured success probabilities of the noiseless Grover circuits with their theoretical predictions and check whether the measured peak occurs at the predicted iteration count.

## Methodology

The gate-based circuits were simulated in Qiskit Aer without noise for $N=4,8,16,32$. Each circuit had one marked item. Every possible marked item was tested with 10,000 shots at each iteration count from $k=0$ through $2k_{\mathrm{opt}}$. In total, the experiment comprised 452 circuit conditions and 4,520,000 shots.

For each $(N,k)$, the measured success probability was calculated by dividing the total number of marked-item outcomes by the total number of shots. Each marked item contributed the same number of shots, so this gives a uniformly weighted mean. Under the ideal model, all marked items share the same success probability. With independent shots, the pooled count is binomial, and a pointwise 99% Wilson interval was calculated for each pair. [Wilson (1927)](https://www.jstor.org/stable/2276774)

## Results

With $\theta=\arcsin(1/\sqrt{N})$, the theoretical success probability is $\sin^2((2k+1)\theta)$. The first continuous maximum occurs at $\pi/(4\theta)-1/2$. The asymptotic approximation $(\pi/4)\sqrt{N}$ uses $\theta\approx 1/\sqrt{N}$ and omits the half-iteration offset. [Boyer et al. (1998)](https://arxiv.org/html/quant-ph/9605034v1)

| $N$ | Asymptotic approximation | First continuous maximum | Exact integer optimum | Measured optimum | Theoretical peak | Measured peak |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 4 | 1.571 | 1.000 | 1 | 1 | 100.0000% | 100.0000% |
| 8 | 2.221 | 1.673 | 2 | 2 | 94.5313% | 94.6275% |
| 16 | 3.142 | 2.608 | 3 | 3 | 96.1319% | 96.0869% |
| 32 | 4.443 | 3.920 | 4 | 4 | 99.9182% | 99.9175% |

The measured optimum matched the exact theoretical optimum within the tested sweep for all four search sizes. At $N=4$, rounding the asymptotic approximation gives two iterations, where theory predicts 25% success. The exact optimum is one iteration, and all 40,000 shots at that condition found the marked item.

The success probability rose to a peak and then fell for each tested size. The oracle flips the sign of the marked amplitude, and the diffusion operator reflects the state about the uniform superposition. Together they rotate the state by $2\theta$ per iteration in the plane spanned by the marked state and the uniform superposition of unmarked states. Past the first maximum, subsequent rotations in the tested sweep move the state farther from the marked-state direction. [Figure 1. Measured and theoretical success probabilities](Figures/successProbability.pdf)

All 24 theoretical probabilities fell within their corresponding pointwise 99% Wilson intervals. The largest absolute deviation was 0.1825 percentage points at $N=4$, $k=0$, where the measured probability was 25.1825% and theory predicted 25%. The mean absolute deviation across the tested iterations ranged from 0.040 to 0.091 percentage points across the four sizes. The residuals and their intervals show that the pooled measurements agree with the ideal prediction at the scale of finite-shot uncertainty. [Figure 2. Measured minus theoretical success probability](Figures/probabilityResiduals.pdf)

## Reproducibility

Run `python analysis.py E1` from the repository root to regenerate the derived results and both figures using the saved counts. [Raw measurement counts](results.json) · [Derived results](analysis.json)
