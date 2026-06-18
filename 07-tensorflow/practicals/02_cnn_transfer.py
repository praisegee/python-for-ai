"""Transfer learning on CIFAR-10 with a pretrained backbone.

Strategy: load MobileNetV2 with ImageNet weights, freeze it, train a small head,
then optionally unfreeze the top layers and fine-tune.

Run:
    uv run python 07-tensorflow/practicals/02_cnn_transfer.py
"""

from __future__ import annotations

import tensorflow as tf
from tensorflow.keras import callbacks, layers, models

IMG_SIZE = 96       # resize from 32 to satisfy the backbone's expectations
BATCH = 128


def make_datasets():
    (X_train, y_train), (X_test, y_test) = tf.keras.datasets.cifar10.load_data()
    y_train = y_train.squeeze()
    y_test = y_test.squeeze()

    def preprocess(x, y):
        x = tf.image.resize(x, (IMG_SIZE, IMG_SIZE))
        x = tf.keras.applications.mobilenet_v2.preprocess_input(tf.cast(x, tf.float32))
        return x, y

    train_ds = (
        tf.data.Dataset.from_tensor_slices((X_train, y_train))
        .shuffle(10_000, seed=42)
        .map(preprocess, num_parallel_calls=tf.data.AUTOTUNE)
        .batch(BATCH)
        .prefetch(tf.data.AUTOTUNE)
    )
    test_ds = (
        tf.data.Dataset.from_tensor_slices((X_test, y_test))
        .map(preprocess, num_parallel_calls=tf.data.AUTOTUNE)
        .batch(BATCH)
        .prefetch(tf.data.AUTOTUNE)
    )
    return train_ds, test_ds


def build_model() -> tf.keras.Model:
    backbone = tf.keras.applications.MobileNetV2(
        input_shape=(IMG_SIZE, IMG_SIZE, 3),
        include_top=False,
        weights="imagenet",
    )
    backbone.trainable = False                       # freeze for stage 1

    inputs = layers.Input(shape=(IMG_SIZE, IMG_SIZE, 3))
    x = backbone(inputs, training=False)
    x = layers.GlobalAveragePooling2D()(x)
    x = layers.Dropout(0.2)(x)
    outputs = layers.Dense(10, activation="softmax")(x)
    return models.Model(inputs, outputs)


def main() -> None:
    train_ds, test_ds = make_datasets()
    model = build_model()

    # Stage 1: train the head only.
    model.compile(
        optimizer=tf.keras.optimizers.Adam(1e-3),
        loss="sparse_categorical_crossentropy",
        metrics=["accuracy"],
    )
    es = callbacks.EarlyStopping(patience=3, monitor="val_loss", restore_best_weights=True)
    print("--- stage 1: frozen backbone ---")
    model.fit(train_ds, validation_data=test_ds, epochs=5, callbacks=[es], verbose=2)

    # Stage 2: unfreeze top of backbone and fine-tune with a small LR.
    print("\n--- stage 2: fine-tune top layers ---")
    backbone = model.layers[1]
    backbone.trainable = True
    for layer in backbone.layers[:-30]:
        layer.trainable = False
    model.compile(
        optimizer=tf.keras.optimizers.Adam(1e-5),
        loss="sparse_categorical_crossentropy",
        metrics=["accuracy"],
    )
    model.fit(train_ds, validation_data=test_ds, epochs=5, callbacks=[es], verbose=2)

    loss, acc = model.evaluate(test_ds, verbose=0)
    print(f"\nfinal test acc = {acc:.4f}")


if __name__ == "__main__":
    main()
