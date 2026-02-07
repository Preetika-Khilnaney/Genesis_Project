import numpy as np
from .loss import kl_divergence

class QBELTrainer:
    def __init__(self, model, optimizer):
        self.model = model
        self.optimizer = optimizer

    def train(self, X, y):
        def objective(params):
            loss = 0
            for xi, yi in zip(X, y):
                pred = self.model.forward(xi, params)
                loss += kl_divergence(yi, pred)
            return loss / len(X)

        init = np.random.uniform(0, 2*np.pi, len(self.model.params))
        result = self.optimizer.minimize(objective, init)
        return result.x
