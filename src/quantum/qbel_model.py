import numpy as np
from qiskit import QuantumCircuit
from qiskit.quantum_info import Statevector
from scipy.optimize import minimize


def create_behavioral_labels(df):
    """
    Create supervised labels based on behavioral signals.
    Returns ψ distributions [P_willing, P_constrained, P_avoidant]
    """
    labels = []

    for _, row in df.iterrows():
        # Extract behavioral signals
        response_rate = row.get('response_rate', 0.5)
        broken_ptp = row.get('broken_ptp_count_90d', 0)
        dpd = row.get('current_dpd', 0)
        on_time_ratio = row.get('on_time_payment_ratio_12m', 0.5)
        payment_volatility = row.get('payment_volatility_index', 0.5)

        # Initialize probabilities
        p_willing = 0.0
        p_constrained = 0.0
        p_avoidant = 0.0

        # Willing indicators
        if response_rate > 0.7 and broken_ptp < 2 and on_time_ratio > 0.7:
            p_willing = 0.8
            p_constrained = 0.15
            p_avoidant = 0.05

        # Constrained indicators (wants to pay but struggling)
        elif response_rate > 0.4 and broken_ptp >= 1 and dpd > 7:
            p_willing = 0.2
            p_constrained = 0.65
            p_avoidant = 0.15

        # Avoidant indicators (not responding, not keeping promises)
        elif response_rate < 0.3 or (broken_ptp >= 3 and response_rate < 0.5):
            p_willing = 0.1
            p_constrained = 0.2
            p_avoidant = 0.7

        # Mixed signals
        else:
            # Use linear interpolation based on response rate
            if response_rate > 0.5:
                p_willing = 0.5
                p_constrained = 0.35
                p_avoidant = 0.15
            else:
                p_willing = 0.2
                p_constrained = 0.4
                p_avoidant = 0.4

        # Normalize
        total = p_willing + p_constrained + p_avoidant
        psi = np.array([p_willing, p_constrained, p_avoidant]) / total
        labels.append(psi)

    return np.array(labels)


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
        Uses enhanced encoding that amplifies behavioral signal differences.
        """
        qc = QuantumCircuit(self.n_qubits)

        # Enhanced feature encoding with stronger rotations
        # Scale features to use more of the rotation range
        for i in range(min(self.n_qubits, len(x))):
            # Use full 2π range for better separation
            angle = 2 * np.pi * x[i]
            qc.ry(angle, i)

        # Add additional feature-dependent rotations
        if len(x) > 2:
            # Use additional features for Z rotations
            for i in range(min(self.n_qubits, len(x) - 2)):
                angle = 2 * np.pi * x[i + 2]
                qc.rz(angle, i)

        # Trainable layers with stronger entanglement
        p = 0
        for layer in range(self.n_layers):
            # Trainable rotations
            for q in range(self.n_qubits):
                qc.ry(params[p], q)
                qc.rz(params[p + 1], q)
                p += 2

            # Enhanced entanglement pattern
            if self.n_qubits >= 2:
                qc.cx(0, 1)
                # Add reverse entanglement for richer interaction
                qc.cx(1, 0)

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
    # Loss function (supervised with KL divergence)
    # --------------------------------------------------
    def _loss_supervised(self, params, X, y_labels):
        """
        Supervised loss using KL divergence between predicted and target ψ
        """
        total_loss = 0.0

        for x, y_target in zip(X, y_labels):
            probs = self.forward(x, params)
            psi_pred = self.aggregate_behavior(probs)

            # KL divergence: D_KL(target || predicted)
            kl_loss = np.sum(y_target * np.log((y_target + 1e-9) / (psi_pred + 1e-9)))
            total_loss += kl_loss

        return total_loss / len(X)

    # --------------------------------------------------
    # Loss function (unsupervised - fallback)
    # --------------------------------------------------
    def _loss(self, params, X):
        """
        Encourages diverse, non-degenerate behavioral distributions
        with good separation between different customer profiles
        """
        loss = 0.0
        psi_vectors = []

        for x in X:
            probs = self.forward(x, params)
            psi = self.aggregate_behavior(probs)
            psi_vectors.append(psi)

            # Encourage non-collapsed distributions (high entropy)
            entropy = -np.sum(psi * np.log(psi + 1e-9))

            # Penalize uniform distributions (want clear dominant states)
            uniformity = -np.var(psi)

            # Combined loss
            loss += -entropy + 0.5 * uniformity

        # Encourage diversity across the portfolio
        psi_array = np.array(psi_vectors)
        portfolio_variance = np.mean(np.var(psi_array, axis=0))

        # Want high variance across portfolio (different customers → different states)
        loss -= portfolio_variance

        return loss / len(X)

    # --------------------------------------------------
    # Training loop
    # --------------------------------------------------
    def train(self, X, steps=50, y_labels=None, method='COBYLA'):
        """
        Trains PQC parameters using classical optimizer.

        Parameters
        ----------
        X : array-like
            Training features
        steps : int
            Maximum optimization iterations
        y_labels : array-like, optional
            Target ψ distributions for supervised learning
            Shape: (n_samples, 3) for [P_willing, P_constrained, P_avoidant]
        method : str
            Optimization method ('COBYLA', 'SLSQP', 'Powell')
        """
        print(f"Optimizing quantum parameters ({steps} steps)...")

        if y_labels is not None:
            print("Using SUPERVISED training with behavioral labels")
            result = minimize(
                fun=self._loss_supervised,
                x0=self.params,
                args=(X, y_labels),
                method=method,
                options={"maxiter": steps, "disp": True},
            )
        else:
            print("Using UNSUPERVISED training")
            result = minimize(
                fun=self._loss,
                x0=self.params,
                args=(X,),
                method=method,
                options={"maxiter": steps, "disp": True},
            )

        self.params = result.x

        # Print training summary
        print(f"\nTraining complete!")
        print(f"Final loss: {result.fun:.6f}")
        print(f"Optimization status: {result.message}")

        return self.params
