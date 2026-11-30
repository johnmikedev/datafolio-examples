"""Card covers for the Datafolio example portfolio: one big number, one simple
picture, text large enough to read at card size. Run after each project's own
script, since they read the same data.

    python covers.py
"""
import os

import duckdb
import pandas as pd

import chartstyle as cs
import matplotlib.pyplot as plt

ROOT = os.path.dirname(os.path.abspath(__file__))
W, H = 12, 6.75  # 1200 x 675 px


def big(fig, x, y, number, label, color=cs.INK, size=64):
    fig.text(x, y, number, fontsize=size, fontweight="semibold", color=color, va="top")
    fig.text(x, y - 0.16, label, fontsize=24, color=cs.INK, va="top", linespacing=1.25)


# ── 1. Matatu network ───────────────────────────────────────────────────────
os.chdir(os.path.join(ROOT, "01-nairobi-matatu-network"))
con = duckdb.connect()
con.execute(open("sql/00_load.sql").read())
q1 = pd.read_csv("outputs/01_cbd_dependence.csv").iloc[0]
shapes = con.sql("""
    WITH r AS (SELECT route_id, bool_or(haversine_km(lat, lon, -1.2860, 36.8260) <= 1.0) AS cbd
               FROM route_stops GROUP BY route_id)
    SELECT t.shape_id, r.cbd, s.shape_pt_sequence::INT AS seq,
           s.shape_pt_lat::DOUBLE AS lat, s.shape_pt_lon::DOUBLE AS lon
    FROM trips t JOIN r USING (route_id) JOIN shapes s ON s.shape_id = t.shape_id
    ORDER BY t.shape_id, seq""").df()
fig = plt.figure(figsize=(W, H))
ax = fig.add_axes([0.0, 0.02, 0.56, 0.96])
for cbd in (False, True):
    for _, g in shapes[shapes.cbd == cbd].groupby("shape_id"):
        ax.plot(g.lon, g.lat, color=cs.ACCENT if cbd else "#C9C7BF", lw=2.2 if cbd else 1.6,
                alpha=0.85 if cbd else 1, solid_capstyle="round")
ax.set_aspect("equal")
ax.axis("off")
big(fig, 0.58, 0.72, f"{int(q1.routes_through_cbd)} of {int(q1.routes)}",
    "Nairobi matatu routes\nrun through the CBD", cs.ACCENT)
fig.savefig("charts/cover.png")
plt.close(fig)

# ── 2. Mobile money ─────────────────────────────────────────────────────────
os.chdir(os.path.join(ROOT, "02-kenya-mobile-money"))
df = pd.read_csv("data/cbk-mobile-payments.csv")
df.columns = ["year", "month", "agents", "accounts_m", "volume_m", "value_bn"]
df["date"] = pd.to_datetime(df.year.astype(str) + "-" + df.month, format="%Y-%B")
df = df.sort_values("date")
df["per_agent"] = df.value_bn * 1000 / df.agents
ja = df[df.date.dt.month <= df.date.max().month].groupby("year").per_agent.mean()
chg = ja[2026] / ja[2023] - 1
d = df[df.date >= "2016-01-01"]
fig = plt.figure(figsize=(W, H))
ax = fig.add_axes([0.05, 0.1, 0.52, 0.8])
ax.fill_between(d.date, d.per_agent, color=cs.ACCENT_LIGHT, alpha=0.35, lw=0)
ax.plot(d.date, d.per_agent, color=cs.ACCENT, lw=4)
ax.set_ylim(0, d.per_agent.max() * 1.08)
ax.axis("off")
fig.text(0.05, 0.03, "2016", fontsize=18, color=cs.MUTED)
fig.text(0.57, 0.03, "2026", fontsize=18, color=cs.MUTED, ha="right")
big(fig, 0.62, 0.72, f"{chg:.0%}".replace("-", "−"), "cash handled per\nmobile money agent\nsince 2023", cs.ACCENT)
fig.savefig("charts/cover.png")
plt.close(fig)

# ── 3. County development spending ──────────────────────────────────────────
os.chdir(os.path.join(ROOT, "03-county-development-spending"))
nat = pd.read_csv("data/national_by_year_ksh_bn.csv")
dev = nat["Development expenditure"] / nat["Approved development budget"] * 100
rec = (nat["Operations and maintenance"] + nat["Personnel emoluments"]) / nat["Approved recurrent budget"] * 100
fig = plt.figure(figsize=(W, H))
ax = fig.add_axes([0.05, 0.12, 0.52, 0.76])
x = range(len(nat))
ax.plot(x, rec, color=cs.ACCENT_LIGHT, lw=5)
ax.plot(x, dev, color=cs.ACCENT, lw=5)
ax.text(len(nat) - 1, rec.iloc[-1] + 6, f"Running costs {rec.iloc[-1]:.0f}%", fontsize=20, ha="right", color=cs.MUTED)
ax.text(len(nat) - 1, dev.iloc[-1] - 10, f"Development {dev.iloc[-1]:.0f}%", fontsize=20, ha="right",
        color=cs.ACCENT, fontweight="semibold")
ax.text(0, 4, "2013/14", fontsize=18, color=cs.MUTED)
ax.text(len(nat) - 1, 4, "2025/26", fontsize=18, color=cs.MUTED, ha="right")
ax.set_ylim(0, 100)
ax.axis("off")
unspent = nat["Approved development budget"].iloc[-1] - nat["Development expenditure"].iloc[-1]
big(fig, 0.61, 0.72, f"KSh {unspent:.0f}bn", "of county development\nbudgets unspent\nin FY 2025/26", cs.ACCENT, size=52)
fig.savefig("charts/cover.png")
plt.close(fig)
print("covers written")
