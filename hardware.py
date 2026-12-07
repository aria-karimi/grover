"""Submit and retrieve Grover hardware sweeps on IBM Quantum."""
from argparse import ArgumentParser
from getpass import getpass
from itertools import product
import json
import tomllib
from pathlib import Path
from uuid import uuid4
from qiskit import qpy
from qiskit.transpiler import generate_preset_pass_manager
from qiskit_ibm_runtime import QiskitRuntimeService
from qiskit_ibm_runtime.executor_sampler import Sampler
from grover import GroverExperiment
from theory import optimalIterations

FINDINGS = Path(__file__).resolve().parent / "Findings" / "QuantumHardware"

with open(Path(__file__).resolve().parent / "config.toml", "rb") as f:
    config = tomllib.load(f)

def saveJson(path, data):
    """Replace a JSON file after its contents have been written."""
    temporary = path.with_suffix(".tmp")
    temporary.write_text(json.dumps(data, indent = 4, default = str) + "\n")
    temporary.replace(path)

def connect():
    """Connect to the Open Plan instance using a hidden prompt."""
    return QiskitRuntimeService(
        token = getpass("IBM Quantum API key: "), instance = "open-instance"
    )

def compileSweep(N, backend):
    """Compile every marked item and iteration."""
    transpilation = config["transpilation"]
    compiler = generate_preset_pass_manager(
        backend = backend, optimization_level = transpilation["optimizationLevel"],
        seed_transpiler = transpilation["seed"]
    )
    circuits = []
    conditions = []
    for k, markedItem in product(range(2 * optimalIterations(N) + 1), range(N)):
        experiment = GroverExperiment(
            N, markedItem, k, config["hardware"]["shots"], gateBased = True
        )
        experiment.buildCircuit()
        circuits.append(compiler.run(experiment))
        conditions.append({"markedItem": markedItem, "groverIterations": k})
    return circuits, conditions

def submitSweep(N):
    """Compile for Kingston and submit one job."""
    directory = FINDINGS / f"N{N}"
    jobPath = directory / "job.json"
    if jobPath.exists():
        raise SystemExit(f"N={N} already has a job record. Use retrieve {N}.")
    backend = connect().backend(config["hardware"]["backend"])
    circuits, conditions = compileSweep(N, backend)
    calibration = backend.properties()
    # The tag lets retrieval recover a submission interrupted before the job ID was saved.
    jobTag = f"grover-e6-n{N}-{uuid4().hex[:4]}"
    options = {
        "max_execution_time": config["hardware"]["executionLimits"][str(N)],
        "environment": {"job_tags": [jobTag]}
    }
    record = {
        "jobId": None, "jobTag": jobTag,
        "backend": config["hardware"]["backend"],
        "searchSpaceSize": N,
        "shots": config["hardware"]["shots"],
        "optimizationLevel": config["transpilation"]["optimizationLevel"],
        "seedTranspiler": config["transpilation"]["seed"],
        "options": options, "conditions": conditions
    }
    sampler = Sampler(mode = backend, options = options)
    directory.mkdir(parents = True, exist_ok = True)
    # Reserve the job record before writing the exact circuits that will be sent.
    with jobPath.open("x") as f:
        json.dump(record, f, indent = 4)
        f.write("\n")
    try:
        with (directory / "circuits.qpy").open("wb") as f:
            qpy.dump(circuits, f)
        saveJson(directory / "calibration.json", {
            "configuration": backend.configuration().to_dict(),
            "transpilation": calibration.to_dict() if calibration is not None else None
        })
    except Exception as e:
        jobPath.unlink()
        raise e
    print(
        f"Submitting {len(circuits)} circuits for N={N} with {config['hardware']['shots']} shots each.",
        flush = True
    )
    job = sampler.run(circuits, shots = config["hardware"]["shots"])
    record["jobId"] = job.job_id()
    saveJson(jobPath, record)
    print(f"IBM job ID: {record['jobId']}")

def retrieveSweep(N):
    """Save the results and usage for an existing job."""
    directory = FINDINGS / f"N{N}"
    jobPath = directory / "job.json"
    if not jobPath.exists():
        raise SystemExit(f"N={N} has no submitted job.")
    record = json.loads(jobPath.read_text())
    service = connect()
    if record["jobId"] is None:
        matches = service.jobs(
            backend_name = record["backend"], job_tags = [record["jobTag"]]
        )
        if len(matches) != 1:
            raise SystemExit(f"Check IBM Workloads for tag {record['jobTag']}.")
        job = matches[0]
        record["jobId"] = job.job_id()
        saveJson(jobPath, record)
    else:
        job = service.job(record["jobId"])
    status = job.status()
    print(f"IBM job {record['jobId']}: {status}")
    if status not in ("DONE", "ERROR", "CANCELLED"):
        return
    metrics = job.metrics()
    record["status"] = status
    record["timestamps"] = metrics.get("timestamps", {})
    usage = metrics.get("usage", {})
    record["actualQpuSeconds"] = (
        job.usage() if usage.get("status", "pending") != "pending" else None
    )
    saveJson(jobPath, record)
    if status != "DONE":
        raise SystemExit(job.error_message() or f"The IBM job ended with status {status}.")
    results = []
    shots = record["shots"]
    for condition, result in zip(record["conditions"], job.result(), strict = True):
        counts = result.data.c.get_int_counts()
        if sum(counts.values()) != shots:
            raise ValueError(f"Unexpected shot count for k={condition['groverIterations']}.")
        results.append({
            "searchSpaceSize": N, "markedItem": condition["markedItem"],
            "groverIterations": condition["groverIterations"],
            "shots": shots, "counts": counts
        })
    saveJson(directory / "results.json", results)
    calibration = job.properties()
    if calibration is not None:
        calibrationPath = directory / "calibration.json"
        snapshots = json.loads(calibrationPath.read_text()) if calibrationPath.exists() else {}
        snapshots["execution"] = calibration.to_dict()
        saveJson(calibrationPath, snapshots)
    print(f"Saved {len(results)} conditions. QPU seconds: {record['actualQpuSeconds']}")

def main():
    actions = {"submit": submitSweep, "retrieve": retrieveSweep}
    parser = ArgumentParser(description = __doc__)
    parser.add_argument("action", choices = actions)
    parser.add_argument(
        "searchSpaceSize", type = int,
        choices = [int(N) for N in config["hardware"]["executionLimits"]]
    )
    arguments = parser.parse_args()
    actions[arguments.action](arguments.searchSpaceSize)

if __name__ == "__main__":
    main()