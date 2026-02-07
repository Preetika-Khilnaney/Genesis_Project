import numpy as np
from sklearn.preprocessing import MinMaxScaler, RobustScaler

def scale_features(df, feature_cols, method='minmax'):
    """
    Scales selected numerical features to [0, 1] range.

    Parameters
    ----------
    df : DataFrame
        Input data
    feature_cols : list
        Column names to scale
    method : str
        Scaling method: 'minmax' or 'robust'
        'robust' is better for features with outliers

    Returns
    -------
    X_scaled : ndarray
        Scaled features in [0, 1] range
    """

    X = df[feature_cols].copy()

    # Fill missing values with column median
    for col in feature_cols:
        if col not in X.columns:
            X[col] = 0.0
        else:
            X[col] = X[col].fillna(X[col].median())

    if method == 'robust':
        # Use RobustScaler for features with outliers
        scaler = RobustScaler()
        X_scaled = scaler.fit_transform(X)
        # Clip to reasonable range and normalize to [0, 1]
        X_scaled = np.clip(X_scaled, -3, 3)  # Remove extreme outliers
        X_scaled = (X_scaled + 3) / 6  # Normalize to [0, 1]
    else:
        # Use MinMaxScaler (default)
        scaler = MinMaxScaler()
        X_scaled = scaler.fit_transform(X)

    # Final safety clip
    X_scaled = np.clip(X_scaled, 0.0, 1.0)

    return X_scaled

def scale_features_with_params(values, feature_mins, feature_maxs):
    """
    Scales a 1D feature vector using saved min/max parameters.
    Returns values clipped to [0, 1].
    """
    values = np.asarray(values, dtype=float)
    feature_mins = np.asarray(feature_mins, dtype=float)
    feature_maxs = np.asarray(feature_maxs, dtype=float)

    denom = np.where((feature_maxs - feature_mins) == 0, 1.0, (feature_maxs - feature_mins))
    scaled = (values - feature_mins) / denom
    return np.clip(scaled, 0.0, 1.0)
