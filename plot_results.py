import pandas as pd
import matplotlib.pyplot as plt

df = pd.read_csv("experiment_results.csv")

x = range(len(df))

# 1. Waiting Time
plt.figure(figsize=(9, 5))

plt.bar(
    [i - 0.2 for i in x],
    df["fixed_waiting"],
    width=0.4,
    label="Fixed-Time"
)

plt.bar(
    [i + 0.2 for i in x],
    df["adaptive_waiting"],
    width=0.4,
    label="Adaptive"
)

plt.xticks(x, df["scenario"])
plt.ylabel("Average Waiting Time (seconds)")
plt.xlabel("Traffic Scenario")
plt.title("Waiting Time: Fixed-Time vs Adaptive")
plt.legend()
plt.tight_layout()
plt.savefig("waiting_time_comparison.png", dpi=300)
plt.close()


# 2. Queue Length
plt.figure(figsize=(9, 5))

plt.bar(
    [i - 0.2 for i in x],
    df["fixed_queue"],
    width=0.4,
    label="Fixed-Time"
)

plt.bar(
    [i + 0.2 for i in x],
    df["adaptive_queue"],
    width=0.4,
    label="Adaptive"
)

plt.xticks(x, df["scenario"])
plt.ylabel("Average Queue Length (vehicles)")
plt.xlabel("Traffic Scenario")
plt.title("Queue Length: Fixed-Time vs Adaptive")
plt.legend()
plt.tight_layout()
plt.savefig("queue_length_comparison.png", dpi=300)
plt.close()


# 3. Throughput
plt.figure(figsize=(9, 5))

plt.bar(
    [i - 0.2 for i in x],
    df["fixed_throughput"],
    width=0.4,
    label="Fixed-Time"
)

plt.bar(
    [i + 0.2 for i in x],
    df["adaptive_throughput"],
    width=0.4,
    label="Adaptive"
)

plt.xticks(x, df["scenario"])
plt.ylabel("Vehicles Completed")
plt.xlabel("Traffic Scenario")
plt.title("Throughput: Fixed-Time vs Adaptive")
plt.legend()
plt.tight_layout()
plt.savefig("throughput_comparison.png", dpi=300)
plt.close()

print("Graphs created successfully.")