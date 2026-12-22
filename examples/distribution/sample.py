"""Fixed input for the remote interpreter. Run via main.py with REPLAY=1."""

import matplotlib
import numpy as np

matplotlib.use("Agg")
import matplotlib.pyplot as plt

plt.close("all")
from statistics import mode

values = [2, 3, 3, 3, 4, 5]
plt.hist(values, bins=np.arange(1.5, 6.5))
print(mode(values))
plt.tight_layout()
plt.savefig("/tmp/result.png")
plt.close("all")
