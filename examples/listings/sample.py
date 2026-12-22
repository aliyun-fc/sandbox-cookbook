"""Fixed input for the remote interpreter. Run via main.py with REPLAY=1."""

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

plt.close("all")
import pandas as pd

prices = pd.read_csv("/tmp/data.csv").groupby("area").price.mean()
prices.plot.bar()
print(int(prices["North"]))
plt.tight_layout()
plt.savefig("/tmp/result.png")
plt.close("all")
