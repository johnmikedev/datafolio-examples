"""Write the Datafolio demo content (JSON for the seed, SQL for the data migration)
from the case studies in case-studies/. Run from the datafolio-app repo root:

    python ../datafolio-examples/build_demo.py
"""
import json
import os

E = os.path.dirname(os.path.abspath(__file__))
REPO = "https://github.com/johnmikedev/datafolio-examples"


def writeup(name, images):
    s = open(f"{E}/case-studies/{name}").read().strip()
    marker = "## What I found\n\n"
    head, rest = s.split(marker, 1)
    findings, tail = rest.split("\n\n## ", 1)
    imgs = "\n\n".join(f"![{alt}]({src})" for src, alt in images)
    out = head + marker + findings + "\n\n" + imgs + "\n\n## " + tail
    assert "—" not in out
    return out


projects = [
    dict(id="demo_example_matatu", title="Nairobi's matatu network, mapped in SQL",
         description="SQL analysis of the Digital Matatus GTFS feed. 92 of 136 routes stop within 1 km of Kencom, and 57% of stops are served by a single route.",
         tools=["SQL", "DuckDB"], type="ANALYSIS", image="/demo/example-matatu-cover.png",
         github=f"{REPO}/tree/main/01-nairobi-matatu-network", dataset="https://digitalmatatus.com/",
         writeup=writeup("01-matatu.md", [("/demo/example-matatu-network.png", "Map of Nairobi's matatu routes, with routes through the CBD highlighted"),
                                          ("/demo/example-matatu-busiest-stops.png", "Busiest matatu stops by number of routes")])),
    dict(id="demo_example_mobile_money", title="Mobile money agents: more shops, less cash",
         description="Excel workbook on 20 years of Central Bank of Kenya data. Agents grew 69% in three years while the cash they handle grew 9%.",
         tools=["Excel"], type="DASHBOARD", image="/demo/example-mobile-money-cover.png",
         github=f"{REPO}/tree/main/02-kenya-mobile-money", dataset="https://www.centralbank.go.ke/national-payments-system/mobile-payments/",
         writeup=writeup("02-mobile-money.md", [("/demo/example-mobile-money.png", "Cash handled per mobile money agent per month, 2016 to 2026")])),
    dict(id="demo_example_counties", title="Do Kenya's counties spend their development budgets?",
         description="Python notebook on Controller of Budget data. Counties spent 54% of their development budgets in FY 2025/26, against 89% of recurrent.",
         tools=["Python", "pandas", "Jupyter"], type="ANALYSIS", image="/demo/example-county-cover.png",
         github=f"{REPO}/tree/main/03-county-development-spending", dataset="https://statskenya.co.ke/at-stats-kenya/about/expenditures-by-county-governments-development-and-recurrent/94/",
         writeup=writeup("03-counties.md", [("/demo/example-county-absorption.png", "Share of approved budgets spent, development vs recurrent, FY 2013/14 to 2025/26"),
                                            ("/demo/example-county-ranked.png", "Development budget spent by each county, FY 2025/26")])),
]
persona = dict(
    portfolio_id="demo_example_portfolio", slug="example", name="Wanjiru Kamau",
    tagline="Data Analyst · SQL · Excel · Python",
    bio="Data analyst in Nairobi working with public data on transport, payments and county budgets. I use SQL for the heavy lifting, Excel when the finance team needs to own the file, and Python when the analysis has to be repeatable. Open to analyst roles in fintech, logistics and the public sector.",
    contact={"email": "contact@datafolio.online", "github": "github.com/johnmikedev/datafolio-examples"},
    skills=["SQL", "Excel", "Python", "pandas", "DuckDB", "Jupyter"], theme="FOREST")

os.makedirs("prisma/demo", exist_ok=True)
json.dump(dict(persona=persona, projects=projects), open("prisma/demo/example-portfolio.json", "w"), indent=2, ensure_ascii=False)


def q(v):
    return "NULL" if v is None else "'" + str(v).replace("'", "''") + "'"


sql = ["-- Data-only: adds the example portfolio (/p/example) for the demo account.",
       "-- Real analyses of public Kenyan data; content mirrors prisma/demo/example-portfolio.json",
       "-- (generated from github.com/johnmikedev/datafolio-examples/build_demo.py).",
       "-- Safe: does nothing without the demo user, never touches a portfolio another user owns,",
       "-- and only replaces the example portfolio's own projects. The old Maya demo is left as is;",
       "-- next.config redirects /p/maya-okonkwo to /p/example.", ""]
sql.append(f"""INSERT INTO "Portfolio" ("id","userId","slug","name","tagline","bio","contactJson","skillsJson","theme","isPublished","createdAt","updatedAt")
SELECT {q(persona['portfolio_id'])}, u."id", {q(persona['slug'])}, {q(persona['name'])}, {q(persona['tagline'])}, {q(persona['bio'])},
       {q(json.dumps(persona['contact']))}, {q(json.dumps(persona['skills']))}, {q(persona['theme'])}, true, NOW(), NOW()
FROM "User" u WHERE u."email" = 'demo@datafolio.app'
ON CONFLICT ("slug") DO UPDATE SET
  "name" = EXCLUDED."name", "tagline" = EXCLUDED."tagline", "bio" = EXCLUDED."bio",
  "contactJson" = EXCLUDED."contactJson", "skillsJson" = EXCLUDED."skillsJson",
  "theme" = EXCLUDED."theme", "isPublished" = true, "updatedAt" = NOW()
WHERE "Portfolio"."userId" = EXCLUDED."userId";
""")
sql.append("""DELETE FROM "Project" WHERE "portfolioId" = (SELECT p."id" FROM "Portfolio" p JOIN "User" u ON u."id" = p."userId" WHERE p."slug" = 'example' AND u."email" = 'demo@datafolio.app');
""")
for i, p in enumerate(projects):
    sql.append(f"""INSERT INTO "Project" ("id","portfolioId","title","description","toolsJson","projectType","imageUrl","liveDemoUrl","githubUrl","datasetUrl","writeupMarkdown","order","createdAt","updatedAt")
SELECT {q(p['id'])}, p."id", {q(p['title'])}, {q(p['description'])}, {q(json.dumps(p['tools']))}, {q(p['type'])}, {q(p['image'])}, NULL, {q(p['github'])}, {q(p['dataset'])},
       {q(p['writeup'])}, {i}, TIMESTAMP '2026-11-30 12:00:00' + INTERVAL '{i} minutes', NOW()
FROM "Portfolio" p JOIN "User" u ON u."id" = p."userId"
WHERE p."slug" = 'example' AND u."email" = 'demo@datafolio.app';
""")
path = "prisma/migrations/20261130200000_add_example_portfolio/migration.sql"
os.makedirs(os.path.dirname(path), exist_ok=True)
open(path, "w").write("\n".join(sql))
print("wrote", path)
