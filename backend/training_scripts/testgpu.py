import tensorflow as tf
print(f"TensorFlow Version: {tf.__version__}")
print(f"GPUs Available: {len(tf.config.list_physical_devices('GPU'))}")

# output:
# TensorFlow Version: 2.10.x
# GPUs Available: 1 (or more)