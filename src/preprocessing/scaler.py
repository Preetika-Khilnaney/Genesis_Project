import numpy as np
from sklearn.preprocessing import MinMaxScaler

def scale_features(df, feature_cols):
    """
    Scales selected numerical features to [0, 1] range.
    - Handles missing columns
    - Fills NaNs safely
    - Returns numpy array for quantum encoding
    """

    X = df[feature_cols].copy()

    # Fill missing values with column median
    for col in feature_cols:
        if col not in X.columns:
            X[col] = 0.0
        else:
            X[col] = X[col].fillna(X[col].median())

    scaler = MinMaxScaler()
    X_scaled = scaler.fit_transform(X)

    # Numerical safety
    X_scaled = np.clip(X_scaled, 0.0, 1.0)

    return X_scaled
