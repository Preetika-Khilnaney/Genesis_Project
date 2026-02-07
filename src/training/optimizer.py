# src/training/optimizer.py

from qiskit_algorithms.optimizers import SPSA, COBYLA

def get_optimizer(name: str, maxiter: int):
    if name.upper() == "SPSA":
        return SPSA(maxiter=maxiter)
    return COBYLA(maxiter=maxiter)
