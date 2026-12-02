from grover import GroverExperiment
from math import pi, sqrt, ceil, sin, asin
from numpy.random import randint, seed
from matplotlib import pyplot as plt
from scipy.stats import binomtest
from pathlib import Path

N = [4, 8]          # search space sizes for preliminary results
SHOTS = 1000        # number of measurement shots for preliminary results
CONFIDENCE = 0.95   # confidence level for calclulating confidence intervals
FIGURES_DIR = Path(__file__).resolve().parent / "Findings" / "Preliminary" / "Figures"
seed(42)            # "Answer to the Ultimate Question of Life, the Universe, and Everything"

def preliminary():
    results = {}
    for n in N:
        markedItem = randint(0, n)
        kTheoreticOptimal = (pi / 4) * sqrt(n)  # theoretic optimal number of Grover iterations
        for k in range(ceil(2 * kTheoreticOptimal)):
            experiment = GroverExperiment(
                searchSpaceSize=n,
                markedItem=markedItem,
                groverIteration=k,
                measurementShots=SHOTS
            )
            experiment.buildCircuit()
            print(f"Running {experiment.name}:")
            print(experiment.draw(output='text'))
            statistics = experiment.run()
            successRate = statistics.get(markedItem, 0)
            theta = asin(1 / sqrt(n))
            idealSuccessRate = sin(((2 * k) + 1) * theta) ** 2
            ci = binomtest(
                k=round(successRate * SHOTS),
                n=SHOTS,
                p=1 / n             # probability of success for a random guess
            ).proportion_ci(
                confidence_level=CONFIDENCE,
                method="wilson"     # To avoid [1, 1] when successRate = 1.0
            )
            print(f"Ideal success rate: {idealSuccessRate * 100:.1f}%")
            print(f"Measured success rate: {successRate * 100:.1f}%")
            print(f"({CONFIDENCE*100:.0f}% CI: {ci.low * 100:.1f}% - {ci.high * 100:.1f}%)")
            print(f"Deviation from ideal: {(successRate - idealSuccessRate) * 100:.1f} percentage points\n")
            results[(n, k)] = {
                "successRate": successRate,
                "ciLow": ci.low,
                "ciHigh": ci.high,
                "idealSuccessRate": idealSuccessRate
            }
    return results

def plotResults(results):
    FIGURES_DIR.mkdir(parents=True, exist_ok=True)
    for n in N:
        K = list(range(ceil(2 * (pi / 4) * sqrt(n)) ))
        y = [results[(n, k)]["successRate"] * 100 for k in K]
        idealY = [results[(n, k)]["idealSuccessRate"] * 100 for k in K]
        ciLows = [results[(n, k)]["ciLow"] * 100 for k in K]
        ciHighs = [results[(n, k)]["ciHigh"] * 100 for k in K]
        lowerErrors = [p - low for p, low in zip(y, ciLows)]
        upperErrors = [high - p for p, high in zip(y, ciHighs)]
        plt.figure(figsize=(10, 6))
        plt.bar(
            K, y,
            width = 0.5,
            yerr = [lowerErrors, upperErrors],
            capsize = 5,
            label = "Measured success rate"
        )
        plt.scatter(
            K, idealY,
            color = "darkorange",
            s = 10,
            zorder = 5,
            label="Ideal success rate"
        )
        for k, p, low, high, ideal in zip(K, y, ciLows, ciHighs, idealY):
            plt.text(
                k - 0.13 if n == 8 and k == 2 else k,
                high - 3,
                f"Ideal: {ideal:.1f}%\nMeasured: {p:.1f}%\nCI: [{low:.1f}%, {high:.1f}%]\n",
                ha="center",
                va="bottom",
                fontsize=8
            )
        kTheoreticOptimal = (pi / 4) * sqrt(n)
        plt.axvline(
            x=kTheoreticOptimal,
            color="darkred",
            linewidth=1,
            linestyle="--",
            label=f"Theoretic optimal k approximation"
        )
        plt.text(
            kTheoreticOptimal - 0.1,
            -3,
            f"k={kTheoreticOptimal:.2f}",
            color="darkred",
            fontsize=8
        )

        x = [0.01 * i for i in range(ceil(2 * (pi / 4) * sqrt(n) * 100))]
        y = [sin(((2 * k) + 1) * asin(1 / sqrt(n))) ** 2 * 100 for k in x]
        plt.plot(
            x, y,
            color = "darkorange",
            linewidth = 1,
            linestyle = "--",
            label = "Ideal success rate (continuous)"
        )

        plt.title(f"Grover's Algorithm Success Rate (N={n}, {CONFIDENCE*100:.0f}% CI)")
        plt.xlabel("Number of Grover Iterations (k)")
        plt.ylabel("Success Rate (%)")
        plt.xticks(K)
        plt.ylim(0, 115)
        plt.legend()
        plt.grid(axis="y", alpha=0.4)
        plt.savefig(
            FIGURES_DIR / f"preliminaryResults_N{n}.png",
            dpi=300,
            bbox_inches="tight"
        )
        plt.close()

if __name__ == "__main__":
    results = preliminary()
    plotResults(results)