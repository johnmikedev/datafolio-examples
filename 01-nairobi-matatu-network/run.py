"""Run every query in sql/, save the results to outputs/, and draw the charts.

    python run.py
"""
import glob
import os
import sys

import duckdb

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import chartstyle as cs  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402

os.chdir(os.path.dirname(os.path.abspath(__file__)))
con = duckdb.connect()
con.execute(open("sql/00_load.sql").read())

results = {}
for path in sorted(glob.glob("sql/0[1-9]_*.sql")):
    name = os.path.basename(path)[:-4]
    df = con.sql(open(path).read()).df()
    df.to_csv(f"outputs/{name}.csv", index=False)
    results[name] = df
    print(f"\n== {name}\n{df.to_string(index=False)}")

SOURCE = "Data: Digital Matatus GTFS feed for Nairobi (2019 update), public domain (CC0)."

# ── Chart 1: the network, CBD routes in blue ────────────────────────────────
shapes = con.sql("""
    WITH r AS (
      SELECT route_id,
             bool_or(haversine_km(lat, lon, -1.2860, 36.8260) <= 1.0) AS cbd
      FROM route_stops GROUP BY route_id
    )
    SELECT t.shape_id, r.cbd, s.shape_pt_sequence::INT AS seq,
           s.shape_pt_lat::DOUBLE AS lat, s.shape_pt_lon::DOUBLE AS lon
    FROM trips t JOIN r USING (route_id)
    JOIN shapes s ON s.shape_id = t.shape_id
    ORDER BY t.shape_id, seq
""").df()
q1 = results["01_cbd_dependence"].iloc[0]

q4 = results["04_single_route_stops"].iloc[0]
fig = plt.figure(figsize=(16, 9))
ax = fig.add_axes([0.02, 0.06, 0.58, 0.88])
for cbd in (False, True):
    for _, g in shapes[shapes.cbd == cbd].groupby("shape_id"):
        ax.plot(g.lon, g.lat, color=cs.ACCENT if cbd else "#C9C7BF",
                lw=1.5 if cbd else 1.2, alpha=0.8 if cbd else 0.95, solid_capstyle="round")
ax.scatter([36.8260], [-1.2860], s=70, color=cs.INK, zorder=5)
ax.annotate("CBD", (36.8260, -1.2860), xytext=(12, -16), textcoords="offset points",
            fontsize=14, fontweight="semibold")
ax.set_aspect("equal")
ax.axis("off")
x = 0.62
fig.text(x, 0.86, "Nairobi's matatu network", fontsize=26, fontweight="semibold", va="top")
fig.text(x, 0.795, "136 routes, 4,284 stops", fontsize=16, color=cs.MUTED, va="top")
fig.text(x, 0.66, f"{int(q1.routes_through_cbd)} of {int(q1.routes)}", fontsize=56,
         fontweight="semibold", color=cs.ACCENT, va="top")
fig.text(x, 0.535, "routes stop within 1 km of Kencom", fontsize=17, va="top")
fig.text(x, 0.40, f"{q4.pct_one_route:.0f}%", fontsize=56, fontweight="semibold", color=cs.INK, va="top")
fig.text(x, 0.275, "of stops are served by only one route", fontsize=17, va="top")
fig.text(x, 0.08, "Data: Digital Matatus GTFS, Nairobi (2019 update),\npublic domain (CC0).",
         fontsize=11, color=cs.MUTED, va="bottom")
fig.savefig("charts/network-map.png")
plt.close(fig)

# ── Chart 2: busiest stops ──────────────────────────────────────────────────
top = results["02_busiest_stops"].head(12).iloc[::-1]
fig = plt.figure(figsize=(16, 9))
ax = fig.add_axes([0.2, 0.1, 0.72, 0.7])
colors = [cs.ACCENT if c else cs.ACCENT_LIGHT for c in top.in_cbd]
ax.barh(top.stop_name, top.routes_serving, color=colors, height=0.68)
for y, v in enumerate(top.routes_serving):
    ax.text(v + 0.3, y, str(v), va="center", fontsize=13, color=cs.INK)
ax.set_xlabel("Routes stopping here")
ax.xaxis.get_major_locator().set_params(integer=True)
ax.tick_params(axis="y", length=0, labelsize=14)
ax.spines["left"].set_visible(False)
cs.title(fig, "4 of the 5 busiest stops outside the CBD are in Eastlands",
         "Routes serving each stop. Dark green: in the CBD. Light green: outside it.")
cs.source(fig, SOURCE)
fig.savefig("charts/busiest-stops.png")
plt.close(fig)
print("\ncharts written")
