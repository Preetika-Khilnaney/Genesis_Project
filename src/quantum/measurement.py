import numpy as np

def aggregate_behavioral_probs(statevector):
    probs = np.abs(statevector.data) ** 2
    p00, p01, p10, p11 = probs

    psi = np.array([
        p00 + p01,  # WILLING
        p01 + p11,  # CONSTRAINED
        p10 + p11   # AVOIDANT
    ])

    return psi / psi.sum()
