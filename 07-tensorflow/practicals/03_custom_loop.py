"""A custom training loop with GradientTape — equivalent to model.fit().

Useful when you need to:
  - log custom things per step
  - implement non-standard losses (GANs, RL)
  - learn what fit() is doing under the hood

Run:
    uv run python 07-tensorflow/practicals/03_custom_loop.py
"""

from __future__ import annotations

import tensorflow as tf
from tensorflow.keras import layers, models


def build_model() -> tf.keras.Model:
    return models.Sequential([
        layers.Input(shape=(28, 28)),
        layers.Flatten(),
        layers.Dense(128, activation="relu"),
        layers.Dropout(0.2),
        layers.Dense(10),                 # logits, NOT softmax — paired with from_logits=True
    ])


def main() -> None:
    (X_train, y_train), (X_test, y_test) = tf.keras.datasets.mnist.load_data()
    X_train = X_train.astype("float32") / 255.0
    X_test = X_test.astype("float32") / 255.0

    BATCH = 128
    train_ds = (
        tf.data.Dataset.from_tensor_slices((X_train, y_train))
        .shuffle(10_000, seed=42).batch(BATCH).prefetch(tf.data.AUTOTUNE)
    )
    test_ds = (
        tf.data.Dataset.from_tensor_slices((X_test, y_test))
        .batch(BATCH).prefetch(tf.data.AUTOTUNE)
    )

    model = build_model()
    loss_fn = tf.keras.losses.SparseCategoricalCrossentropy(from_logits=True)
    optimizer = tf.keras.optimizers.Adam(1e-3)
    train_acc = tf.keras.metrics.SparseCategoricalAccuracy()
    val_acc = tf.keras.metrics.SparseCategoricalAccuracy()

    @tf.function
    def train_step(x, y):
        with tf.GradientTape() as tape:
            logits = model(x, training=True)
            loss = loss_fn(y, logits)
        grads = tape.gradient(loss, model.trainable_variables)
        optimizer.apply_gradients(zip(grads, model.trainable_variables))
        train_acc.update_state(y, logits)
        return loss

    @tf.function
    def val_step(x, y):
        logits = model(x, training=False)
        val_acc.update_state(y, logits)

    EPOCHS = 5
    for epoch in range(1, EPOCHS + 1):
        train_acc.reset_state(); val_acc.reset_state()
        running_loss = 0.0; n = 0
        for x, y in train_ds:
            loss = train_step(x, y)
            running_loss += float(loss); n += 1
        for x, y in test_ds:
            val_step(x, y)
        print(
            f"epoch {epoch:2d}  "
            f"loss={running_loss / n:.4f}  "
            f"train_acc={float(train_acc.result()):.4f}  "
            f"val_acc={float(val_acc.result()):.4f}"
        )


if __name__ == "__main__":
    main()
