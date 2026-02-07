import numpy as np
from qiskit import QuantumCircuit

def encode_features(qc: QuantumCircuit, features):
    """
    RY → intent amplitude
    RZ → capacity phase modulation
    """
    qc.ry(np.pi * features[0], 0)
    qc.ry(np.pi * features[1], 1)

    if len(features) > 2:
        qc.rz(np.pi * features[2], 0)
        qc.rz(np.pi * features[3], 1)
