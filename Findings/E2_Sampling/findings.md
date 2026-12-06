# Experiment 2 — Finite-Shot Sampling

## Objective

Evaluate how the number of shots affects measurement uncertainty and determine whether the success probability at the theoretical optimum can be distinguished from the probabilities at neighboring iterations.

## Methodology

For each search size $N=4,8,16,32$, the noiseless circuits were simulated at $k_{\mathrm{opt}}-1$, $k_{\mathrm{opt}}$, and $k_{\mathrm{opt}}+1$. Every marked item was evaluated with 100, 1,000, and 10,000 shots per iteration count. The experiment comprised 540 conditions and 1,998,000 shots.

Pointwise 99% Wilson intervals were calculated for each measured success probability. The analysis used both the $S$ shots for each marked item and the $NS$ shots obtained by pooling across marked items at a given iteration count. Pooling gives an estimate of the common success probability under the ideal model. [Wilson (1927)](https://www.jstor.org/stable/2276774)

Each comparison subtracts the measured probability at a neighboring iteration from the measured probability at $k_{\mathrm{opt}}$. The two measurements use independent shot batches. Newcombe's method 10 combines their Wilson intervals into a pointwise 99% interval for the difference. A lower bound above zero supports the predicted peak for that comparison. [Newcombe (1998)](https://pubmed.ncbi.nlm.nih.gov/9595617/)

## Results

The median Wilson interval widths below are for individual marked items at $N=16$, where the theoretical gap between $k=3$ and $k=2$ is the smallest of the tested gaps. The comparison counts cover all four search sizes and both neighbors.

| Shots per marked item | Median width at $k=2$ (pp) | Median width at $k=3$ (pp) | Individual comparisons favoring the peak | Pooled comparisons favoring the peak |
| ---: | ---: | ---: | ---: | ---: |
| 100 | 15.16 | 11.33 | 91/120 | 8/8 |
| 1,000 | 4.69 | 3.18 | 120/120 | 8/8 |
| 10,000 | 1.49 | 1.00 | 120/120 | 8/8 |

At 100 shots per marked item, the other 29 individual intervals included zero. For $N=16$, the theoretical gap between $k=3$ and $k=2$ was 5.29 percentage points, and all 16 individual intervals for this pair included zero. Pooling gave 1,600 shots per iteration and an estimated difference of 5.06 percentage points with a 99% interval of [2.88, 7.31] percentage points. At 1,000 shots per marked item, all 16 individual intervals for the same pair were above zero. [Figure 1. Individual and pooled intervals for the closest comparison](Figures/adjacentIterationDifferences.pdf)

## Reproducibility

Run `python analysis.py E2` from the repository root to regenerate the derived results and figure using the saved counts. [Raw measurement counts](results.json) · [Derived results](analysis.json)
