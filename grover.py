from qiskit import QuantumCircuit, QuantumRegister, ClassicalRegister, transpile
from qiskit.circuit.library import get_standard_gate_name_mapping
from qiskit_aer.noise import NoiseModel, depolarizing_error
from qiskit.quantum_info import Operator
from qiskit_aer import AerSimulator
from math import log2, ceil
import numpy as np
from pathlib import Path
import tomllib

with open(Path(__file__).resolve().parent / "config.toml", "rb") as f:
    config = tomllib.load(f)

def createNoiseModel(p):
    """Create a gate-level depolarizing noise model."""
    if not 0 <= p <= 1:
        raise ValueError("Depolarization parameter must be between 0 and 1.")
    basisGates = config["transpilation"]["basisGates"]
    noiseModel = NoiseModel(basis_gates=basisGates)
    standardGates = get_standard_gate_name_mapping()
    for gate in basisGates:
        if gate == "rz":    # Virtual Z rotations are assumed noiseless
            continue
        numQubits = standardGates[gate].num_qubits
        noiseModel.add_all_qubit_quantum_error(
            depolarizing_error(p, numQubits),
            gate
        )
    return noiseModel

class GroverExperiment(QuantumCircuit):
    def __init__(
            self,
            searchSpaceSize,
            markedItem,
            groverIteration,
            measurementShots,
            gateBased=False,
    ):
        self.searchSpaceSize = searchSpaceSize
        self.markedItem = markedItem
        self.groverIteration = groverIteration
        self.measurementShots = measurementShots
        self.numQubits = ceil(log2(searchSpaceSize)) + 1    # one extra qubit for the unitary oracle
        self.gateBased = gateBased
        super().__init__(
            QuantumRegister(    # one quantum register for the qubits
                self.numQubits,
                name="q"
            ),
            ClassicalRegister(  # one classical register for the measurement
                self.numQubits-1,
                name="c"
            ),
            name = f"""
            GroverExperiment_
            N:{searchSpaceSize}_
            i:{markedItem}_
            k:{groverIteration}_
            s:{measurementShots}
            """.replace("\n", "").replace(" ", "")
        )

    def run(self, seedSimulator = None, rawCounts = False, p = 0.0):
        if not 0 <= p <= 1:
            raise ValueError("Depolarization parameter must be between 0 and 1.")
        if p > 0 and not self.gateBased:
            raise ValueError("Gate-level noise requires a gate-based circuit.")
        if not self.data:
            self.buildCircuit()
        if seedSimulator is None:
            seedSimulator = int(np.random.randint(0, 2 ** 31))
        simulator = AerSimulator(
            seed_simulator = seedSimulator
        ) if p == 0 else AerSimulator(
            method = "density_matrix",
            seed_simulator = seedSimulator,
            noise_model = createNoiseModel(p)
        )
        basisGates = config["transpilation"]["basisGates"]
        optimizationLevel = config["transpilation"]["optimizationLevel"]
        seedTranspiler = config["transpilation"]["seed"]
        circuit = self if not self.gateBased else transpile(
            self,
            basis_gates = basisGates,
            optimization_level = optimizationLevel,
            seed_transpiler = seedTranspiler
        )
        counts = simulator.run(
            circuit,
            shots=self.measurementShots
        ).result().get_counts()
        counts = {
            int(bits, 2): count
            for bits, count in counts.items()
        }
        return counts if rawCounts else {
            # For compatibility with the preliminary study
            item: count / self.measurementShots
            for item, count in counts.items()
        }

    def buildCircuit(self):
        if self.data:  # if the circuit has already been built, do not rebuild it
            return
        # Initialize the last qubit to |-> state
        # All qubits are initialized to |0> by default
        self.x(self.numQubits - 1)  # flip the last qubit to |1>
        self.h(self.numQubits - 1)  # H|1> = |->
        # Prepare a uniform superposition of all possible states for the first n-1 qubits
        self.h(range(self.numQubits - 1))
        # For each iteration, apply the phase inversion and reflection about the mean
        for _ in range(self.groverIteration):
            self.phaseInversion()
            self.reflectionAboutTheMean()
        # Measure the first n-1 qubits
        self.measure(
            range(self.numQubits - 1),
            range(self.numQubits - 1)[::-1]    # reversing due to qiskit convention
        )

    def unitaryTransformation(self, f):
        """
        Unitary transformation for an arbitrary function f: {0,1}^n -> {0,1}
        f is a function that takes a bitstring and returns 0 or 1.
        The length of the input bitstring is one less than the number of qubits in the circuit.
        The unitary transformation is defined as:
        uf|x>|y> = |x>|y XOR f(x)> where |y> is the last qubit in the circuit.
        """
        size = 2 ** self.numQubits
        matrix = np.zeros((size, size))
        for column in range(size):
            bitstring = format(column, f"0{self.numQubits}b")
            inputBitstring = bitstring[:-1]  # all bits except the last one
            functionValue = f(inputBitstring)
            y = int(bitstring[-1])  # last bit
            outputBitstring = inputBitstring + str(y ^ functionValue)
            row = int(outputBitstring, 2)
            matrix[row, column] = 1
        self.unitary(
            Operator(matrix),
            list(range(self.numQubits))[::-1], # in qiskit convention q0 is the rightmost qubit
            label=f"u{f.__name__}"
        )

    def uf(self):
        """
        Unitary transformation for the function f:
        f(x) = 1 if x = markedItem, f(x) = 0 otherwise.
        Two implementations are provided: one using a gate-based approach,
        and one using the unitary transformation method.
        """
        markedBitstring = format(self.markedItem, f"0{self.numQubits-1}b")
        if self.gateBased:
            self.flipAuxiliary(markedBitstring)
        else:
            def f(x):
                return 1 if x == markedBitstring else 0
            self.unitaryTransformation(f)

    def ug(self):
        """
        Unitary transformation for the function g:
        g(x) = 0 if x = |0...0>, g(x) = 1 otherwise.
        Two implementations are provided: one using a gate-based approach,
        and one using the unitary transformation method.
        """
        if self.gateBased:
            self.x(self.numQubits - 1)
            self.flipAuxiliary("0" * (self.numQubits - 1))
        else:
            def g(x):
                return 0 if x == "0" * (self.numQubits - 1) else 1
            self.unitaryTransformation(g)

    def reflectionAboutTheMean(self):
        """Reflect the state about the mean."""
        self.h(range(self.numQubits - 1))
        self.ug()   # this assumes that the last qubit is initialized to |->
                    # i.e. input: |psi> = |x>|->.
        self.h(range(self.numQubits - 1))

    def phaseInversion(self):
        """Invert the phase of the marked item."""
        self.uf()   # phase inversion is the same operation as uf,
                    # given that the last qubit is initialized to |->.
                    # i.e. input: |psi> = |x>|->

    def flipAuxiliary(self, bitstring: str):
        """
        Flip the auxiliary qubit if the search register matches bitstring.
        This function is used to construct unitary transformations
        for arbitrary functions f: {0,1}^n -> {0,1}.
        """
        zeroQubits = [i for i, bit in enumerate(bitstring) if bit == "0"]
        if zeroQubits:
            self.x(zeroQubits)
        self.mcx(
            list(range(self.numQubits - 1)),
            self.numQubits - 1
        )
        if zeroQubits:
            self.x(zeroQubits)