"""Fixed input for the remote interpreter. Run via main.py with REPLAY=1."""

import matplotlib
import numpy as np

matplotlib.use("Agg")
import matplotlib.pyplot as plt

plt.close("all")
values = [13, 18, 23]
plt.plot([1, 2, 3], values, marker="o")
plt.axhline(np.mean(values), label="Mean", color="orange")
plt.legend()
print(int(np.mean(values)))
plt.tight_layout()
plt.savefig("/tmp/result.png")
plt.close("all")
