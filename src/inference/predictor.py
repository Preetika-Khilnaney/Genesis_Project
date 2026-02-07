STATES = ["WILLING", "CONSTRAINED", "AVOIDANT"]

def predict(model, features, params):
    psi = model.forward(features, params)
    return {
        "psi": psi,
        "dominant_state": STATES[psi.argmax()]
    }
