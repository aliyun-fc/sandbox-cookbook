"""Fixed input for the remote interpreter. Run via main.py with REPLAY=1."""

import matplotlib
import numpy as np

matplotlib.use("Agg")
import matplotlib.pyplot as plt

plt.close("all")
x, y = np.random.default_rng(42).random((2, 100000))
inside = x * x + y * y <= 1
plt.scatter(x[:3000], y[:3000], c=inside[:3000], s=2)
plt.axis("equal")
print(f"{4 * inside.mean():.2f}")
plt.tight_layout()
plt.savefig("/tmp/result.png")
plt.close("all")
