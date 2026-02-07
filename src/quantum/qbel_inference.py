import numpy as np
from qiskit import QuantumCircuit
from qiskit_aer import Aer
from qiskit.quantum_info import Statevector

from src.preprocessing.scaler import scale_features_with_params
from src.quantum.qbel_model import QBELModel


# ---------------------------------------------------------
# Behavioral state mapping
# ---------------------------------------------------------
BEHAVIOR_STATES = ["WILLING", "CONSTRAINED", "AVOIDANT"]


def _aggregate_behavior_probs(basis_probs):
    """
    Aggregates 2-qubit basis probabilities into behavioral states.

    |00>, |01>, |10>, |11>

    WILLING      = P(00) + P(01)
    CONSTRAINED  = P(01) + P(11)
    AVOIDANT     = P(10) + P(11)
    """
    p00 = basis_probs.get("00", 0.0)
    p01 = basis_probs.get("01", 0.0)
    p10 = basis_probs.get("10", 0.0)
    p11 = basis_probs.get("11", 0.0)

    psi = np.array([
        p00 + p01,  # WILLING
        p01 + p11,  # CONSTRAINED
        p10 + p11,  # AVOIDANT
    ])

    psi = psi / np.sum(psi)
    return psi


# ---------------------------------------------------------
# Circuit construction
# ---------------------------------------------------------
def _build_qbel_circuit(features, params):
    """
    Builds a 2-qubit QBEL circuit.

    Qubit 0 → Intent axis
    Qubit 1 → Capacity axis
    """
    qc = QuantumCircuit(2)

    # Feature encoding (RY rotations)
    qc.ry(np.pi * features[0], 0)
    qc.ry(np.pi * features[1], 1)

    # Entanglement (intent ↔ capacity correlation)
    qc.cx(0, 1)

    # Trainable parameters
    qc.ry(params[0], 0)
    qc.rz(params[1], 0)
    qc.ry(params[2], 1)
    qc.rz(params[3], 1)

    return qc


# ---------------------------------------------------------
# Public inference API
# ---------------------------------------------------------
def run_qbel_inference(features, trained_params, meta=None):
    """
    Runs QBEL inference for a single customer.

    Args:
        features        : np.ndarray, shape (>=2,)
        trained_params  : np.ndarray
        meta            : dict with feature_mins/feature_maxs, optional

    Returns:
        dict with:
        - basis_probs
        - psi
        - dominant_state
    """
    features = np.asarray(features, dtype=float)

    # Scale using training-time min/max if available
    if meta is not None and "feature_mins" in meta and "feature_maxs" in meta:
        features = scale_features_with_params(
            features,
            meta["feature_mins"],
            meta["feature_maxs"],
        )
    else:
        # Defensive clipping (fallback)
        features = np.clip(features, 0.0, 1.0)

    # Build circuit using the same model architecture as training
    n_layers = meta.get("n_layers", 2) if meta else 2
    model = QBELModel(n_qubits=2, n_layers=n_layers)
    probs = model.forward(features, trained_params)

    # Basis probabilities
    basis_probs = {
        "00": float(probs[0]),
        "01": float(probs[1]),
        "10": float(probs[2]),
        "11": float(probs[3]),
    }

    # Aggregate to behavioral states
    psi = model.aggregate_behavior(probs)
    dominant_state = BEHAVIOR_STATES[int(np.argmax(psi))]

    return {
        "basis_probs": basis_probs,
        "psi": psi.tolist(),
        "dominant_state": dominant_state,
    }
