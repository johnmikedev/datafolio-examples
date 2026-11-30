"""Build the Excel workbook from the CBK mobile payments CSV.

    python build_workbook.py

Every derived number in the workbook is an Excel formula, so the file can be
audited (and updated with new months) in Excel itself.
"""
import os

import pandas as pd
from openpyxl import Workbook
from openpyxl.chart import LineChart, Reference
from openpyxl.chart.axis import DateAxis
from openpyxl.formatting.rule import CellIsRule
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

os.chdir(os.path.dirname(os.path.abspath(__file__)))

raw = pd.read_csv("data/cbk-mobile-payments.csv")
raw.columns = ["year", "month", "agents", "accounts_m", "volume_m", "value_bn"]
raw["date"] = pd.to_datetime(raw.year.astype(str) + "-" + raw.month, format="%Y-%B")
df = raw.sort_values("date").reset_index(drop=True)

INK, MUTED, BLUE, LINE, FILL = "16161A", "5B5B63", "047857", "E4E2DA", "F6F5F1"
H = Font(name="Calibri", bold=True, color="FFFFFF")
HFILL = PatternFill("solid", fgColor=INK)
THIN = Border(bottom=Side(style="thin", color=LINE))

wb = Workbook()

# ── Monthly: raw CBK columns + formula columns ──────────────────────────────
ws = wb.active
ws.title = "Monthly"
headers = ["Month", "Year", "Active agents", "Registered accounts (m)",
           "Agent cash in/out volume (m)", "Agent cash in/out value (KSh bn)",
           "KSh per transaction", "Value per agent (KSh m)", "Value vs same month last year"]
ws.append(headers)
for r in df.itertuples():
    ws.append([r.date.to_pydatetime(), r.year, r.agents, r.accounts_m, r.volume_m, r.value_bn])
last = ws.max_row
for row in range(2, last + 1):
    ws[f"G{row}"] = f"=F{row}*1000/E{row}"            # bn / m = thousand KSh -> x1000 = KSh
    ws[f"H{row}"] = f"=F{row}*1000/C{row}"            # KSh bn per agent -> KSh m
    ws[f"I{row}"] = f'=IF(ROW()>13,F{row}/F{row-12}-1,"")'
    ws[f"A{row}"].number_format = "mmm yyyy"
    ws[f"C{row}"].number_format = "#,##0"
    for c in "DEF":
        ws[f"{c}{row}"].number_format = "#,##0.00"
    ws[f"G{row}"].number_format = "#,##0"
    ws[f"H{row}"].number_format = "0.00"
    ws[f"I{row}"].number_format = "+0.0%;-0.0%;0.0%"
ws.conditional_formatting.add(f"I14:I{last}", CellIsRule(operator="lessThan", formula=["0"], font=Font(color="C2410C")))
for i, h in enumerate(headers, 1):
    c = ws.cell(row=1, column=i)
    c.font, c.fill = H, HFILL
    c.alignment = Alignment(wrap_text=True, vertical="center")
    ws.column_dimensions[get_column_letter(i)].width = 14 if i > 1 else 11
ws.row_dimensions[1].height = 45
ws.freeze_panes = "B2"
ws.auto_filter.ref = f"A1:I{last}"

# ── Annual: SUMIFS / AVERAGEIFS over the Monthly sheet ──────────────────────
wa = wb.create_sheet("Annual")
ah = ["Year", "Months reported", "Value (KSh bn)", "Volume (m)", "Agents at year end",
      "Accounts at year end (m)", "Avg value per agent per month (KSh m)", "Value vs previous year"]
wa.append(ah)
years = sorted(df.year.unique())
M = f"Monthly!$B$2:$B${last}"
for i, y in enumerate(years):
    r = i + 2
    wa[f"A{r}"] = int(y)
    wa[f"B{r}"] = f"=COUNTIFS({M},A{r})"
    wa[f"C{r}"] = f"=SUMIFS(Monthly!$F$2:$F${last},{M},A{r})"
    wa[f"D{r}"] = f"=SUMIFS(Monthly!$E$2:$E${last},{M},A{r})"
    wa[f"E{r}"] = f"=LOOKUP(2,1/({M}=A{r}),Monthly!$C$2:$C${last})"
    wa[f"F{r}"] = f"=LOOKUP(2,1/({M}=A{r}),Monthly!$D$2:$D${last})"
    wa[f"G{r}"] = f"=AVERAGEIFS(Monthly!$H$2:$H${last},{M},A{r})"
    wa[f"H{r}"] = f'=IF(AND(B{r}=12,B{r-1}=12),C{r}/C{r-1}-1,"part year")' if i > 0 else '="part year"'
    for c, fmt in zip("CDEFGH", ["#,##0", "#,##0", "#,##0", "0.0", "0.00", "+0.0%;-0.0%"]):
        wa[f"{c}{r}"].number_format = fmt
for i, h in enumerate(ah, 1):
    c = wa.cell(row=1, column=i)
    c.font, c.fill = H, HFILL
    c.alignment = Alignment(wrap_text=True, vertical="center")
    wa.column_dimensions[get_column_letter(i)].width = 16
wa.row_dimensions[1].height = 45
wa.freeze_panes = "A2"
alast = len(years) + 1

# ── Dashboard: KPI formulas + native Excel charts ───────────────────────────
wd = wb.create_sheet("Dashboard", 0)
wd.sheet_view.showGridLines = False
wd["B2"] = "Kenya mobile money agents, 2007 to 2026"
wd["B2"].font = Font(name="Calibri", size=20, bold=True, color=INK)
wd["B3"] = "Central Bank of Kenya monthly mobile payments data. Value = cash deposited and withdrawn at agents."
wd["B3"].font = Font(name="Calibri", size=11, color=MUTED)

kpis = [
    ("Latest month", f"=INDEX(Monthly!$A$2:$A${last},COUNT(Monthly!$A$2:$A${last}))", "mmm yyyy"),
    ("Active agents", f"=INDEX(Monthly!$C$2:$C${last},COUNT(Monthly!$A$2:$A${last}))", "#,##0"),
    ("Agents vs same month 3 years earlier", f"=B8/INDEX(Monthly!$C$2:$C${last},MATCH(EDATE(B6,-36),Monthly!$A$2:$A${last},0))-1", "+0%;-0%"),
    ("Cash in/out this month (KSh bn)", f"=INDEX(Monthly!$F$2:$F${last},COUNT(Monthly!$A$2:$A${last}))", "#,##0"),
    ("Cash per agent this month (KSh m)", f"=INDEX(Monthly!$H$2:$H${last},COUNT(Monthly!$A$2:$A${last}))", "0.00"),
    ("Cash per agent vs 3 years earlier", f"=B14/INDEX(Monthly!$H$2:$H${last},MATCH(EDATE(B6,-36),Monthly!$A$2:$A${last},0))-1", "+0%;-0%"),
    ("Registered accounts (m)", f"=INDEX(Monthly!$D$2:$D${last},COUNT(Monthly!$A$2:$A${last}))", "0.0"),
]
for i, (label, formula, fmt) in enumerate(kpis):
    r = 5 + i * 2
    wd[f"B{r}"] = label
    wd[f"B{r}"].font = Font(name="Calibri", size=10, color=MUTED)
    wd[f"B{r+1}"] = formula
    wd[f"B{r+1}"].number_format = fmt
    wd[f"B{r+1}"].font = Font(name="Calibri", size=18, bold=True, color=BLUE if i in (2, 5) else INK)
    wd[f"B{r+1}"].alignment = Alignment(horizontal="left")
    wd[f"B{r+1}"].border = THIN
wd.column_dimensions["A"].width = 3
wd.column_dimensions["B"].width = 34

c1 = LineChart()
c1.title = "Agents keep growing, agent cash does not"
c1.x_axis.majorUnit = 2
c1.height, c1.width = 9, 20
c1.y_axis.title = "Active agents"
c1.add_data(Reference(ws, min_col=3, min_row=1, max_row=last), titles_from_data=True)
c1.series[0].graphicalProperties.line.solidFill = BLUE
c1.series[0].graphicalProperties.line.width = 28000
c1.x_axis = DateAxis(crossAx=100)
c1.x_axis.number_format = "yyyy"
c1.x_axis.majorTimeUnit = "years"
c1.set_categories(Reference(ws, min_col=1, min_row=2, max_row=last))
c2 = LineChart()
c2.add_data(Reference(ws, min_col=6, min_row=1, max_row=last), titles_from_data=True)
c2.y_axis.axId = 200
c2.y_axis.title = "Cash in/out value (KSh bn)"
c2.y_axis.crosses = "max"
c2.series[0].graphicalProperties.line.solidFill = "9FD6BF"
c2.series[0].graphicalProperties.line.width = 22000
for ch in (c1, c2):
    for sr in ch.series:
        sr.smooth = False
c1 += c2
c1.legend.position = "b"
wd.add_chart(c1, "D5")

c3 = LineChart()
c3.title = "Average cash handled per agent per month (KSh m)"
c3.height, c3.width = 9, 20
c3.add_data(Reference(wa, min_col=7, min_row=1, max_row=alast), titles_from_data=True)
c3.set_categories(Reference(wa, min_col=1, min_row=2, max_row=alast))
c3.series[0].graphicalProperties.line.solidFill = BLUE
c3.series[0].graphicalProperties.line.width = 28000
c3.legend = None
c3.series[0].smooth = False
wd.add_chart(c3, "D24")

# ── Notes ───────────────────────────────────────────────────────────────────
wn = wb.create_sheet("Notes")
notes = [
    ("Source", "Central Bank of Kenya, National Payments System, Mobile Payments (monthly). centralbank.go.ke/national-payments-system/mobile-payments/"),
    ("Coverage", f"{df.date.min():%B %Y} to {df.date.max():%B %Y}, {len(df)} months, no gaps."),
    ("What 'value' means", "Cash deposited and withdrawn at mobile money agents (cash in / cash out). It is not the value of all mobile money transfers or payments."),
    ("Active agents", "Agents that transacted in the month, as reported by CBK. CBK's count differs from the Communications Authority's registered-agent count."),
    ("Accounts", "Registered accounts, not people. One person can hold several (M-PESA, Airtel Money, T-Kash), so the count exceeds Kenya's population."),
    ("Part years", "2007 starts in March and 2026 ends in August, so their annual totals are not comparable with full years."),
    ("Formulas", "Columns G to I on Monthly, everything on Annual and the Dashboard figures are formulas. Add a new month as a row on Monthly and extend the ranges."),
]
for i, (k, v) in enumerate(notes, 1):
    wn[f"A{i}"], wn[f"B{i}"] = k, v
    wn[f"A{i}"].font = Font(bold=True)
    wn[f"B{i}"].alignment = Alignment(wrap_text=True, vertical="top")
wn.column_dimensions["A"].width = 20
wn.column_dimensions["B"].width = 110

wb.save("kenya-mobile-money.xlsx")
print("saved", last - 1, "months")
