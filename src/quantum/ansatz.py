from qiskit.circuit import ParameterVector

def add_trainable_ansatz(qc, n_layers, n_qubits):
    params = ParameterVector("θ", n_layers * n_qubits)
    idx = 0

    for _ in range(n_layers):
        for q in range(n_qubits):
            qc.ry(params[idx], q)
            idx += 1
        qc.cx(0, 1)  # intent-capacity entanglement

    return params
