"""Fixed input for the remote interpreter. Run via main.py with REPLAY=1."""

import matplotlib
import numpy as np

matplotlib.use("Agg")
import matplotlib.pyplot as plt

plt.close("all")
x, y = np.array([1, 2, 3, 4]), [5, 8, 11, 14]
slope, offset = np.polyfit(x, y, 1)
plt.scatter(x, y)
plt.plot(x, slope * x + offset)
print(round(slope))
plt.tight_layout()
plt.savefig("/tmp/result.png")
plt.close("all")
