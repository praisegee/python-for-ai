"""MLP on MNIST. 10 lines of model code; ~98% test accuracy in a minute.

Run:
    uv run python 07-tensorflow/practicals/01_mnist_basics.py
"""

from __future__ import annotations

import tensorflow as tf
from tensorflow.keras import callbacks, layers, models


def main() -> None:
    (X_train, y_train), (X_test, y_test) = tf.keras.datasets.mnist.load_data()
    X_train = X_train.astype("float32") / 255.0
    X_test = X_test.astype("float32") / 255.0

    model = models.Sequential([
        layers.Input(shape=(28, 28)),
        layers.Flatten(),
        layers.Dense(128, activation="relu"),
        layers.Dropout(0.2),
        layers.Dense(10, activation="softmax"),
    ])
    model.compile(
        optimizer=tf.keras.optimizers.Adam(1e-3),
        loss="sparse_categorical_crossentropy",
        metrics=["accuracy"],
    )
    model.summary()

    es = callbacks.EarlyStopping(patience=3, monitor="val_loss", restore_best_weights=True)
    model.fit(
        X_train, y_train,
        validation_split=0.1,
        epochs=20,
        batch_size=128,
        callbacks=[es],
        verbose=2,
    )

    test_loss, test_acc = model.evaluate(X_test, y_test, verbose=0)
    print(f"\ntest loss = {test_loss:.4f}  test acc = {test_acc:.4f}")


if __name__ == "__main__":
    main()
