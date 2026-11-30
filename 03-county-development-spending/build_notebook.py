"""Write analysis.ipynb and run it top to bottom, so the saved notebook shows real outputs.

    python build_notebook.py
"""
import os

import nbformat
from nbclient import NotebookClient

os.chdir(os.path.dirname(os.path.abspath(__file__)))
md = nbformat.v4.new_markdown_cell
code = nbformat.v4.new_code_cell

cells = [
md("""# Do Kenya's counties spend their development budgets?

Every year each of Kenya's 47 counties approves two budgets: **recurrent** (salaries, running costs) and **development** (roads, clinics, water projects). The Office of the Controller of Budget (OCOB) reports how much of each was actually spent.

**Question:** how much of the development budget gets spent, how has that changed since devolution began in 2013, and which counties fall furthest behind?

**Data:** OCOB County Governments Budget Implementation Review Reports, FY 2013/14 to FY 2025/26, as compiled by Stats Kenya (v1.0, October 2026). See `data/SOURCE.md`. FY = July to June."""),
code("""import sys
sys.path.insert(0, "..")
import pandas as pd
import matplotlib.pyplot as plt
import chartstyle as cs

national = pd.read_csv("data/national_by_year_ksh_bn.csv")             # KSh billion
county = pd.read_csv("data/county_budgets_2025_26_ksh_m.csv")           # KSh million
pending = pd.read_csv("data/county_pending_bills_2025_26_ksh_m.csv")    # KSh million
print(national.shape, county.shape, pending.shape)"""),
md("## 1. Check the data before using it\n\nThe county table and the national table come from different parts of the OCOB report. If the 47 counties add up to the national total, the two agree."),
code("""fy26 = national.set_index("Financial year").loc["2025/26"]
checks = pd.DataFrame({
    "sum of 47 counties (KSh bn)": [county["Development budget"].sum() / 1000, county["Development expenditure"].sum() / 1000],
    "national table (KSh bn)": [fy26["Approved development budget"], fy26["Development expenditure"]],
}, index=["Development budget", "Development spending"]).round(2)
checks["match"] = (checks.iloc[:, 0] - checks.iloc[:, 1]).abs() < 0.01
assert checks["match"].all(), "county and national totals disagree"
assert county["County"].nunique() == 47
checks"""),
md("## 2. Development vs recurrent spending since 2013\n\nAbsorption = money spent ÷ approved budget. Recurrent spending is operations and maintenance plus personnel."),
code("""trend = pd.DataFrame({
    "year": national["Financial year"],
    "development": national["Development expenditure"] / national["Approved development budget"],
    "recurrent": (national["Operations and maintenance"] + national["Personnel emoluments"]) / national["Approved recurrent budget"],
})
trend["gap (pts)"] = ((trend.recurrent - trend.development) * 100).round(1)
trend.style.format({"development": "{:.0%}", "recurrent": "{:.0%}"})"""),
code("""print(f"Development absorption ranged from {trend.development.min():.0%} to {trend.development.max():.0%}.")
print(f"Recurrent absorption ranged from {trend.recurrent.min():.0%} to {trend.recurrent.max():.0%}.")
print(f"FY 2025/26: development {trend.development.iloc[-1]:.0%}, recurrent {trend.recurrent.iloc[-1]:.0%}.")"""),
code("""fig = plt.figure(figsize=(16, 9))
ax = fig.add_axes([0.06, 0.12, 0.6, 0.64])
ax.plot(trend.year, trend.recurrent * 100, color=cs.ACCENT_LIGHT, lw=3, marker="o", ms=6)
ax.plot(trend.year, trend.development * 100, color=cs.ACCENT, lw=3, marker="o", ms=6)
ax.text(len(trend) - 0.6, trend.recurrent.iloc[-1] * 100, "Recurrent", color=cs.MUTED, va="center", fontsize=14)
ax.text(len(trend) - 0.6, trend.development.iloc[-1] * 100, "Development", color=cs.ACCENT, va="center", fontsize=14, fontweight="semibold")
ax.set_ylim(0, 100)
ax.yaxis.set_major_formatter(lambda v, _: f"{v:.0f}%")
ax.yaxis.grid(True, color=cs.GRID)
ax.set_axisbelow(True)
ax.set_xticks(range(0, len(trend), 2))
ax.set_xticklabels(trend.year[::2])
ax.set_ylabel("Share of approved budget spent")
cs.title(fig, "Kenya's counties spend most of their running budget\\nand about half of their development budget")
fig.text(0.06, 0.79, "Share of approved budget spent, all 47 counties, FY 2013/14 to FY 2025/26", fontsize=15, color=cs.MUTED, va="top")
x = 0.76
fig.text(x, 0.70, f"{trend.development.iloc[-1]:.0%}", fontsize=56, fontweight="semibold", color=cs.ACCENT, va="top")
fig.text(x, 0.575, "of development budgets\\nspent in FY 2025/26", fontsize=16, va="top")
dev_bn = fy26["Development expenditure"]; budget_bn = fy26["Approved development budget"]
fig.text(x, 0.40, f"KSh {budget_bn - dev_bn:.0f}bn", fontsize=40, fontweight="semibold", va="top")
fig.text(x, 0.305, "of approved development\\nmoney not spent", fontsize=16, va="top")
cs.source(fig, "Data: Office of the Controller of Budget, County Budget Implementation Review Reports, compiled by Stats Kenya (2026).")
fig.savefig("charts/absorption-trend.png")
plt.show()"""),
md("## 3. Which counties fell furthest behind in FY 2025/26?"),
code("""ranked = county[["County", "Development budget", "Development expenditure", "Development absorption (%)", "Recurrent absorption (%)"]] \\
    .sort_values("Development absorption (%)").reset_index(drop=True)
print(f"{(ranked['Development absorption (%)'] < 50).sum()} of 47 counties spent less than half their development budget.")
print(f"Median county: {ranked['Development absorption (%)'].median():.0f}%.")
ranked.head(5)"""),
code("""ranked.tail(5)"""),
code("""fig = plt.figure(figsize=(16, 9))
ax = fig.add_axes([0.06, 0.1, 0.9, 0.66])
colors = [cs.WARN if v < 50 else cs.ACCENT_LIGHT for v in ranked["Development absorption (%)"]]
ax.bar(range(47), ranked["Development absorption (%)"], color=colors, width=0.75)
ax.axhline(trend.development.iloc[-1] * 100, color=cs.INK, lw=1, ls="--")
ax.text(46.5, trend.development.iloc[-1] * 100 + 2, f"All counties: {trend.development.iloc[-1]:.0%}", ha="right", fontsize=13)
for i in range(3):
    r = ranked.iloc[i]
    ax.text(i, r["Development absorption (%)"] + 1.5, r["County"], rotation=90, ha="center", va="bottom", fontsize=12)
ax.set_xticks([])
ax.set_ylim(0, 100)
ax.yaxis.set_major_formatter(lambda v, _: f"{v:.0f}%")
ax.yaxis.grid(True, color=cs.GRID)
ax.set_axisbelow(True)
cs.title(fig, f"{(ranked['Development absorption (%)'] < 50).sum()} of 47 counties spent less than half their development budget")
fig.text(0.06, 0.86, "Development budget spent in FY 2025/26, one bar per county. Orange: under 50%.", fontsize=15, color=cs.MUTED, va="top")
cs.source(fig, "Data: OCOB County Budget Implementation Review Report FY 2025/26, Tables 2.4 to 2.10, compiled by Stats Kenya.")
fig.savefig("charts/counties-ranked.png")
plt.show()"""),
md("## 4. Where does the unspent money go? Pending bills\n\nOCOB also reports what counties owe suppliers at 30 June (\"pending bills\", called trade payables from FY 2025/26). Nandi did not disclose its figure."),
code("""total_pb = pending["Total pending bills"].sum()
nbo = pending.set_index("County").loc["Nairobi"]
age = pending[["Executive: under 1 year", "Executive: 1-2 years", "Executive: 2-3 years", "Executive: over 3 years"]].sum()
print(f"All counties owe KSh {total_pb/1000:.1f}bn.")
print(f"Nairobi owes KSh {nbo['Total pending bills']/1000:.1f}bn, {nbo['Total pending bills']/total_pb:.0%} of the total, "
      f"or {nbo['Pending bills as % of FY 2025/26 budget']:.0f}% of its own annual budget.")
print(f"Of the executives' bills, {age['Executive: over 3 years']/age.sum():.0%} are more than three years old.")"""),
md("""## 5. What this means

- **The gap is structural, not a bad year.** Counties have spent 80 to 93% of recurrent budgets every year since 2013/14, but never more than two thirds of development budgets.
- **FY 2025/26 was a typical year, on a bigger budget.** Counties spent 54% (51% to 61% in each year since 2021/22) of a record KSh 234bn development budget, leaving about KSh 107bn of approved development money unspent.
- **Kisumu, Siaya and Nairobi spent under 30%.** Nairobi also carries half of all county pending bills, so slow project spending and unpaid suppliers show up in the same place.

**Recommendation:** a county assembly or budget committee should track development absorption every quarter, using OCOB's quarterly reports, rather than waiting for the year-end figure, and look at the counties under 50% alongside their pending bills.

**Limits:** absorption measures money spent, not whether projects were finished or built well. FY 2025/26 own-source revenue uses accrual reporting and isn't comparable with earlier years, so it isn't used here."""),
]

nb = nbformat.v4.new_notebook(cells=cells, metadata={"kernelspec": {"name": "python3", "display_name": "Python 3", "language": "python"}})
NotebookClient(nb, timeout=300, kernel_name="python3", resources={"metadata": {"path": "."}}).execute()
nbformat.write(nb, "analysis.ipynb")
for c in nb.cells:
    if c.cell_type == "code":
        for o in c.get("outputs", []):
            if o.get("output_type") == "stream":
                print(o["text"].strip())
            if o.get("output_type") == "error":
                print("ERROR", o["ename"], o["evalue"])
