# Do Kenya's counties spend their development budgets?

![Absorption trend](charts/absorption-trend.png)

![Counties ranked](charts/counties-ranked.png)

## The question

Each of Kenya's 47 counties approves a development budget every year for roads, clinics, water and other projects. How much of that money actually gets spent, has it changed since devolution started in 2013, and which counties fall furthest behind?

## The data

- Office of the Controller of Budget (OCOB), County Governments Budget Implementation Review Reports, FY 2013/14 to FY 2025/26, as compiled by Stats Kenya (version 1.0, October 2026).
- National totals for all 13 years, plus a county-by-county table and pending bills for FY 2025/26.

## What I did

I worked in a Jupyter notebook with pandas:

1. **Checked the data first.** The 47 county rows add up to the national totals (KSh 233.69 billion budgeted, KSh 126.69 billion spent), so the two tables agree. The notebook stops with an error if they don't.
2. **Absorption over time**: spending divided by the approved budget, for development and for recurrent, every year since 2013/14.
3. **County ranking** for FY 2025/26.
4. **Pending bills**: what counties owe suppliers at year end, and how old those bills are.

## What I found

- **Counties spent 54% of their development budgets in FY 2025/26, against 89% of their recurrent budgets.** That left about KSh 107 billion of approved development money unspent.
- **The gap isn't new.** Recurrent spending has been 80% to 93% of budget every year. Development spending has never reached two thirds.
- **13 of 47 counties spent less than half.** Kisumu (26%), Siaya (27%) and Nairobi (28%) were lowest. Kilifi (85%), Wajir (83%) and Mandera (80%) were highest.
- **Counties owe suppliers KSh 172.5 billion.** Nairobi alone owes KSh 86.9 billion, half the total and nearly twice its own annual budget. 42% of county executives' unpaid bills are more than three years old.

## What I'd recommend

A county assembly's budget committee should track development absorption every quarter, using OCOB's quarterly reports, instead of waiting for the year-end figure. The counties under 50% should be looked at together with their pending bills, since slow project spending and unpaid suppliers show up in the same places.

## Limits

Absorption shows money spent, not whether a project was finished or done well. Nandi didn't disclose its FY 2025/26 pending bills. Own-source revenue moved to accrual reporting in FY 2025/26, so I left it out.

## Run it yourself

```bash
pip install pandas matplotlib openpyxl jupyter
jupyter notebook analysis.ipynb
```

`build_notebook.py` writes and runs the notebook from scratch.

## Files

- `analysis.ipynb`: the analysis, with outputs
- `data/`: the OCOB figures used, from Stats Kenya's compilation (see `data/SOURCE.md`)
