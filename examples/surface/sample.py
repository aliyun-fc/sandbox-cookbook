"""Fixed input for the remote interpreter. Run via main.py with REPLAY=1."""

import matplotlib
import numpy as np

matplotlib.use("Agg")
import matplotlib.pyplot as plt

plt.close("all")
axis = np.linspace(-2, 2, 21)
x, y = np.meshgrid(axis, axis)
z = x * x + y * y
plt.axes(projection="3d").plot_surface(x, y, z, cmap="viridis")
print(int(z.max()))
plt.tight_layout()
plt.savefig("/tmp/result.png")
plt.close("all")
