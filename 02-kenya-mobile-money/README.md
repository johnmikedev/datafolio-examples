# Kenya's mobile money agents in Excel

![Cash per agent](charts/cash-per-agent.png)

## The question

Kenya keeps adding mobile money agents. Is the cash going through those agents growing at the same pace, or is each agent getting a smaller share?

## The data

- Central Bank of Kenya, Mobile Payments statistics: monthly from March 2007 to September 2026, 235 months with no gaps.
- Four columns: active agents, registered accounts, and the volume and value of cash deposited and withdrawn at agents.
- "Value" here is agent cash in and cash out only. It's not the total of all mobile money transfers.

## What I did

I built an Excel workbook so the finance or strategy team could own and update it without code:

- **Monthly** sheet with the CBK data plus formula columns for KSh per transaction, cash per agent and change against the same month a year earlier (negative months turn orange).
- **Annual** sheet using SUMIFS, AVERAGEIFS and LOOKUP over the monthly table, with part years (2007 and 2026) flagged so they don't get compared with full years.
- **Dashboard** sheet with KPI cells that always read the latest month, and two native Excel charts.

Every derived number is a formula, so adding October 2026 means adding one row. To keep the 2023 vs 2026 comparison fair I compared January to September with January to September, because December is always the busiest month.

## What I found

- **Active agents grew 69%** between January to September 2023 and January to September 2026.
- **Cash through agents grew 9%** over the same months.
- **So cash per agent fell 35%.** The average agent handled KSh 1.29 million in September 2026, against KSh 1.97 million in September 2023.
- **2025 was the first full year on record where cash through agents fell**, down 5.3% to KSh 8,237 billion.
- **The January to September 2026 average, KSh 1.27 million per agent a month, is lower than the average for any full year since 2007.**

## What I'd recommend

For an agent network manager, adding outlets no longer adds business. It splits the same cash between more shops. I'd track cash per agent alongside agent count, and look at where new agents are opening before approving more in the same areas.

## Limits

CBK publishes national totals only, so this can't show which regions or providers are driving the change. People moving payments to bank apps and Lipa na M-PESA would also lower cash at agents without any drop in mobile money use.

## Run it yourself

Open `kenya-mobile-money.xlsx` in Excel or Google Sheets. To rebuild it from the CSV:

```bash
pip install pandas openpyxl matplotlib
python build_workbook.py
python make_charts.py
```

## Files

- `kenya-mobile-money.xlsx`: Dashboard, Monthly, Annual and Notes sheets, all derived numbers are formulas
- `data/cbk-mobile-payments.csv`: the CBK series as published
