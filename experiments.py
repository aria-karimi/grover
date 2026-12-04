from pathlib import Path
import json
import tomllib
import numpy as np
from qiskit import transpile
from grover import GroverExperiment
from theory import optimalIterations

ROOT = Path(__file__).resolve().parent
with open(ROOT / "config.toml", "rb") as f:
    config = tomllib.load(f)

def runCondition(N, markedItem, k, shots, p, rng):
    """Execute a single experimental condition."""
    seedSimulator = int(rng.integers(0, 2 ** 31))
    experiment = GroverExperiment(
        N,
        markedItem,
        k,
        shots,
        gateBased = True
    )
    counts = experiment.run(
        seedSimulator = seedSimulator,
        rawCounts = True,
        p = p
    )
    print(f"N = {N:2d}, i = {markedItem:2d}, k = {k}, shots = {shots:5d}, p = {p:.3f}: Completed")
    return {
        "searchSpaceSize": N,
        "markedItem": markedItem,
        "groverIterations": k,
        "shots": shots,
        "depolarizingProbability": p,
        "seedSimulator": seedSimulator,
        "counts": counts
    }

def saveResults(directory, results):
    """Save experimental results."""
    with open(ROOT / "Findings" / directory / "results.json", "w") as f:
        json.dump(results, f, indent = 4)
    print(f"Completed {len(results)} experimental conditions.\n")

def runE1():
    """E1: Ideal search and theoretical validation."""
    print("E1: Ideal Search and Theoretical Validation")
    rng = np.random.default_rng(config["simulation"]["seed"])
    shots = max(config["measurement"]["shots"])
    results = []
    for N in config["search"]["searchSpaceSizes"]:
        for markedItem in range(N):
            for k in range(2 * optimalIterations(N) + 1):
                results.append(runCondition(N, markedItem, k, shots, 0.0, rng))
    saveResults("E1_Ideal", results)

def runE2():
    """E2: Finite-shot sampling."""
    print("E2: Finite-Shot Sampling")
    rng = np.random.default_rng([config["simulation"]["seed"], 2])
    results = []
    for N in config["search"]["searchSpaceSizes"]:
        kOpt = optimalIterations(N)
        for markedItem in range(N):
            for k in range(kOpt - 1, kOpt + 2):
                for shots in config["measurement"]["shots"]:
                    results.append(runCondition(N, markedItem, k, shots, 0.0, rng))
    saveResults("E2_Sampling", results)

def runE3():
    """E3: Noisy search."""
    print("E3: Noisy Search")
    rng = np.random.default_rng([config["simulation"]["seed"], 3])
    shots = max(config["measurement"]["shots"])
    results = []
    for N in config["search"]["searchSpaceSizes"]:
        kOpt = optimalIterations(N)
        for markedItem in range(N):
            for p in config["noise"]["depolarizingProbabilities"]:
                for k in range(2 * kOpt + 1):
                    results.append(runCondition(N, markedItem, k, shots, p, rng))
    saveResults("E3_Noise", results)

def runE4():
    """E4: Quantum circuit resource extraction."""
    print("E4: Quantum Circuit Resource Extraction")
    basisGates = config["transpilation"]["basisGates"]
    optimizationLevel = config["transpilation"]["optimizationLevel"]
    seedTranspiler = config["transpilation"]["seed"]
    shots = max(config["measurement"]["shots"])
    results = []
    for N in config["search"]["searchSpaceSizes"]:
        for markedItem in range(N):
            for k in range(2 * optimalIterations(N) + 1):
                experiment = GroverExperiment(
                    N,
                    markedItem,
                    k,
                    shots,
                    gateBased = True
                )
                experiment.buildCircuit()
                circuit = transpile(
                    experiment,
                    basis_gates = basisGates,
                    optimization_level = optimizationLevel,
                    seed_transpiler = seedTranspiler
                )
                circuit.remove_final_measurements(inplace = True)
                results.append({
                    "searchSpaceSize": N,
                    "markedItem": markedItem,
                    "groverIterations": k,
                    "numQubits": circuit.num_qubits,
                    "depth": circuit.depth(),
                    "gateCounts": dict(circuit.count_ops())
                })
                print(f"N = {N:2d}, i = {markedItem:2d}, k = {k}: Completed")
    saveResults("E4_Resources", results)

if __name__ == "__main__":
    runE1()
    runE2()
    runE3()
    runE4()