import numpy as np
import matplotlib.pyplot as plt

# Dataset sizes
rows = np.array([100, 500, 1000, 2000, 5000, 8000, 10000], dtype=float)

# Linear expected processing time (ms)
processing_time = rows * 0.004  

# Flat re-identification risk (near zero)
risk_accuracy = np.full(len(rows), 0.50)

# ---- FIGURE 1 ----
plt.figure(figsize=(6, 4))
plt.plot(rows, processing_time, marker='o')
plt.xlabel("Dataset Size (Rows)")
plt.ylabel("Processing Time (ms)")
plt.title("Fig. 2. Time vs Number of Rows")
plt.grid(True)
plt.savefig("Fig2_Time_vs_Rows.png", dpi=300)  # <-- saves image
plt.close()

# ---- FIGURE 2 ----
plt.figure(figsize=(6, 4))
plt.plot(rows, risk_accuracy, marker='o')
plt.xlabel("Dataset Size (Rows)")
plt.ylabel("Re-identification Risk Accuracy")
plt.title("Fig. 3. Risk Accuracy vs Dataset Size")
plt.grid(True)
plt.savefig("Fig3_Risk_vs_Rows.png", dpi=300)  # <-- saves image
plt.close()

print("\n🎉 Figures successfully generated and saved as:")
print(" - Fig2_Time_vs_Rows.png")
print(" - Fig3_Risk_vs_Rows.png")
