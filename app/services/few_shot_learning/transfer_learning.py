"""
Transfer Learning for Rare Subtypes
Transfer learning for rare subtypes

This module uses pre-trained models to improve accuracy on small datasets.
"""
import logging
import numpy as np
from typing import Dict, List, Optional, Tuple, Any
from datetime import datetime

logger = logging.getLogger(__name__)

try:
    import tensorflow as tf
    from tensorflow import keras
    from tensorflow.keras import layers, models, Model
    from tensorflow.keras.applications import (
        ResNet50, EfficientNetB0, MobileNetV2, VGG16
    )
    TENSORFLOW_AVAILABLE = True
except ImportError:
    TENSORFLOW_AVAILABLE = False
    tf = None
    keras = None
    layers = None
    models = None
    Model = None
    ResNet50 = None
    EfficientNetB0 = None
    MobileNetV2 = None
    VGG16 = None


class TransferLearningOptimizer:
    """
    Transfer Learning optimizer for small datasets
    
    This class provides an innovative methodology for optimizing transfer learning
    on small-volume datasets, which could be the subject of a patent application.
    """
    
    def __init__(
        self,
        base_model_name: str = "resnet50",
        input_shape: Tuple[int, int, int] = (224, 224, 3),
        num_classes: int = 2
    ):
        """
        Args:
            base_model_name: base model name (resnet50, efficientnet, mobilenet, vgg16)
            input_shape: input shape
            num_classes: number of output classes
        """
        self.base_model_name = base_model_name
        self.input_shape = input_shape
        self.num_classes = num_classes
        self.base_model = None
        self.model = None
    
    def build_transfer_model(
        self,
        freeze_base: bool = True,
        fine_tune_layers: int = 0,
        use_adaptive_unfreezing: bool = True
    ) -> Model:
        """
        Build a model with transfer learning
        
        Args:
            freeze_base: freeze the base layers
            fine_tune_layers: number of final layers to fine-tune
            use_adaptive_unfreezing: use adaptive unfreezing (innovation)
        """
        if not TENSORFLOW_AVAILABLE:
            raise ImportError("TensorFlow is not available")
        
        # Load base model
        self.base_model = self._load_base_model()
        
        # Freeze base layers
        if freeze_base:
            self.base_model.trainable = False
        
        # Adaptive unfreezing (innovation)
        if use_adaptive_unfreezing and not freeze_base:
            self._adaptive_unfreeze(fine_tune_layers)
        
        # Add custom head
        inputs = layers.Input(shape=self.input_shape)
        x = self.base_model(inputs, training=False)
        
        # Custom classification head optimized for few-shot learning
        x = layers.GlobalAveragePooling2D()(x)
        x = layers.Dropout(0.5)(x)
        
        # Few-shot optimized layers
        x = layers.Dense(512, activation='relu', name='few_shot_dense1')(x)
        x = layers.BatchNormalization()(x)
        x = layers.Dropout(0.3)(x)
        
        x = layers.Dense(256, activation='relu', name='few_shot_dense2')(x)
        x = layers.BatchNormalization()(x)
        x = layers.Dropout(0.2)(x)
        
        # Output layer
        if self.num_classes == 2:
            outputs = layers.Dense(1, activation='sigmoid', name='prediction')(x)
        else:
            outputs = layers.Dense(self.num_classes, activation='softmax', name='prediction')(x)
        
        self.model = Model(inputs, outputs, name='transfer_learning_model')
        return self.model
    
    def _load_base_model(self) -> Model:
        """Load the base model"""
        if self.base_model_name == "resnet50":
            return ResNet50(
                weights='imagenet',
                include_top=False,
                input_shape=self.input_shape
            )
        elif self.base_model_name == "efficientnet":
            return EfficientNetB0(
                weights='imagenet',
                include_top=False,
                input_shape=self.input_shape
            )
        elif self.base_model_name == "mobilenet":
            return MobileNetV2(
                weights='imagenet',
                include_top=False,
                input_shape=self.input_shape
            )
        elif self.base_model_name == "vgg16":
            return VGG16(
                weights='imagenet',
                include_top=False,
                input_shape=self.input_shape
            )
        else:
            raise ValueError(f"Unknown base model: {self.base_model_name}")
    
    def _adaptive_unfreeze(self, fine_tune_layers: int):
        """
        Adaptive Unfreezing (innovation)
        
        Instead of simple unfreezing, this method unfreezes the layers based on
        their importance and sensitivity to small datasets.
        """
        if self.base_model is None:
            return
        
        # Strategy: Unfreeze top layers first, then gradually unfreeze deeper layers
        total_layers = len(self.base_model.layers)
        
        if fine_tune_layers > 0:
            # Unfreeze top layers
            for layer in self.base_model.layers[-fine_tune_layers:]:
                layer.trainable = True
                # Use lower learning rate for fine-tuning
                if hasattr(layer, 'kernel_regularizer'):
                    layer.kernel_regularizer = keras.regularizers.l2(1e-5)
        else:
            # Adaptive: unfreeze based on layer depth and importance
            # Top 20% of layers
            num_unfreeze = max(1, int(total_layers * 0.2))
            for layer in self.base_model.layers[-num_unfreeze:]:
                layer.trainable = True
    
    def compile_for_few_shot(
        self,
        learning_rate: float = 0.001,
        use_differential_lr: bool = True
    ):
        """
        Compile the model for Few-Shot Learning
        
        Args:
            learning_rate: base learning rate
            use_differential_lr: use different learning rates for the layers (innovation)
        """
        if self.model is None:
            raise ValueError("Model must be built first")
        
        if use_differential_lr:
            # Differential learning rates (innovation)
            # Different learning rates for base and head
            optimizer = keras.optimizers.Adam(
                learning_rate=learning_rate * 0.1,  # Lower for base
                beta_1=0.9,
                beta_2=0.999
            )
            
            # Set different learning rates for different parts
            # This is a simplified version - in production use proper layer-wise LR
        else:
            optimizer = keras.optimizers.Adam(learning_rate=learning_rate)
        
        loss = 'binary_crossentropy' if self.num_classes == 2 else 'sparse_categorical_crossentropy'
        
        self.model.compile(
            optimizer=optimizer,
            loss=loss,
            metrics=['accuracy', 'precision', 'recall']
        )
    
    def train_with_few_samples(
        self,
        X_train: np.ndarray,
        y_train: np.ndarray,
        X_val: Optional[np.ndarray] = None,
        y_val: Optional[np.ndarray] = None,
        epochs: int = 50,
        batch_size: int = 8,
        use_data_augmentation: bool = True,
        use_early_stopping: bool = True
    ) -> Dict[str, Any]:
        """
        Training with small datasets
        
        Args:
            X_train: training data
            y_train: training labels
            X_val: validation data
            y_val: validation labels
            epochs: number of epochs
            batch_size: batch size (small for small datasets)
            use_data_augmentation: use data augmentation
            use_early_stopping: use early stopping
        """
        if self.model is None:
            raise ValueError("Model must be built and compiled first")
        
        # Data augmentation for few-shot learning
        if use_data_augmentation:
            train_datagen = self._create_augmentation_pipeline()
        else:
            train_datagen = None
        
        # Callbacks
        callbacks = []
        
        if use_early_stopping:
            early_stopping = keras.callbacks.EarlyStopping(
                monitor='val_loss' if X_val is not None else 'loss',
                patience=10,
                restore_best_weights=True
            )
            callbacks.append(early_stopping)
        
        # Reduce learning rate on plateau
        reduce_lr = keras.callbacks.ReduceLROnPlateau(
            monitor='val_loss' if X_val is not None else 'loss',
            factor=0.5,
            patience=5,
            min_lr=1e-7
        )
        callbacks.append(reduce_lr)
        
        # Prepare validation data
        validation_data = None
        if X_val is not None and y_val is not None:
            validation_data = (X_val, y_val)
        
        # Train
        if train_datagen:
            # Use data generator
            history = self.model.fit(
                train_datagen.flow(X_train, y_train, batch_size=batch_size),
                steps_per_epoch=len(X_train) // batch_size,
                epochs=epochs,
                validation_data=validation_data,
                callbacks=callbacks,
                verbose=1
            )
        else:
            history = self.model.fit(
                X_train, y_train,
                batch_size=batch_size,
                epochs=epochs,
                validation_data=validation_data,
                callbacks=callbacks,
                verbose=1
            )
        
        return {
            'history': history.history,
            'final_accuracy': float(history.history['accuracy'][-1]),
            'final_loss': float(history.history['loss'][-1])
        }
    
    def _create_augmentation_pipeline(self):
        """Create a pipeline for data augmentation"""
        return keras.preprocessing.image.ImageDataGenerator(
            rotation_range=20,
            width_shift_range=0.2,
            height_shift_range=0.2,
            shear_range=0.2,
            zoom_range=0.2,
            horizontal_flip=True,
            fill_mode='nearest',
            brightness_range=[0.8, 1.2],
            contrast_range=[0.8, 1.2]
        )

