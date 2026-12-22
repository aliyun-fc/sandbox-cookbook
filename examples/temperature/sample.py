"""Fixed input for the remote interpreter. Run via main.py with REPLAY=1."""

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

plt.close("all")
values = [12, 18, 21, 16]
plt.plot(values, marker="o")
plt.ylabel("Temperature (C)")
print(max(values) - min(values))
plt.tight_layout()
plt.savefig("/tmp/result.png")
plt.close("all")
