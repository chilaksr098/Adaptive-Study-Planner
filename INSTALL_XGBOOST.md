# XGBoost Installation Note

XGBoost requires the OpenMP library to function. If you encounter an error about `libomp.dylib` not being found, install it using Homebrew:

## macOS Installation

```bash
brew install libomp
```

After installing, restart your terminal and the XGBoost import should work.

## Alternative: Skip XGBoost for Testing

If you want to test the system without XGBoost, the ML model will use default predictions (0.5 probability) when the model file is not found. This allows you to test all other functionality.

## Verify Installation

After installing libomp, verify XGBoost works:

```bash
source venv/bin/activate
python3 -c "import xgboost; print('XGBoost installed successfully!')"
```

Then run the full verification:

```bash
python3 verify_setup.py
```

