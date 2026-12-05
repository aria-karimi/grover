# How Robust Is Grover's Quantum Search?

A computational study of success probability, noise, and resource costs.

**Course:** CNG 798 - Quantum Computing, Fall 2026
**Author:** Aria Karimi

## Objective

Investigate the agreement between theoretical and empirical success probabilities of Grover's algorithm, characterize the effects of finite-shot sampling and depolarizing noise, and evaluate quantum search advantage under an explicitly defined resource model.

## Experiments

1. Ideal search and theoretical validation.
2. Finite-shot sampling.
3. Noisy search.
4. Classical and quantum resource accounting.
5. Break-even analysis.

## Project Structure

- `grover.py`: Quantum circuit implementation.
- `theory.py`: Analytical predictions.
- `preliminary.py`: Preliminary experiments.
- `experiments.py`: Experimental execution.
- `analysis.py`: Statistical analysis and visualization.
- `config.toml`: Experimental parameters.
- `Findings/`: Experimental data, figures, and findings.
- `Documents/`: Project specification and supporting documents.
- `Presentation/`: Midterm and final presentations.
- `Report/`: LaTeX report and bibliography.
- `RESEARCH.md`: Research progress and methodological decisions.

## Dependencies

Install the required Python packages:

    pip install -r requirements.txt

## Reproducibility

Experimental configurations, random seeds, raw measurement counts, and derived results are retained alongside the source code.

## References

Academic references are maintained in `Report/references.bib`.