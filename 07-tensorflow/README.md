# TensorFlow / Keras — Deep Learning for the Job Market

TensorFlow is the deep learning library you ship to production at companies that use AWS/GCP/Vertex AI. PyTorch dominates research. You should be comfortable in both, but if you have to pick one for employability across enterprise data teams, TF + Keras is the safer bet.

## The mental model

There are three Keras APIs and three things to understand underneath them.

### Three APIs

1. **Sequential** — a stack of layers, one input, one output. 80% of starter models.
2. **Functional** — a graph of layers. Multi-input, multi-output, branches. Most production CNNs and Transformers.
3. **Subclassing** (`class M(tf.keras.Model)`) — research style. Custom training loops, custom layers. Less common in production.

### Three under-the-hood ideas

- **Tensors** — multidim arrays just like NumPy, but with autodiff and GPU support. `tf.constant`, `tf.Variable`.
- **GradientTape** — records ops on tensors so you can call `tape.gradient(loss, vars)` and get derivatives back. Everything `model.fit` does, internally.
- **`tf.function`** — turns a Python function into a compiled graph. Big speedups, but it traces — Python control flow runs once, then the traced graph runs forever. Common source of bugs (e.g., printing inside a `tf.function`).

Eager execution is the default since TF 2.x. You see results immediately. You opt into graph mode via `@tf.function`.

## The four moving parts of a model

Every Keras model needs:

1. **Layers** — `Dense`, `Conv2D`, `LSTM`, `Embedding`, `BatchNormalization`, etc.
2. **Loss** — what the model is trying to minimize. `BinaryCrossentropy`, `CategoricalCrossentropy`, `MeanSquaredError`.
3. **Optimizer** — how it minimizes. `Adam` is the default; `SGD(momentum=0.9)` if Adam isn't behaving.
4. **Metrics** — what you watch during training. Not used for gradient updates.

```python
import tensorflow as tf
from tensorflow.keras import layers, models

model = models.Sequential([
    layers.Input(shape=(784,)),
    layers.Dense(128, activation="relu"),
    layers.Dropout(0.2),
    layers.Dense(10, activation="softmax"),
])
model.compile(
    optimizer=tf.keras.optimizers.Adam(1e-3),
    loss="sparse_categorical_crossentropy",
    metrics=["accuracy"],
)
model.fit(X_train, y_train, validation_split=0.1, epochs=10, batch_size=128)
```

## `tf.data` — the input pipeline that scales

When you read everything into a NumPy array and pass it to `fit`, you're a beginner. The production way:

```python
ds = (
    tf.data.Dataset.from_tensor_slices((X, y))
    .shuffle(buffer_size=10_000, seed=42)
    .batch(128)
    .prefetch(tf.data.AUTOTUNE)
)
model.fit(ds, epochs=10)
```

- `prefetch(AUTOTUNE)` overlaps the next batch's preparation with the current batch's training.
- `.map(fn, num_parallel_calls=tf.data.AUTOTUNE)` for preprocessing.
- `.cache()` if the dataset fits in memory and your preprocessing is expensive.

For huge datasets, write to TFRecord and stream from disk. `tf.data` is one of TF's biggest advantages over alternatives.

## Callbacks — control training without writing the loop

```python
from tensorflow.keras import callbacks as cb

cbs = [
    cb.EarlyStopping(patience=5, monitor="val_loss", restore_best_weights=True),
    cb.ModelCheckpoint("best.keras", save_best_only=True, monitor="val_loss"),
    cb.ReduceLROnPlateau(patience=2, factor=0.5),
    cb.TensorBoard(log_dir="logs/"),
]
model.fit(ds, epochs=100, validation_data=val_ds, callbacks=cbs)
```

`EarlyStopping` is non-negotiable. Always set `restore_best_weights=True`.

## Choosing an architecture

| Data type             | First model to try                                  |
|-----------------------|-----------------------------------------------------|
| Tabular               | Don't use a neural net. Use XGBoost/LightGBM.       |
| Images (small data)   | Transfer-learn a pretrained backbone (EfficientNet, ResNet50). Freeze, then fine-tune top layers. |
| Images (large data)   | Train from scratch or use a Vision Transformer.     |
| Text classification   | Fine-tune a pretrained transformer via Hugging Face — much easier than training from scratch. |
| Sequences (sensor)    | 1D Conv + GRU/LSTM, or a Transformer block.         |
| Tabular w/ embeddings | TabNet, or just keep using GBT.                     |

**The honest take:** if your problem is tabular and structured, scikit-learn / XGBoost almost always wins and trains in minutes. Reach for deep learning when your input is unstructured (images, audio, text) or when you have orders of magnitude more data than features.

## Custom training loops (when `fit` isn't enough)

```python
optimizer = tf.keras.optimizers.Adam(1e-3)
loss_fn = tf.keras.losses.BinaryCrossentropy()

@tf.function
def train_step(x, y):
    with tf.GradientTape() as tape:
        logits = model(x, training=True)
        loss = loss_fn(y, logits)
    grads = tape.gradient(loss, model.trainable_variables)
    optimizer.apply_gradients(zip(grads, model.trainable_variables))
    return loss

for epoch in range(EPOCHS):
    for x, y in train_ds:
        loss = train_step(x, y)
```

Use this for GANs, RL, multi-loss models, or any time `fit` becomes a fight.

## Saving and serving

```python
model.save("my_model.keras")           # native Keras 3 format, single file
loaded = tf.keras.models.load_model("my_model.keras")

# For TF Serving / TFLite, export SavedModel:
model.export("saved_model_dir/")
```

`.keras` is portable and supports custom objects. For mobile, convert to TFLite. For serving, `SavedModel` + `tf-serving` or Vertex AI Endpoints.

## Mixed precision and GPUs

```python
tf.keras.mixed_precision.set_global_policy("mixed_float16")
```

On modern NVIDIA GPUs, this often doubles throughput with no accuracy loss. Use it.

If you're training on CPU, expect slow. Even a free Colab GPU is a quantum leap.

## Common pitfalls

1. **Forgetting to set `training=False`** when calling the model at eval/inference — affects BatchNorm and Dropout.
2. **Reading the full dataset into RAM** — use `tf.data` and `prefetch`.
3. **Not normalizing inputs.** Neural nets hate inputs that aren't roughly zero-mean unit-variance.
4. **Overfitting tiny datasets** — when N is small, regularize hard or fine-tune a pretrained model instead.
5. **Confusing `sparse_categorical_crossentropy` (integer labels) and `categorical_crossentropy` (one-hot).** Wrong choice silently degrades the model.
6. **Training/validation leakage** — same as scikit-learn. Augmentation goes inside the training pipeline only.
7. **Watching only training loss** — always plot val loss too. The gap is the story.

## Problem-solving framing for DL projects

1. **What is the input modality?** Image, text, sequence, tabular? That picks the architecture.
2. **What is the smallest dataset that could possibly work?** Try it. If a 1k-sample subset doesn't move at all, your pipeline is broken.
3. **Overfit one batch first.** If your model can't memorize 32 samples, the model is broken before any data work matters.
4. **Add complexity incrementally.** Linear -> small MLP -> deeper -> regularize -> tune. Don't start with the biggest model.
5. **Compute budget honesty.** A 1% accuracy gain from 3 days of GPU time may be worth less than a feature you could ship.

## Self-tests

- Write the smallest possible MNIST classifier in 10 lines.
- Build a tf.data pipeline with shuffle, batch, and prefetch.
- Set up EarlyStopping and ModelCheckpoint and explain why both.
- Fine-tune a frozen pretrained CNN on a custom image dataset.
- Decide between `sparse_categorical_crossentropy` and `categorical_crossentropy` from a one-line peek at `y`.
- Explain what `@tf.function` does and when it would bite you.

## Practicals

1. `01_mnist_basics.py` — MLP on MNIST, the "hello world" of deep learning.
2. `02_cnn_transfer.py` — fine-tuning a pretrained CNN on a small image dataset (CIFAR-10 subset).
3. `03_custom_loop.py` — `GradientTape` custom training loop (drop-in equivalent to `fit`).

## Resources

- Official guide: https://www.tensorflow.org/guide
- Keras 3 docs: https://keras.io
- "Deep Learning with Python", 2nd ed. (François Chollet, author of Keras) — clear, pragmatic.
- "Hands-On ML" (Géron) — the back half is mostly TF/Keras with great examples.
- fast.ai videos (uses PyTorch but teaches *thinking* about DL, transfers cleanly).
