import numpy as np
from qiskit import QuantumCircuit
from qiskit.quantum_info import Statevector
from scipy.optimize import minimize


class QBELModel:
    """
    Quantum Behavioral Encoding Layer (QBEL)

    - 2 qubits: intent + capacity
    - Parameterized quantum circuit
    - Trained using classical optimizer (statevector simulation)
    """

    def __init__(self, n_qubits=2, n_layers=2, seed=42):
        self.n_qubits = n_qubits
        self.n_layers = n_layers
        self.rng = np.random.default_rng(seed)

        # Number of trainable parameters:
        # Each layer: RY + RZ per qubit
        self.n_params = 2 * n_qubits * n_layers

        # Initialize parameters
        self.params = self.rng.uniform(0, 2 * np.pi, self.n_params)

    # --------------------------------------------------
    # Circuit construction
    # --------------------------------------------------
    def _build_circuit(self, x, params):
        """
        Build parameterized quantum circuit for one sample.
        """
        qc = QuantumCircuit(self.n_qubits)

        # Feature encoding
        for i in range(self.n_qubits):
            angle = np.pi * x[i % len(x)]
            qc.ry(angle, i)

        # Trainable layers
        p = 0
        for _ in range(self.n_layers):
            for q in range(self.n_qubits):
                qc.ry(params[p], q)
                qc.rz(params[p + 1], q)
                p += 2

            # Entanglement
            qc.cx(0, 1)

        return qc

    # --------------------------------------------------
    # Forward pass
    # --------------------------------------------------
    def forward(self, x, params=None):
        """
        Returns basis state probabilities:
        [P00, P01, P10, P11]
        """
        if params is None:
            params = self.params

        qc = self._build_circuit(x, params)
        sv = Statevector.from_instruction(qc)
        probs = np.abs(sv.data) ** 2

        return probs

    # --------------------------------------------------
    # Aggregation into behavioral ψ
    # --------------------------------------------------
    @staticmethod
    def aggregate_behavior(probs):
        """
        Maps basis probabilities to:
        [WILLING, CONSTRAINED, AVOIDANT]
        """
        p00, p01, p10, p11 = probs

        willing = p00 + p01
        constrained = p01 + p11
        avoidant = p10 + p11

        psi = np.array([willing, constrained, avoidant])
        return psi / psi.sum()

    # --------------------------------------------------
    # Loss function (unsupervised)
    # --------------------------------------------------
    def _loss(self, params, X):
        """
        Encourages non-degenerate, high-entropy but structured ψ
        """
        loss = 0.0

        for x in X:
            probs = self.forward(x, params)
            psi = self.aggregate_behavior(probs)

            # Encourage confident but not collapsed distributions
            entropy = -np.sum(psi * np.log(psi + 1e-9))
            loss += entropy

        return loss / len(X)

    # --------------------------------------------------
    # Training loop
    # --------------------------------------------------
    def train(self, X, steps=50):
        """
        Trains PQC parameters using classical optimizer.
        """
        print("Optimizing quantum parameters...")

        result = minimize(
            fun=self._loss,
            x0=self.params,
            args=(X,),
            method="COBYLA",
            options={"maxiter": steps, "disp": True},
        )

        self.params = result.x
        return self.params
