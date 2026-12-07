from argparse import ArgumentParser
from math import hypot, inf, nan, sqrt
from pathlib import Path
from statistics import NormalDist, mean
from scipy.stats import beta, binomtest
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

def wilsonInterval(successes, shots, confidenceLevel):
    """Return the Wilson score interval for a success probability."""
    ci = binomtest(successes, shots).proportion_ci(
        confidence_level = confidenceLevel,
        method = "wilson"
    )
    return float(ci.low), float(ci.high)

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
        ciLow, ciHigh = wilsonInterval(counts["successes"], counts["shots"], confidenceLevel)
        counts.update({
            "measuredProbability": measuredProbability,
            "theoreticalProbability": theoreticalProbability,
            "ciLow": ciLow,
            "ciHigh": ciHigh,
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

def newcombeDifference(peak, neighbor):
    """Compare independent binomial proportions using Newcombe's method 10."""
    pPeak = peak["measuredProbability"]
    pNeighbor = neighbor["measuredProbability"]
    difference = pPeak - pNeighbor
    # Each bound combines the two Wilson distances that move the difference in that direction.
    return {
        "measuredDifference": difference,
        "ciLow": difference - hypot(
            pPeak - peak["ciLow"],
            neighbor["ciHigh"] - pNeighbor
        ),
        "ciHigh": difference + hypot(
            peak["ciHigh"] - pPeak,
            pNeighbor - neighbor["ciLow"]
        )
    }

def summarizeSampling(successesByIteration, shots, kOpt, confidenceLevel):
    """Calculate intervals for success probabilities and adjacent differences."""
    measurements = {}
    for k, successes in successesByIteration.items():
        ciLow, ciHigh = wilsonInterval(successes, shots, confidenceLevel)
        measurements[k] = {
            "successes": successes,
            "measuredProbability": successes / shots,
            "ciLow": ciLow,
            "ciHigh": ciHigh
        }
    comparisons = {
        k: newcombeDifference(measurements[kOpt], measurements[k])
        for k in measurements
        if k != kOpt
    }
    return {"measurements": measurements, "comparisons": comparisons}

def analyzeE2():
    """Analyze finite-shot uncertainty for individual and pooled measurements."""
    directory = ROOT / "Findings" / "E2_Sampling"
    confidenceLevel = config["measurement"]["confidenceLevel"]
    successCounts = {}
    for record in loadResults("E2_Sampling"):
        N = record["searchSpaceSize"]
        markedItem = record["markedItem"]
        k = record["groverIterations"]
        shots = record["shots"]
        successCounts[(
            N, markedItem, k, shots
        )] = record["counts"].get(str(markedItem), 0)
    results = []
    for N in config["search"]["searchSpaceSizes"]:
        kOpt = optimalIterations(N)
        neighbors = (kOpt - 1, kOpt + 1)
        iterations = (neighbors[0], kOpt, neighbors[1])
        shotResults = []
        for shots in config["measurement"]["shots"]:
            markedItems = []
            pooledSuccesses = dict.fromkeys(iterations, 0)
            for markedItem in range(N):
                successes = {k: successCounts[(
                    N, markedItem, k, shots
                )] for k in iterations}
                markedItems.append({
                    "markedItem": markedItem,
                    **summarizeSampling(successes, shots, kOpt, confidenceLevel)
                })
                for k in iterations:
                    pooledSuccesses[k] += successes[k]
            # Count how many marked items favor the optimum or neighbor.
            resolvedMarkedItems = {}
            for k in neighbors:
                comparisons = [item["comparisons"][k] for item in markedItems]
                resolvedMarkedItems[k] = {
                    "favoringOptimum": sum(
                        comparison["ciLow"] > 0
                        for comparison in comparisons
                    ),
                    "favoringNeighbor": sum(
                        comparison["ciHigh"] < 0
                        for comparison in comparisons
                    )
                }
            shotResults.append({
                "shotsPerMarkedItem": shots,
                "markedItems": markedItems,
                "pooled": summarizeSampling(
                    pooledSuccesses, N * shots,
                    kOpt, confidenceLevel
                ),
                "resolvedMarkedItems": resolvedMarkedItems
            })
        results.append({
            "searchSpaceSize": N,
            "theoreticalOptimalIterations": kOpt,
            "theoreticalDifferences": {
                k: idealSuccessProbability(N, kOpt) - idealSuccessProbability(N, k)
                for k in neighbors
            },
            "shotResults": shotResults
        })

    with open(directory / "analysis.json", "w") as f:
        json.dump(
            {"confidenceLevel": confidenceLevel, "results": results},
            f, indent = 4
        )
        f.write("\n")
    saveE2Figure(directory / "Figures", results, confidenceLevel)

def saveE2Figure(directory, results, confidenceLevel):
    """Show how shot count and pooling affect the closest theoretical comparison."""
    directory.mkdir(exist_ok = True)
    # Select the example by its theoretical gap before looking at the measured differences.
    _, N, k = min([
        (difference, result["searchSpaceSize"], neighbor)
        for result in results
        for neighbor, difference in result["theoreticalDifferences"].items()
    ], key = lambda record: abs(record[0])
    )
    # Select the first result with the chosen search space size, which must be unique.
    result = [result for result in results if result["searchSpaceSize"] == N][0]
    kOpt = result["theoreticalOptimalIterations"]
    shotResults = result["shotResults"]
    figure, axes = plt.subplots(
        1, len(shotResults), sharex = True, sharey = True, squeeze = False,
        figsize = (2.45 * len(shotResults) + 0.45, max(3.2, 2 + 0.18 * N)),
        layout = "constrained"
    )
    positions = range(N + 1)
    labels = ["Pooled"] + [str(markedItem) for markedItem in range(N)]
    colors = ["#24476a"] + ["#ac4826"] * N
    for axis, shotResult in zip(axes.flat, shotResults):
        shots = shotResult["shotsPerMarkedItem"]
        comparisons = [shotResult["pooled"]["comparisons"][k]]
        comparisons += [item["comparisons"][k] for item in shotResult["markedItems"]]
        measured = [
            100 * comparison["measuredDifference"]
            for comparison in comparisons
        ]
        lower = [100 * comparison["ciLow"] for comparison in comparisons]
        upper = [100 * comparison["ciHigh"] for comparison in comparisons]
        axis.axvline(0, color = "#59636d", linestyle = "--", linewidth = 0.9)
        axis.hlines(positions, lower, upper, colors = colors)
        axis.scatter(measured, positions, color = colors, s = 13, zorder = 3)
        axis.set_title(f"{shots:,} shots per item")
        axis.grid(axis = "x", alpha = 0.25)
        axis.set_axisbelow(True)
    axes.flat[0].set_yticks(positions, labels)
    axes.flat[0].set_ylim(N + 0.7, -0.7)
    figure.suptitle(f"N = {N}, k = {kOpt} vs k = {k}\nPointwise {confidenceLevel:.0%} Newcombe intervals")
    figure.supxlabel("Success probability difference (percentage points)")
    figure.supylabel("Marked item")
    figure.savefig(directory / "adjacentIterationDifferences.pdf")
    plt.close(figure)

def summarizeNoise(counts, p, confidenceLevel):
    """Estimate the mean success probability across marked items."""
    successes = sum(itemSuccesses for itemSuccesses, _ in counts)
    shots = sum(itemShots for _, itemShots in counts)
    if p == 0:
        measuredProbability = successes / shots
        ciLow, ciHigh = wilsonInterval(successes, shots, confidenceLevel)
    else:
        itemProbabilities = [itemSuccesses / itemShots for itemSuccesses, itemShots in counts]
        measuredProbability = mean(itemProbabilities)
        # Each marked item contributes its own finite-shot variance with equal weight.
        variance = sum(
            probability * (1 - probability) / (itemShots - 1)
            for probability, (_, itemShots) in zip(itemProbabilities, counts)
        ) / len(counts) ** 2
        if variance == 0:
            raise ValueError("The stratified interval requires a positive variance estimate.")
        # Central limit theorem: the mean of independent random variables is approximately normal.
        margin = NormalDist().inv_cdf((1 + confidenceLevel) / 2) * sqrt(variance)
        ciLow = max(0.0, measuredProbability - margin)
        ciHigh = min(1.0, measuredProbability + margin)
    return {
        "successes": successes,
        "shots": shots,
        "measuredProbability": measuredProbability,
        "ciLow": ciLow,
        "ciHigh": ciHigh
    }

def analyzeE3():
    """Save success probabilities and observed peaks under depolarizing noise."""
    directory = ROOT / "Findings" / "E3_Noise"
    confidenceLevel = config["measurement"]["confidenceLevel"]
    groupedCounts = {}
    for record in loadResults("E3_Noise"):
        N = record["searchSpaceSize"]
        k = record["groverIterations"]
        p = record["depolarizingProbability"]
        markedItem = str(record["markedItem"])
        successes = record["counts"].get(markedItem, 0)
        key = (N, k, p)
        if key not in groupedCounts:
            groupedCounts[key] = []
        groupedCounts[key].append((successes, record["shots"]))
    results = []
    for N in config["search"]["searchSpaceSizes"]:
        kOpt = optimalIterations(N)
        noiseResults = []
        for p in config["noise"]["depolarizingProbabilities"]:
            measurements = [
                {
                    "groverIterations": k,
                    **summarizeNoise(groupedCounts[(N, k, p)], p, confidenceLevel)
                }
                for k in range(2 * kOpt + 1)
            ]
            measuredPeak = max(measurements, key = lambda record: record["measuredProbability"])
            noiseResults.append({
                "depolarizingProbability": p,
                "measuredOptimalIterations": measuredPeak["groverIterations"],
                "measurements": measurements
            })
        results.append({
            "searchSpaceSize": N,
            "theoreticalOptimalIterations": kOpt,
            "noiseResults": noiseResults
        })
    with open(directory / "analysis.json", "w") as f:
        json.dump(
            {"confidenceLevel": confidenceLevel, "results": results},
            f, indent = 4
        )
        f.write("\n")
    saveE3Figure(directory / "Figures", results)

def saveE3Figure(directory, results):
    """Plot noisy success probabilities against iteration count."""
    directory.mkdir(exist_ok = True)
    numRows = (len(results) + 1) // 2
    figure, axes = plt.subplots(
        numRows, 2, sharey = True,
        figsize = (7.2, 2.6 * numRows),
        layout = "constrained"
    )
    markers = ("o", "s", "^", "D")
    for result, axis in zip(results, axes.flat):
        N = result["searchSpaceSize"]
        for index, noiseResult in enumerate(result["noiseResults"]):
            p = noiseResult["depolarizingProbability"]
            measurements = noiseResult["measurements"]
            iterations = [record["groverIterations"] for record in measurements]
            probabilities = [record["measuredProbability"] for record in measurements]
            axis.plot(
                iterations, probabilities,
                marker = markers[index % len(markers)], markersize = 3,
                linestyle = "-",
                label = f"p = {p:g}"
            )
        axis.axhline(
            1 / N, color = "#333333", linestyle = (0, (8, 4)), linewidth = 1,
            zorder = 2.5,
            label = "Chance (1/N)"
        )
        axis.set_title(f"N = {N}", loc = "left")
        axis.set_xticks(iterations)
        axis.set_ylim(-0.025, 1.06)
        axis.yaxis.set_major_formatter(PercentFormatter(xmax = 1))
        axis.grid(axis = "y", alpha = 0.25)
        axis.set_axisbelow(True)
    if len(results) % 2:
        axes.flat[-1].set_visible(False)
    handles, labels = axes.flat[0].get_legend_handles_labels()
    figure.legend(handles, labels, loc = "outside upper center", ncols = len(labels), frameon = False)
    figure.supxlabel("Grover iterations")
    figure.supylabel("Mean success probability")
    figure.savefig(directory / "successProbabilityUnderNoise.pdf")
    plt.close(figure)

def summarizeResources(records, k, gateNames):
    """Calculate expected costs for one search size, iteration count, and noise level."""
    zeroSuccessMarkedItems = [
        resource["markedItem"]
        for successes, _, resource in records
        if successes == 0
    ]
    if zeroSuccessMarkedItems:
        # The reciprocal estimate is undefined for these marked items.
        return {
            "expectedAttempts": None,
            "expectedQuantumQueries": None,
            "expectedAccumulatedDepth": None,
            "expectedGateCounts": None,
            "zeroSuccessMarkedItems": zeroSuccessMarkedItems
        }
    # The marked item stays fixed during retries, so take the reciprocal before averaging.
    attemptsAndResources = [
        (shots / successes, resource)
        for successes, shots, resource in records
    ]
    expectedAttempts = mean(attempts for attempts, _ in attemptsAndResources)
    return {
        "expectedAttempts": expectedAttempts,
        "expectedQuantumQueries": (k + 1) * expectedAttempts,
        "expectedAccumulatedDepth": mean(
            attempts * resource["depth"]
            for attempts, resource in attemptsAndResources
        ),
        "expectedGateCounts": {
            gate: mean(
                attempts * resource["gateCounts"].get(gate, 0)
                for attempts, resource in attemptsAndResources
            )
            for gate in gateNames
        }
    }

def analyzeE4():
    """Save classical and quantum search costs using the saved counts and circuits."""
    directory = ROOT / "Findings" / "E4_Resources"
    resources = {
        (record["searchSpaceSize"], record["markedItem"], record["groverIterations"]): record
        for record in loadResults("E4_Resources")
    }
    gateNames = sorted({
        gate
        for resource in resources.values()
        for gate in resource["gateCounts"]
    })
    groupedRecords = {}
    for record in loadResults("E3_Noise"):
        N = record["searchSpaceSize"]
        markedItem = record["markedItem"]
        k = record["groverIterations"]
        p = record["depolarizingProbability"]
        successes = record["counts"].get(str(markedItem), 0)
        resource = resources[(N, markedItem, k)]
        key = (N, k, p)
        if key not in groupedRecords:
            groupedRecords[key] = []
        groupedRecords[key].append((successes, record["shots"], resource))
    results = []
    for N in config["search"]["searchSpaceSizes"]:
        kOpt = optimalIterations(N)
        noiseResults = []
        for p in config["noise"]["depolarizingProbabilities"]:
            measurements = [
                {
                    "groverIterations": k,
                    **summarizeResources(groupedRecords[(N, k, p)], k, gateNames)
                }
                for k in range(2 * kOpt + 1)
            ]
            noiseResults.append({
                "depolarizingProbability": p,
                "measurements": measurements
            })
        results.append({
            "searchSpaceSize": N,
            "numQubits": resources[(N, 0, 0)]["numQubits"],
            "expectedClassicalQueries": (N + 1) / 2,
            "noiseResults": noiseResults
        })
    with open(directory / "analysis.json", "w") as f:
        json.dump({"results": results}, f, indent = 4)
        f.write("\n")
    saveE4Figure(directory / "Figures", results)

def saveE4Figure(directory, results):
    """Compare expected oracle queries at each tested noise level."""
    directory.mkdir(exist_ok = True)
    sizes = [str(result["searchSpaceSize"]) for result in results]
    classicalQueries = [result["expectedClassicalQueries"] for result in results]
    noiseLevels = [series["depolarizingProbability"] for series in results[0]["noiseResults"]]
    numRows = (len(noiseLevels) + 1) // 2
    figure, axes = plt.subplots(
        numRows, 2, sharey = True,
        figsize = (7.2, 2.6 * numRows),
        layout = "constrained"
    )
    for p, axis in zip(noiseLevels, axes.flat):
        quantumQueries = []
        for result in results:
            series = next(
                series for series in result["noiseResults"]
                if series["depolarizingProbability"] == p
            )
            costs = [
                row["expectedQuantumQueries"]
                for row in series["measurements"]
                if row["expectedQuantumQueries"] is not None
            ]
            quantumQueries.append(min(costs, default = None))
        axis.plot(
            sizes, classicalQueries, "s-", markersize = 4,
            color = "#ac4826", label = "Classical sequential"
        )
        axis.plot(
            sizes, quantumQueries, "o-", markersize = 4,
            color = "#24476a", label = "Grover with verification"
        )
        axis.set_title(f"p = {p:g}", loc = "left")
        axis.grid(axis = "y", alpha = 0.25)
        axis.set_axisbelow(True)
    if len(noiseLevels) % 2:
        axes.flat[-1].set_visible(False)
    axes.flat[0].set_ylim(bottom = 0)
    handles, labels = axes.flat[0].get_legend_handles_labels()
    figure.legend(handles, labels, loc = "outside upper center", ncols = 2, frameon = False)
    figure.supxlabel("Search-space size (N)")
    figure.supylabel("Expected oracle queries")
    figure.savefig(directory / "queryCostsByNoise.pdf")
    plt.close(figure)

def expectedAttemptBounds(records, confidenceLevel):
    """Propagate simultaneous binomial bounds to mean attempts per setting."""
    tailProbability = (1 - confidenceLevel) / (2 * len(records))
    groupedBounds = {}
    for record in records:
        successes = record["counts"].get(str(record["markedItem"]), 0)
        shots = record["shots"]
        failures = shots - successes
        # Clopper-Pearson bounds with Bonferroni adjustment across all E3 records.
        low = beta.ppf(tailProbability, successes, failures + 1) if successes else 0.0
        high = beta.isf(tailProbability, successes + 1, failures) if failures else 1.0
        key = (record["searchSpaceSize"], record["groverIterations"], record["depolarizingProbability"])
        if key not in groupedBounds:
            groupedBounds[key] = []
        # while the lower bound could be zero, the upper bound is always positive
        # because even with zero successes, a small success probability is plausible.
        groupedBounds[key].append((1 / float(high), 1 / float(low) if low else inf))
    return {
        key: (mean(low for low, _ in bounds), mean(high for _, high in bounds))
        for key, bounds in groupedBounds.items()
    }

def summarizeBreakEven(measurements, attemptBounds, classicalQueries):
    """Compare the best tested iteration with the classical baseline."""
    best = min(
        (row for row in measurements if row["expectedQuantumQueries"] is not None),
        key = lambda row: row["expectedQuantumQueries"],
        default = None
    )
    bestCost = best["expectedQuantumQueries"] if best is not None else None
    # Taking the minimum on both sides bounds the optimum even after selecting k.
    costLow = min((k + 1) * low for k, (low, _) in attemptBounds.items())
    costHigh = min((k + 1) * high for k, (_, high) in attemptBounds.items())
    advantageLow = classicalQueries / costHigh
    advantageHigh = classicalQueries / costLow
    if advantageLow > 1:
        conclusion = "quantum"
    elif advantageHigh < 1:
        conclusion = "classical"
    else:
        conclusion = "inconclusive"

    # Solve (alpha * k + 1) * attempts = classicalQueries for each k > 0.
    # A negative threshold means verification alone exceeds the classical cost.
    thresholds = []
    for row in measurements:
        k = row["groverIterations"]
        attempts = row["expectedAttempts"]
        if k > 0 and attempts is not None:
            thresholds.append(((classicalQueries / attempts - 1) / k, k))
    relativeCost, relativeCostIterations = max(
        thresholds, key = lambda threshold: threshold[0], default = (None, None)
    )
    return {
        "queryMinimizingIterations": best["groverIterations"] if best is not None else None,
        "expectedQuantumQueries": bestCost,
        "advantageFactor": classicalQueries / bestCost if bestCost is not None else None,
        "advantageCiLow": advantageLow,
        "advantageCiHigh": advantageHigh,
        "advantageConclusion": conclusion,
        "oracleCostBreakEven": {
            "groverIterations": relativeCostIterations,
            "relativeCost": relativeCost,
            "ciLow": max(
                (classicalQueries / high - 1) / k
                for k, (_, high) in attemptBounds.items() if k > 0
            ),
            "ciHigh": max(
                (classicalQueries / low - 1) / k
                for k, (low, _) in attemptBounds.items() if k > 0
            )
        }
    }

def analyzeE5():
    """Save the query advantage and relative oracle cost at break-even."""
    directory = ROOT / "Findings" / "E5_BreakEven"
    with open(ROOT / "Findings" / "E4_Resources" / "analysis.json", "r") as f:
        resourceResults = json.load(f)["results"]
    confidenceLevel = config["measurement"]["confidenceLevel"]
    records = loadResults("E3_Noise")
    bounds = expectedAttemptBounds(records, confidenceLevel)
    results = []
    for result in resourceResults:
        N = result["searchSpaceSize"]
        classicalQueries = result["expectedClassicalQueries"]
        noiseResults = []
        for series in result["noiseResults"]:
            p = series["depolarizingProbability"]
            measurements = series["measurements"]
            attemptBounds = {
                row["groverIterations"]: bounds[(N, row["groverIterations"], p)]
                for row in measurements
            }
            noiseResults.append({
                "depolarizingProbability": p,
                **summarizeBreakEven(measurements, attemptBounds, classicalQueries)
            })
        results.append({
            "searchSpaceSize": N,
            "expectedClassicalQueries": classicalQueries,
            "noiseResults": noiseResults
        })
    with open(directory / "analysis.json", "w") as f:
        json.dump({
            "confidenceLevel": confidenceLevel,
            "numberOfProbabilityIntervals": len(records),
            "results": results
        }, f, indent = 4)
        f.write("\n")
    saveE5Figure(directory / "Figures", results, confidenceLevel)

def saveE5Figure(directory, results, confidenceLevel):
    """Plot query advantage and simultaneous intervals at equal oracle prices."""
    directory.mkdir(exist_ok = True)
    noiseLevels = [row["depolarizingProbability"] for row in results[0]["noiseResults"]]
    positions = range(len(noiseLevels))
    numRows = (len(results) + 1) // 2
    figure, axes = plt.subplots(
        numRows, 2, sharex = True, sharey = True,
        figsize = (7.8, 2.45 * numRows),
        layout = "constrained"
    )
    for result, axis in zip(results, axes.flat):
        N = result["searchSpaceSize"]
        series = result["noiseResults"]
        measured = [row["advantageFactor"] if row["advantageFactor"] is not None else nan for row in series]
        lowerErrors = [value - row["advantageCiLow"] for value, row in zip(measured, series)]
        upperErrors = [row["advantageCiHigh"] - value for value, row in zip(measured, series)]
        axis.axvline(1, color = "#333333", linestyle = "--", linewidth = 1, label = "Break-even")
        axis.errorbar(
            measured, positions, xerr = [lowerErrors, upperErrors],
            fmt = "o", color = "#24476a", markersize = 3.5, capsize = 3,
            label = f"Estimate and {confidenceLevel:.0%} simultaneous interval"
        )
        axis.set_title(f"N = {N}", loc = "left")
        axis.set_yticks(positions, [f"{p:g}" for p in noiseLevels])
        axis.tick_params(axis = "x", labelbottom = True)
        axis.tick_params(axis = "y", labelleft = True)
        axis.grid(axis = "x", alpha = 0.25)
        axis.set_axisbelow(True)
    if len(results) % 2:
        axes.flat[-1].set_visible(False)
    axes.flat[0].set_xlim(left = 0)
    axes.flat[0].set_ylim(len(noiseLevels) - 0.5, -0.5)
    handles, labels = axes.flat[0].get_legend_handles_labels()
    figure.legend(handles, labels, loc = "outside upper center", ncols = 2, frameon = False)
    figure.supxlabel(r"Query advantage factor ($\alpha = 1$)")
    figure.supylabel("Tested depolarizing probability (p)")
    figure.savefig(directory / "queryAdvantageByNoise.pdf")
    plt.close(figure)

def analyzeE6():
    """Compare hardware success rates and query costs with the established baselines."""
    directory = ROOT / "Findings" / "QuantumHardware"
    confidenceLevel = config["measurement"]["confidenceLevel"]
    searchSpaceSizes = sorted(int(N) for N in config["hardware"]["executionLimits"])
    with open(ROOT / "Findings" / "E3_Noise" / "analysis.json", "r") as f:
        simulations = {
            row["searchSpaceSize"]: row["noiseResults"]
            for row in json.load(f)["results"]
        }
    records = [
        record
        for N in searchSpaceSizes
        for record in loadResults(f"QuantumHardware/N{N}")
    ]
    # Use None for the absent depolarization parameter when calling the simulation helpers.
    bounds = expectedAttemptBounds(
        [{**record, "depolarizingProbability": None} for record in records], confidenceLevel
    )
    groupedRecords = {}
    for record in records:
        key = (record["searchSpaceSize"], record["groverIterations"])
        groupedRecords.setdefault(key, []).append(record)
    results = []
    for N in searchSpaceSizes:
        kOpt = optimalIterations(N)
        classicalQueries = (N + 1) / 2
        measurements = []
        attemptBounds = {}
        for k in range(2 * kOpt + 1):
            group = groupedRecords[(N, k)]
            if sorted(record["markedItem"] for record in group) != list(range(N)):
                raise ValueError(f"Expected one record per marked item for N={N}, k={k}.")
            counts = [
                (record["counts"].get(str(record["markedItem"]), 0), record["shots"])
                for record in group
            ]
            zeroSuccessMarkedItems = [
                record["markedItem"]
                for record, (successes, _) in zip(group, counts)
                if successes == 0
            ]
            # The marked item stays fixed during retries, as in E4.
            expectedAttempts = (
                mean(shots / successes for successes, shots in counts)
                if not zeroSuccessMarkedItems else None
            )
            measurements.append({
                "groverIterations": k,
                "theoreticalProbability": idealSuccessProbability(N, k),
                **summarizeNoise(counts, p = None, confidenceLevel = confidenceLevel),
                "expectedAttempts": expectedAttempts,
                "expectedQuantumQueries": (k + 1) * expectedAttempts if expectedAttempts is not None else None,
                "zeroSuccessMarkedItems": zeroSuccessMarkedItems
            })
            attemptBounds[k] = bounds[(N, k, None)]
        measuredPeak = max(measurements, key = lambda row: row["measuredProbability"])
        results.append({
            "searchSpaceSize": N,
            "theoreticalOptimalIterations": kOpt,
            "measuredOptimalIterations": measuredPeak["groverIterations"],
            "expectedClassicalQueries": classicalQueries,
            "queryComparison": summarizeBreakEven(measurements, attemptBounds, classicalQueries),
            "measurements": measurements
        })
    with open(directory / "analysis.json", "w") as f:
        json.dump({
            "confidenceLevel": confidenceLevel,
            "numberOfProbabilityIntervals": len(records),
            "results": results
        }, f, indent = 4)
        f.write("\n")
    saveE6Figure(directory / "Figures", results, simulations, confidenceLevel)
    saveE6UncertaintyFigure(directory / "Figures", results, confidenceLevel)

def plotE6Measurements(axis, measurements, confidenceLevel, baseline = 0):
    """Plot hardware means and pointwise intervals relative to a baseline."""
    probabilities = [row["measuredProbability"] for row in measurements]
    axis.errorbar(
        [row["groverIterations"] for row in measurements],
        [value - baseline for value in probabilities],
        yerr = [
            [value - row["ciLow"] for value, row in zip(probabilities, measurements)],
            [row["ciHigh"] - value for value, row in zip(probabilities, measurements)]
        ],
        fmt = "o-", color = "#172f4a", markersize = 3, capsize = 3.5, capthick = 0.8,
        elinewidth = 1, zorder = 4, label = f"Hardware ({confidenceLevel:.0%} pointwise CI)"
    )

def saveE6Figure(directory, results, simulations, confidenceLevel):
    """Plot hardware success rates against ideal theory and E3 controls."""
    directory.mkdir(exist_ok = True)
    numRows = (len(results) + 1) // 2
    figure, axes = plt.subplots(
        numRows, 2, sharey = True,
        figsize = (7.8, 2.6 * numRows),
        layout = "constrained"
    )
    for result, axis in zip(results, axes.flat):
        N = result["searchSpaceSize"]
        measurements = result["measurements"]
        iterations = [row["groverIterations"] for row in measurements]
        axis.plot(
            iterations, [row["theoreticalProbability"] for row in measurements],
            color = "#555555", linestyle = "--", label = "Ideal theory"
        )
        for series in simulations[N]:
            p = series["depolarizingProbability"]
            if p == 0:
                continue
            simulated = series["measurements"]
            axis.plot(
                [row["groverIterations"] for row in simulated],
                [row["measuredProbability"] for row in simulated],
                linewidth = 1.1, label = f"E3: p = {p:g}"
            )
        axis.axhline(
            1 / N, color = "#555555",
            linestyle = ":",
            linewidth = 1,
            label = "Chance (1/N)"
        )
        plotE6Measurements(axis, measurements, confidenceLevel)
        axis.set_title(f"N = {N}", loc = "left")
        axis.set_xticks(iterations)
        axis.set_ylim(-0.025, 1.06)
        axis.yaxis.set_major_formatter(PercentFormatter(xmax = 1))
        axis.grid(axis = "y", alpha = 0.25)
        axis.set_axisbelow(True)
    if len(results) % 2:
        axes.flat[-1].set_visible(False)
    handles, labels = axes.flat[0].get_legend_handles_labels()
    figure.legend(handles, labels, loc = "outside upper center", ncols = 3, frameon = False)
    figure.supxlabel("Grover iterations")
    figure.supylabel("Mean success probability")
    figure.savefig(directory / "hardwareSuccessProbability.pdf")
    plt.close(figure)

def saveE6UncertaintyFigure(directory, results, confidenceLevel):
    """Show shot uncertainty around the hardware gains over random guessing."""
    numRows = (len(results) + 1) // 2
    figure, axes = plt.subplots(
        numRows, 2, figsize = (7.8, 2.6 * numRows), layout = "constrained"
    )
    for result, axis in zip(results, axes.flat):
        N = result["searchSpaceSize"]
        measurements = result["measurements"]
        axis.axhline(0, color = "#555555", linestyle = ":", linewidth = 1, label = "Chance")
        plotE6Measurements(axis, measurements, confidenceLevel, baseline = 1 / N)
        axis.set_title(f"N = {N}", loc = "left")
        axis.set_xticks([row["groverIterations"] for row in measurements])
        axis.yaxis.set_major_formatter(PercentFormatter(xmax = 1, symbol = ""))
        axis.grid(axis = "y", alpha = 0.25)
        axis.set_axisbelow(True)
    if len(results) % 2:
        axes.flat[-1].set_visible(False)
    handles, labels = axes.flat[0].get_legend_handles_labels()
    figure.legend(handles, labels, loc = "outside upper center", ncols = 2, frameon = False)
    figure.supxlabel("Grover iterations")
    figure.supylabel("Success probability minus chance (percentage points)")
    figure.savefig(directory / "hardwareSuccessAboveChance.pdf")
    plt.close(figure)

if __name__ == "__main__":
    analyses = {
        "E1": analyzeE1,
        "E2": analyzeE2,
        "E3": analyzeE3,
        "E4": analyzeE4,
        "E5": analyzeE5,
        "E6": analyzeE6
    }
    parser = ArgumentParser(description = "Analyze saved Grover experiment results.")
    parser.add_argument(
        "experiment",
        choices = analyses.keys(),
        nargs = "*",
        type = str.upper,
        default = [],
    )
    if not parser.parse_args().experiment:
        print("Please specify one or more experiments to analyze.")
    else:
        for experiment in parser.parse_args().experiment:
            analyses[experiment]()
