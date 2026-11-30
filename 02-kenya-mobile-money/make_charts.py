"""Cover chart for the case study, from the same CSV as the workbook.

    python make_charts.py
"""
import os
import sys

import pandas as pd

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import chartstyle as cs  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import matplotlib.dates as mdates  # noqa: E402

os.chdir(os.path.dirname(os.path.abspath(__file__)))
df = pd.read_csv("data/cbk-mobile-payments.csv")
df.columns = ["year", "month", "agents", "accounts_m", "volume_m", "value_bn"]
df["date"] = pd.to_datetime(df.year.astype(str) + "-" + df.month, format="%Y-%B")
df = df.sort_values("date")
df["per_agent"] = df.value_bn * 1000 / df.agents  # KSh million per agent per month
d = df[df.date >= "2016-01-01"]

# Like-for-like comparison: January to the latest month, 2023 vs 2026.
LAST = df.date.max()
ja = df[df.date.dt.month <= LAST.month].groupby("year").agg(agents=("agents", "mean"), value=("value_bn", "sum"),
                                                    per_agent=("per_agent", "mean"))
agents_chg = ja.agents[2026] / ja.agents[2023] - 1
value_chg = ja.value[2026] / ja.value[2023] - 1
pa_chg = ja.per_agent[2026] / ja.per_agent[2023] - 1
print(f"Jan-{LAST:%b} 2023 -> 2026: agents {agents_chg:+.0%}, value {value_chg:+.0%}, per agent {pa_chg:+.0%}")

fig = plt.figure(figsize=(16, 9))
ax = fig.add_axes([0.06, 0.12, 0.56, 0.62])
ax.plot(d.date, d.per_agent, color=cs.ACCENT, lw=2.4)
ax.set_ylim(0, d.per_agent.max() * 1.1)
ax.yaxis.grid(True, color=cs.GRID)
ax.set_axisbelow(True)
ax.xaxis.set_major_locator(mdates.YearLocator(2))
ax.xaxis.set_major_formatter(mdates.DateFormatter("%Y"))
ax.set_ylabel("KSh million per agent per month")
last = d.iloc[-1]
ax.annotate(f"{last.per_agent:.2f}m\n{last.date:%b %Y}", (last.date, last.per_agent),
            xytext=(10, -4), textcoords="offset points", fontsize=13, ha="left", va="center")
cs.title(fig, f"Kenya's mobile money agents grew {agents_chg:.0%} in three years.\n"
              f"The cash they handle grew {value_chg:.0%}.", None)
fig.text(0.06, 0.78, "Cash deposited and withdrawn at agents, divided by active agents", fontsize=15,
         color=cs.MUTED, va="top")
x = 0.68
for i, (val, label, color) in enumerate([
    (f"{agents_chg:+.0%}", "active agents", cs.INK),
    (f"{value_chg:+.0%}", "cash in and out at agents", cs.INK),
    (f"{pa_chg:+.0%}", "cash per agent", cs.ACCENT),
]):
    y = 0.70 - i * 0.19
    fig.text(x, y, val, fontsize=48, fontweight="semibold", color=color, va="top")
    fig.text(x, y - 0.095, label, fontsize=16, va="top")
fig.text(x, 0.12, f"Jan to {LAST:%b} 2026 vs Jan to {LAST:%b} 2023", fontsize=13, color=cs.MUTED, va="bottom")
cs.source(fig, f"Data: Central Bank of Kenya, Mobile Payments statistics, March 2007 to {LAST:%B %Y}.")
fig.savefig("charts/cash-per-agent.png")
print("saved")
