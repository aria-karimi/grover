from qiskit import QuantumCircuit, QuantumRegister, ClassicalRegister
from qiskit.quantum_info import Operator
from qiskit_aer import AerSimulator
from math import log2, ceil
import numpy as np

class GroverExperiment(QuantumCircuit):
    def __init__(
            self,
            searchSpaceSize,
            markedItem,
            groverIteration,
            measurementShots
    ):
        self.searchSpaceSize = searchSpaceSize
        self.markedItem = markedItem
        self.groverIteration = groverIteration
        self.measurementShots = measurementShots
        self.numQubits = ceil(log2(searchSpaceSize)) + 1    # one extra qubit for the unitary oracle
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

    def run(self):
        if not self.data:  # if the circuit has not been built, build it
            self.buildCircuit()
        simulator = AerSimulator(
            # A different pseudorandom seed is generated for each simulation.
            # This prevents identical measurement distributions from always producing
            # identical counts due to reusing the same simulator seed.
            # Set NumPy's random seed in the caller for reproducibility.
            seed_simulator = np.random.randint(0, 2 ** 31)
        )
        counts = simulator.run(self, shots=self.measurementShots).result().get_counts()
        statistics = {
            int(bits, 2): count / self.measurementShots
            for bits, count in counts.items()
        }
        return statistics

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
        """
        def f(x):
            return 1 if x == format(self.markedItem, f"0{self.numQubits-1}b") else 0
        self.unitaryTransformation(f)

    def ug(self):
        """
        Unitary transformation for the function g:
        g(x) = 0 if x = |0...0>, g(x) = 1 otherwise.
        """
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