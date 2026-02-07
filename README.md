# ArthaIQ (Genesis Backend)

Minimal steps to train and validate the QBEL behavior layer.

## Quick start

```powershell
python scripts/train_ai_layer.py
python scripts/train_qbel.py
python scripts/test_qbel_simple.py
```

## Notes
- `scripts/train_qbel.py` writes QBEL parameters to `data/processed/qbel_params.npy`
  and metadata (feature order + scaling) to `data/processed/qbel_meta.json`.
- `scripts/test_qbel_simple.py` runs a few example customers and prints the
  behavioral state distribution (WILLING/CONSTRAINED/AVOIDANT).
