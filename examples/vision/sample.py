"""Fixed input for the remote interpreter. Run via main.py with REPLAY=1."""

import matplotlib
import numpy as np

matplotlib.use("Agg")
import matplotlib.pyplot as plt

plt.close("all")
labels, values = ["A", "B", "C"], [1, 9, 3]
plt.bar(labels, values)
print(labels[np.argmax(values)])
plt.tight_layout()
plt.savefig("/tmp/result.png")
plt.close("all")
