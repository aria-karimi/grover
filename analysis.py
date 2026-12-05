from pathlib import Path
from statistics import mean
from scipy.stats import binomtest
import matplotlib.pyplot as plt
from matplotlib.ticker import PercentFormatter
import json
import tomllib
from theory import (
    idealSuccessProbability,
    approximateOptimalIterations,
    continuousOptimalIterations,
    optimalIterations
)

ROOT = Path(__file__).resolve().parent
with open(ROOT / "config.toml", "rb") as f:
    config = tomllib.load(f)

def loadResults(directory):
    """Load raw experimental results."""
    with open(ROOT / "Findings" / directory / "results.json", "r") as f:
        return json.load(f)

def analyzeE1():
    """Analyze ideal search and save the comparison with theory."""
    directory = ROOT / "Findings" / "E1_Ideal"
    confidenceLevel = config["measurement"]["confidenceLevel"]
    pooledCounts = {}
    for record in loadResults("E1_Ideal"):
        N = record["searchSpaceSize"]
        k = record["groverIterations"]
        markedItem = str(record["markedItem"])
        key = (N, k)
        if key not in pooledCounts:
            pooledCounts[key] = {"successes": 0, "shots": 0}
        pooledCounts[key]["successes"] += record["counts"].get(markedItem, 0)
        pooledCounts[key]["shots"] += record["shots"]
    for (N, k), counts in pooledCounts.items():
        measuredProbability = counts["successes"] / counts["shots"]
        theoreticalProbability = idealSuccessProbability(N, k)
        ci = binomtest(counts["successes"], counts["shots"]).proportion_ci(
            confidence_level = confidenceLevel,
            method = "wilson"
        )
        counts.update({
            "measuredProbability": measuredProbability,
            "theoreticalProbability": theoreticalProbability,
            "ciLow": float(ci.low),
            "ciHigh": float(ci.high),
            "residual": measuredProbability - theoreticalProbability
        })
    results = []    # List of dictionaries, one per search space size.
    for N in config["search"]["searchSpaceSizes"]:
        kOpt = optimalIterations(N)
        measurements = [
            # Unpack the pooled counts dictionary into the record dictionary.
            {"groverIterations": k, **pooledCounts[(N, k)]}
            for k in range(2 * kOpt + 1)
        ]
        # The first maximum in the sweep is the smallest k in a tie.
        measuredPeak = max(measurements, key = lambda record: record["measuredProbability"])
        results.append({
            "searchSpaceSize": N,
            "approximateOptimalIterations": approximateOptimalIterations(N),
            "continuousOptimalIterations": continuousOptimalIterations(N),
            "theoreticalOptimalIterations": kOpt,
            "measuredOptimalIterations": measuredPeak["groverIterations"],
            "meanAbsoluteDeviation": mean(abs(record["residual"]) for record in measurements),
            "measurements": measurements
        })
    with open(directory / "analysis.json", "w") as f:
        json.dump({"confidenceLevel": confidenceLevel, "results": results}, f, indent = 4)
        f.write("\n")
    saveE1Figures(directory / "Figures", results, confidenceLevel)
    return pooledCounts

def saveE1Figures(directory, results, confidenceLevel):
    """Plot success probabilities and deviations from theory."""
    directory.mkdir(exist_ok = True)
    numRows = (len(results) + 1) // 2
    probabilityFigure, probabilityAxes = plt.subplots(
        numRows, 2, sharey = True,
        figsize = (7.2, 2.6 * numRows),
        layout = "constrained"
    )
    residualFigure, residualAxes = plt.subplots(
        numRows, 2, sharey = True,
        figsize = (7.2, 2.6 * numRows),
        layout = "constrained"
    )
    for result, probabilityAxis, residualAxis in zip(results, probabilityAxes.flat, residualAxes.flat):
        N = result["searchSpaceSize"]
        measurements = result["measurements"]
        iterations = [record["groverIterations"] for record in measurements]
        measured = [record["measuredProbability"] for record in measurements]
        theoretical = [record["theoreticalProbability"] for record in measurements]
        residuals = [100 * record["residual"] for record in measurements]
        # Shifting the confidence interval by theory preserves its distances from the point estimate.
        lowerErrors = [100 * (record["measuredProbability"] - record["ciLow"]) for record in measurements]
        upperErrors = [100 * (record["ciHigh"] - record["measuredProbability"]) for record in measurements]
        probabilityAxis.plot(
            iterations, theoretical,
            color = "#24476a",
            label = "Theory"
        )
        probabilityAxis.plot(
            iterations, measured, "o",
            color = "#ac4826",
            markerfacecolor = "none",
            label = "Measured"
        )
        probabilityAxis.yaxis.set_major_formatter(PercentFormatter(xmax = 1))
        probabilityAxis.set_ylim(-0.025, 1.06)
        residualAxis.axhline(0, color = "#59636d", linestyle = "--", linewidth = 0.9)
        residualAxis.errorbar(
            iterations, residuals, yerr = [lowerErrors, upperErrors],
            fmt = "o", color = "#ac4826", capsize = 3, markersize = 4
        )
        for axis in (probabilityAxis, residualAxis):
            axis.set_title(f"N = {N}", loc = "left")
            axis.set_xticks(iterations)
            axis.grid(axis = "y", alpha = 0.25)
            axis.set_axisbelow(True)
    if len(results) % 2:
        probabilityAxes.flat[-1].set_visible(False)
        residualAxes.flat[-1].set_visible(False)
    limit = max(abs(value) for value in residualAxes.flat[0].get_ylim())
    residualAxes.flat[0].set_ylim(-limit, limit)
    handles, labels = probabilityAxes.flat[0].get_legend_handles_labels()
    probabilityFigure.legend(
        handles, labels,
        loc = "outside upper center",
        ncols = 2, frameon = False
    )
    probabilityFigure.supxlabel("Grover iterations")
    probabilityFigure.supylabel("Success probability")
    residualFigure.suptitle(f"Pointwise {confidenceLevel:.0%} Wilson confidence intervals")
    residualFigure.supxlabel("Grover iterations")
    residualFigure.supylabel("Measured minus theoretical (percentage points)")
    probabilityFigure.savefig(directory / "successProbability.pdf")
    residualFigure.savefig(directory / "probabilityResiduals.pdf")
    plt.close(probabilityFigure)
    plt.close(residualFigure)

if __name__ == "__main__":
    analyzeE1()
