# Experiment 3 — Noisy Search

## Objective

Determine how gate-level depolarizing noise affects Grover's peak success probability and the iteration count at which that peak is observed.

## Methodology

The gate-based circuits were simulated in Qiskit Aer for $N=4,8,16,32$ at $p=0,0.001,0.01,0.05$. Every marked item was tested with 10,000 shots per iteration from $k=0$ through $2k_{\mathrm{opt}}$. The experiment comprised 1,808 conditions and 18,080,000 shots. Depolarization was applied after each X, SX, and CZ gate. RZ gates were treated as noiseless virtual rotations. [Noise model](../../RESEARCH.md)

Success probabilities were averaged uniformly across marked items. For $p=0$, pointwise 99% Wilson intervals were calculated from the pooled counts. For $p>0$, pointwise 99% normal intervals used a stratified variance estimate based on the finite-shot variation within each marked item. The normal approximation follows from the central limit theorem for the aggregate success count. [Hong (2013), Section 3.2](https://doi.org/10.1016/j.csda.2012.10.006)

For a difference between two iterations, the standard error is the square root of the sum of the two estimated variances because the shot batches were independent.

## Results

Each cell gives the iteration count with the highest measured success probability in the tested sweep. The probability averaged across all marked items is shown in parentheses.

| $N$ | $p=0$ | $p=0.001$ | $p=0.01$ | $p=0.05$ |
| ---: | ---: | ---: | ---: | ---: |
| 4 | 1 (100.00%) | 1 (97.00%) | 1 (74.05%) | 1 (33.65%) |
| 8 | 2 (94.45%) | 2 (83.74%) | 1 (42.24%) | 1 (13.69%) |
| 16 | 3 (96.19%) | 2 (65.64%) | 1 (12.78%) | 3 (6.37%) |
| 32 | 4 (99.92%) | 3 (26.76%) | 1 (3.49%) | 5 (3.16%) |

The independent $p=0$ run reproduced the predicted optimum for all four search sizes. Theory fell within 23 of the 24 pointwise intervals. The remaining case was $N=8$, $k=0$, with a measured probability of 12.8125% and a predicted probability of 12.5%. A single miss across 24 pointwise intervals is compatible with finite sampling.

Increasing $p$ lowered the observed peak for every search size. At $p=0.001$, the peak was 97.00% for $N=4$. For $N=32$, it fell from 99.92% without noise to 26.76% at that noise level. In the $N=32$ panel, the $p=0.01$ and $p=0.05$ curves stay close to the random-guess probability of 3.125%. Their largest separation is about 0.38 percentage points, so the curves nearly overlap at the plotted scale. [Figure 1. Mean success probability under depolarizing noise](Figures/successProbabilityUnderNoise.pdf)

Each additional Grover iteration adds gates subject to depolarization, so accumulated noise can offset the gain from further amplification. At $N=32$ and $p=0.001$, the measured probability at $k=3$ exceeded that at the ideal optimum $k=4$ by 5.065 percentage points, well above the estimated standard error of 0.107 points for the difference. At $p=0.05$, the observed peak at $k=5$ exceeded $k=4$ by 0.041 points, about the size of the standard error of 0.044 points. The latter difference leaves the peak location unresolved.

## Limitations

These results apply to the tested search sizes and the chosen gate-level depolarizing model. The model uses a common depolarization parameter for the physical gates and assumes unrestricted connectivity. Readout errors, relaxation, and crosstalk are outside its scope.

## Reproducibility

Run `python analysis.py E3` from the repository root to regenerate the derived results and figure using the saved counts. [Raw measurement counts](results.json) · [Derived results](analysis.json)
