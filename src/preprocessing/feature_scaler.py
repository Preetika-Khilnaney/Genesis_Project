import numpy as np
from sklearn.preprocessing import MinMaxScaler

class FeatureScaler:
    def __init__(self):
        self.scaler = MinMaxScaler()

    def fit_transform(self, X):
        return self.scaler.fit_transform(X)

    def transform(self, X):
        return self.scaler.transform(X)
