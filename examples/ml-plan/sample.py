"""Fixed input for the remote interpreter. Run via main.py with REPLAY=1."""

import matplotlib
import numpy as np

matplotlib.use("Agg")
import matplotlib.pyplot as plt

plt.close("all")
x, y = [1, 2, 3], [600, 900, 1200]
predict = np.poly1d(np.polyfit(x, y, 1))
plt.scatter(x, y)
plt.plot([1, 4], predict([1, 4]))
plt.scatter([4], [predict(4)], label="Prediction")
plt.legend()
print(round(predict(4)))
plt.tight_layout()
plt.savefig("/tmp/result.png")
plt.close("all")
