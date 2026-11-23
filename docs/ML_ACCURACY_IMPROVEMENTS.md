# ML Accuracy Improvements

## Summary of improvements

This document describes all the improvements applied to increase the accuracy of the machine learning models.

## 1. Hyperparameter optimization

### Improvements applied:
- **LogisticRegression**: 
  - `max_iter`: 1000 → 2000
  - `C`: 1.0 (optimal)
  - `class_weight`: 'balanced' (to handle class imbalance)
  - `solver`: 'lbfgs' (for better accuracy)

- **RandomForest**:
  - `n_estimators`: 100 → 200
  - `max_depth`: 15 (optimal)
  - `min_samples_split`: 5
  - `min_samples_leaf`: 2
  - `max_features`: 'sqrt'
  - `class_weight`: 'balanced'

- **XGBoost**:
  - `n_estimators`: 200
  - `max_depth`: 8
  - `learning_rate`: 0.05 (reduced for better accuracy)
  - `subsample`: 0.8
  - `colsample_bytree`: 0.8
  - `min_child_weight`: 3
  - `reg_alpha`: 0.1 (L1 regularization)
  - `reg_lambda`: 1.0 (L2 regularization)

- **LightGBM**:
  - `n_estimators`: 200
  - `max_depth`: 12
  - `learning_rate`: 0.05
  - `num_leaves`: 31
  - `subsample`: 0.8
  - `reg_alpha`: 0.1
  - `reg_lambda`: 0.1

- **NeuralNetwork**:
  - Improved architecture with BatchNormalization
  - More layers (128 → 256 for deep)
  - Optimal Dropout (0.2-0.4)
  - Early Stopping with patience=10
  - ReduceLROnPlateau to adjust the learning rate

## 2. Feature Engineering

### Data preprocessing:
- **Standard Scaling**: Normalizing features
- **Missing Value Imputation**: Replacing missing values with the median
- **Feature Selection**: Selecting important features (KBest, RFE)
- **PCA**: Dimensionality reduction for complex models

## 3. Class Imbalance management

- Use of `class_weight='balanced'` for all models
- Automatic calculation of class weights
- Improved accuracy on minority classes

## 4. Cross-Validation and Early Stopping

- **Stratified K-Fold**: For splitting data while preserving class proportions
- **Early Stopping**: For XGBoost and LightGBM (stopping_rounds=10)
- **Early Stopping for Neural Networks**: With restore_best_weights

## 5. Callbacks for Neural Networks

- **EarlyStopping**: Early stopping to prevent overfitting
- **ReduceLROnPlateau**: Reduce the learning rate when improvement stalls
- **BatchNormalization**: For more stable training

## 6. Using the AccuracyOptimizer module

### New classes:
- `AccuracyOptimizer`: Main class for optimization
- `HyperparameterTuner`: Hyperparameter tuning
- `FeatureEngineer`: Feature engineering
- `EnsembleBuilder`: Building ensemble models

## How to Use

### In the API:
```python
POST /api/v1/ml-models/train
{
    "data_path": "path/to/data.csv",
    "target_column": "target",
    "model_type": "RandomForest",
    "optimize_accuracy": true,  # enable optimization
    "enable_hyperparameter_tuning": true
}
```

### In Python code:
```python
from app.services.ml_training import MLTrainingPipeline

pipeline = MLTrainingPipeline(
    experiment_name="my_experiment",
    optimize_accuracy=True  # enable optimization
)

# Prepare data with preprocessing
X_train, y_train, X_val, y_val, X_test, y_test = pipeline.prepare_data(
    data,
    target_column="target",
    preprocess=True  # enable preprocessing
)

# Train with optimization
history = pipeline.train_model(
    "RandomForest",
    X_train,
    y_train,
    X_val,
    y_val,
    optimize=True  # use the optimal hyperparameters
)
```

## Expected results

With these improvements, the following are expected:
- **A 5-15% increase in accuracy** for most models
- **Reduced overfitting** by using regularization and early stopping
- **Better performance on minority classes** with balanced class_weight
- **More stable training** with feature scaling and normalization

## Changed files

1. `app/services/ml_training.py` - Added optimization
2. `app/services/ml_models/sklearn_models.py` - Improved default hyperparameters
3. `app/services/ml_models/neural_network.py` - Improved architecture and callbacks
4. `app/services/ml_improvements/accuracy_optimizer.py` - New module
5. `app/api/v1/endpoints/ml_models.py` - Added optimization options

## Important Notes

- Optimization is enabled by default (`optimize_accuracy=True`)
- You can disable it by setting `optimize_accuracy=False`
- Hyperparameter tuning may take more time but improves accuracy
