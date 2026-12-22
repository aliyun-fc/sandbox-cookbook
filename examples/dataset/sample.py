"""Fixed input for the remote interpreter. Run via main.py with REPLAY=1."""

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

plt.close("all")
import pandas as pd

sales = pd.read_csv("/tmp/data.csv")
plt.bar(sales.day, sales.units)
print(sales.units.sum())
plt.tight_layout()
plt.savefig("/tmp/result.png")
plt.close("all")
