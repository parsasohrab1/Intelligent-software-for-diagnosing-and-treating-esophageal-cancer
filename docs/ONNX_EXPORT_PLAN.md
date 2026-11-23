# ONNX/TensorRT Export Plan — Why It Was Not Implemented in This Change

## Purpose of this document

Instead of a fake stub implementation for exporting models to ONNX/TensorRT, this document explains transparently:
1. What the current state of the code is with respect to ONNX/TensorRT,
2. Why a real implementation was not done in this change,
3. What steps are required for a real implementation in the future.

A previous audit determined that the file `app/services/realtime/edge_computing.py` already contains references and stubs to ONNX/TensorRT without a real implementation. The goal of this change is to **avoid repeating that same pattern** by adding yet another fake stub; for this reason, this document was written instead of code.

## 1. Current state of the code

In the file `app/services/realtime/edge_computing.py` there is the following direct quotation (lines 142 to 152):

```python
def _optimize_with_tensorrt(self, model: Any, model_format: str) -> Optional[Any]:
    """Optimize with TensorRT (NVIDIA Jetson)"""
    try:
        import tensorrt as trt
        # TensorRT optimization logic
        logger.info("Optimizing model with TensorRT")
        # Implementation would go here
        return model
    except ImportError:
        logger.warning("TensorRT not available")
        return None
```

Also in the same file, the `model_format` parameter mentions `"onnx"` as a permitted format in the docstring in several places (line 114: `model_format: model format (tensorflow, pytorch, onnx)`) and `use_tensorrt: True` is set in the Jetson device settings (line 64), but there is no real ONNX/TensorRT model export or loading logic in the code — only `# Implementation would go here`.

## 2. Why it was not implemented in this change

A direct inspection of the runtime environment (from the repository root) gave the following result:

```
$ python -c "import onnx; print('onnx version:', onnx.__version__)"
onnx version: 1.22.0
```

The `onnx` package is installed (version 1.22.0). But:

```
$ python -c "import skl2onnx"
Traceback (most recent call last):
  File "<string>", line 1, in <module>
ModuleNotFoundError: No module named 'skl2onnx'
```

```
$ python -c "import tensorrt"
Traceback (most recent call last):
  File "<string>", line 1, in <module>
ModuleNotFoundError: No module named 'tensorrt'
```

The `skl2onnx` and `tensorrt` packages are **not** installed. In addition:

- **There is no network access**: In this runtime environment, it is not possible to `pip install` `skl2onnx` or `tensorrt`.
- **Even if `tensorrt` were installed, there is no GPU in this environment** with which to actually build or test the TensorRT output (TensorRT works only on NVIDIA hardware).
- So even if export code had been written, real testing (exporting a real model, loading it, and comparing the output) would not have been possible in this environment — and writing such untested code is exactly the "fake stub" pattern that is meant to be avoided.

Result: adding export code in this situation would have either (a) produced an untested and potentially wrong stub, or (b) required installing packages that is not possible in this environment. For this reason, it was decided to document this plan instead of writing code.

## 3. Steps for a real implementation in the future

### 3.1 scikit-learn / XGBoost / LightGBM models

File: `app/services/ml_models/sklearn_models.py`

Existing classes: `LogisticRegressionModel`, `RandomForestModel`, `XGBoostModel`, `LightGBMModel` (all inherit from `BaseMLModel`).

- An `export_to_onnx(self, filepath: str)` method must be added to `BaseMLModel` or to each of these classes.
- Required package: `skl2onnx` (for `LogisticRegressionModel` and `RandomForestModel`); for `XGBoostModel` and `LightGBMModel`, `onnxmltools` or the dedicated XGBoost/LightGBM-to-ONNX conversion path must be used (these two libraries are not fully supported by `skl2onnx` and need separate investigation).
- These packages are not currently installed and must first be installed and tested.

### 3.2 Neural network model

File: `app/services/ml_models/neural_network.py`

Class: `NeuralNetworkModel` — based on a review of the file's imports (lines 9 to 16), this class uses **TensorFlow/Keras** (`import tensorflow as tf`, `from tensorflow import keras`), not PyTorch. This import is done optionally (try/except) and, in the absence of TensorFlow, an explicit `ImportError` is raised (line 41).

- Therefore, to export this model `tf2onnx` must be used (not `torch.onnx.export`, because the framework is not PyTorch).
- An `export_to_onnx(self, filepath: str)` method must be added to `NeuralNetworkModel` that converts the loaded Keras model (`self.model`) to ONNX with `tf2onnx.convert.from_keras`.
- The `tf2onnx` package is not currently installed.

### 3.3 Verification plan

After installing the required packages and implementing `export_to_onnx`:

1. Train a model on real/sample data.
2. Export the model to ONNX format with `export_to_onnx`.
3. Load the ONNX file with `onnxruntime.InferenceSession`.
4. On a held-out sample of the test data:
   - Get the prediction of the original model (sklearn/xgboost/lightgbm/keras).
   - Get the prediction of the ONNX model.
   - Compare the two outputs with `numpy.allclose` (or a similar criterion) and a specific tolerance (for example `atol=1e-4`).
5. The comparison result (match/mismatch and the size of the difference) must be recorded in the test report or the relevant PR.
6. For the TensorRT path (specific to `edge_computing.py`), real testing can be done only on hardware with an NVIDIA GPU (for example NVIDIA Jetson); without such hardware, the TensorRT path must not be marked as complete or tested.

## 4. Important warning

**Until the steps of section 3 have actually been implemented and tested according to the verification plan of section 3.3, the ONNX/TensorRT export capability must not be marked as "implemented" or "done" in any project document (README, UPDATE_SUGGESTIONS, PRODUCT_OPTIMIZATION_SUGGESTIONS, etc.).** The current state is the stub in `edge_computing.py` quoted in section 1, and it must continue to be treated as unfinished work (TODO).
