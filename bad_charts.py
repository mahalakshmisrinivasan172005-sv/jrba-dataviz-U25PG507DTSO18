"""The marketing agency's 3 charts for Thenkoodu Kaapi (2025). Run: python bad_charts.py
They are MISLEADING on purpose. Do not change this file – Task 2 asks you to redesign them in redesign.py."""
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

sales = pd.read_csv("data/daily_sales.csv", parse_dates=["date"])
os.makedirs("out", exist_ok=True)

# Bad chart 1 – "Weekends are a goldmine!"
daily = sales.groupby(["outlet", "date"])["revenue"].sum().reset_index()
daily["day_type"] = daily["date"].dt.dayofweek.map(lambda d: "Weekend" if d >= 5 else "Weekday")
avg = daily.groupby("day_type")["revenue"].mean()
fig, ax = plt.subplots(figsize=(6, 5))
ax.bar(avg.index, avg.values, color=["#d62728", "#2ca02c"])
ax.set_ylim(38000, avg.max() * 1.01)
for i, v in enumerate(avg.values):
    ax.text(i, v, f"{v:,.0f}", ha="center", va="bottom", color="#F0E442", fontweight="bold")
ax.set_title("Weekends are a GOLDMINE!")
fig.savefig("out/bad1.png", dpi=150)
plt.close(fig)

# Bad chart 2 – "Cold coffee has caught up with filter coffee!"
m = sales.assign(month=sales["date"].dt.strftime("%m")).pivot_table(
    index="month", columns="category", values="items", aggfunc="sum")
fig, ax = plt.subplots(figsize=(8, 5))
ax.plot(m.index, m["Filter Coffee"], color="#2ca02c", label="Filter Coffee")
ax.set_ylim(m["Filter Coffee"].min() * 0.97, m["Filter Coffee"].max() * 1.01)
ax2 = ax.twinx()
ax2.plot(m.index, m["Cold Coffee"], color="#d62728", label="Cold Coffee")
ax2.set_ylim(0, m["Cold Coffee"].max() * 1.05)
ax.set_title("Cold coffee has caught up with filter coffee!")
fig.savefig("out/bad2.png", dpi=150)
plt.close(fig)

# Bad chart 3 – "Where our money comes from"
city = sales.groupby("city")["revenue"].sum()
fig, ax = plt.subplots(figsize=(6, 6))
ax.pie(city.values, colors=plt.cm.jet([0.05, 0.3, 0.55, 0.75, 0.95]), startangle=40, shadow=True,
       explode=[0.06] * len(city))
ax.legend(city.index, loc="lower right", fontsize=7)
ax.set_title("Where our money comes from")
fig.savefig("out/bad3.png", dpi=150, bbox_inches="tight")
plt.close(fig)
print("Saved out/bad1.png, out/bad2.png and out/bad3.png")
