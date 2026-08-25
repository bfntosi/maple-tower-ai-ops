# Maple Tower REIT AI Ops - Build Log
 
A running log of what got built per stage, decisions worth remembering, and
lessons learned. Update at the end of each chat and replace the copy in the
project knowledge base.
 
---
 
## Scope update (mid-build)
 
Scope expanded to six stages. Stages 1 to 5 are the original Microsoft-plus-Python
plan. Stage 6 adds a data science / predict-and-decide layer on top of the
analytics, so the program moves from "what happened" reporting to "what should
we do next" decision support. Added during manager-pitch prep because it is
what turns a clean implementation into an interview story about helping the
company grow.
 
---
 
## Stage 1 - Data Foundation (Complete)
 
### Where the data lives
 
SharePoint site: Maple Tower REIT AI Ops
Site URL: https://btosi.sharepoint.com/sites/MapleTowerREITAIOps
Hosted on a personal Microsoft 365 Business Basic tenant.
 
Five Microsoft Lists, all populated:
- Initiatives (7 rows)
- Vendors (8 rows)
- Workshops (14 rows)
- Champions (18 rows)
- Intake Queue (52 rows)
### How it was built
 
Initiatives was built by hand: blank list, renamed the default Title column,
added each column with the right type, defined choice values, loaded the data
via Edit in grid view. Did this deliberately to learn the manual flow and its
gotchas.
 
The other four were provisioned via PnP PowerShell with
`Provision-MapleTowerData.ps1`. Idempotent: each list/field is created only if
absent, so the script is safe to re-run.
 
To use PnP PowerShell, an Entra ID app was registered in the tenant via
`Register-PnPEntraIDAppForInteractiveLogin`. The App (Client) ID is saved
locally and is needed for any future PnP session via Connect-PnPOnline.
 
### Schema decisions
 
The default Title column on each list is repurposed as the primary key. Its
display name was renamed (InitiativeID, VendorID, SessionID, ChampionID,
RequestID), but the internal name stays "Title", which is what code uses when
setting values.
 
Intake Queue has a Title data column for the request's actual title text. That
sits in a separate field with internal name "RequestTitle" to avoid colliding
with the built-in Title.
 
A few internal names were adjusted to avoid potentially-reserved words:
- Vendors.Status -> internal "VendorStatus"
- Intake Queue.Status -> internal "RequestStatus"
- Workshops.Date -> internal "EventDate"
- Champions.Name -> internal "ChampionName"
All keep their friendly display names. Worth knowing for Power Query
column references in the next stage.
All Choice values match the seed CSVs exactly. The complete column spec and
choice value lists are defined in Provision-MapleTowerData.ps1.
 
### Lessons that carry forward
 
The "Create list from Excel" import is broken on this brand-new tenant
(AADSTS65002 consent error on a Microsoft first-party app). Blank list plus
manual columns, or PnP scripting, is the path.
 
The site defaults to US date format (M/D/YYYY). Date columns reject ISO dates
on paste. Either reformat Excel date columns as m/d/yyyy before pasting, or
let PnP pass [datetime] objects which sidesteps the issue entirely.
 
Choice columns reject any pasted value that isn't already defined. Define all
choice values up front, exactly as they appear in the data, including spaces
and ampersands.
 
Microsoft retired the shared PnP Management Shell app in September 2024. Own
Entra app registration is mandatory. Done.
 
### Tenant and licensing reality
 
Microsoft 365 Business Basic. Power BI Pro is NOT included, so Power BI
Desktop is where the dashboards live and nothing is published to the Power BI
Service. This licensing ceiling shapes several later decisions, most notably
Stage 4, where AI Builder is unavailable.
 
A dedicated tenant account is used for everything Maple Tower, kept in its own
browser profile and signed into Power BI Desktop, Power Apps, Power Automate,
and Excel data connections.
 
### Files of record
 
- generate_maple_tower_data.py - seeded synthetic data generator
- initiatives.csv, vendor_sow.csv, workshops.csv, champions.csv, intake_queue.csv
- SETUP_data_layer.md - original schema reference
- Provision-MapleTowerData.ps1 - PnP provisioning script, also the definitive
  column spec and choice value reference
- BUILD_LOG.md - this file
---
 
## Stage 2 - Excel + Power Query (Complete)
 
### What got built
 
Three analytical workbooks, all pulling from the SharePoint lists via the
SharePoint Online List connector (Implementation 2.0), authenticated with the
work account as Organizational account.
 
- Budget vs Actual (Initiatives). Calc column RemainingBudget, a program
  rollup (budget, spend, remaining, percent used), breakdowns by Business Unit
  and by Stage, and a clustered-column chart of budget vs spend by stage.
- Vendor Spend Deep-Dive (Vendors merged with Initiatives). Calc columns
  RemainingContract, PctSpent, and MonthsRemaining (runway), a rollup that
  includes total monthly burn, a breakdown by Stage, and a clustered-column
  chart of contract value vs spend by stage.
- ROI Ledger (Initiatives). Calc columns ExpectedReturnCAD and
  ExpectedNetGainCAD, a portfolio rollup with a budget-weighted ROI multiple,
  and a breakdown by Stage with a per-stage ROI multiple.
Each workbook uses a two-sheet pattern: a data sheet holding the clean query
output, and a Summary sheet holding the rollup and breakdowns. Keeps the
analysis out of the blast radius of a query refresh, which can resize the table.
 
### Power Query lessons that carry forward
 
The 2.0 connector returns correct column types straight from the SharePoint
column definitions, so there is no need to run bulk Detect Data Type. Detect
re-guesses against the data sample, is unnecessary here, and on the Vendors
query it threw a "column not found" (ColorTag) error. The reliable workflow is:
trust the connector types, and only fix the date columns by hand, knocking
datetime back to date to dodge the UTC shift.
 
Source and Navigation are auto-generated, locked steps. The Applied Steps pane
shows "Navigation" as a friendly label even when the underlying M variable is a
GUID. You cannot rename those two from the steps pane; only by editing the M in
the Advanced Editor.
 
Whitelist columns with Choose Columns (Table.SelectColumns) so new SharePoint
system columns never sneak back in on refresh.
 
Queries are portable. Copy and paste them between workbooks via the Queries
pane. Load a lookup-only source as Only Create Connection (Initiatives in the
vendor workbook) so it does not materialize to a sheet.
 
A loaded query whose name collides with an existing object in the workbook gets
auto-renamed with a _2 suffix (the Vendors_2 incident, caused by a leftover
table from a re-do). Clear the duplicate, then rename via Table Design.
 
### The merge (the centerpiece skill of the stage)
 
Merge Queries is a SQL JOIN. Merged Vendors to Initiatives on
LinkedInitiativeID = InitiativeID, Left Outer join, to keep all 8 vendors
including the 3 program-level ones that fund no initiative. Equivalent SQL:
LEFT JOIN Initiatives ON Vendors.LinkedInitiativeID = Initiatives.InitiativeID.
Same idea returns later as a relationship in Power BI.
 
The merge packs the matched row into a nested column; expanding unpacks the
chosen fields. Untick "Use original column name as prefix" for clean names.
 
A LEFT JOIN leaves unmatched rows with nulls. The clean fix is to relabel those
nulls at the data layer with Replace Values (Stage, BusinessUnit, and
InitiativeName set to "Program-level"), so UNIQUE and SUMIFS treat them as a
first-class category instead of fighting blanks in the formula layer. This also
fixes the blank-in-dynamic-array problem below.
 
### Excel and formula lessons
 
Structured references: [@Col] is this row, [Col] (no @) is the whole column.
 
SUMIFS leads with the sum_range, which is backwards from SUMIF. Build dynamic
breakdowns with UNIQUE plus SUMIFS, and point the SUMIFS criteria at the
spilled UNIQUE range (the A# spill reference) so the results spill to match.
 
Dynamic array functions like UNIQUE cannot live inside an Excel Table; they
throw #SPILL!. Build breakdowns in plain cells, not Tables.
 
A blank read into a dynamic array surfaces as 0, and a SUMIFS with criteria 0
will not match blank cells. The null-relabel fix above is what solves this.
 
A SUMIFS pointed at a single cell does not spill on its own. Either fill it
down or use the A# spill reference.
 
Calculated columns can reference each other. ExpectedNetGain references
ExpectedReturn rather than re-deriving the multiplication.
 
Custom number formats change display without touching the underlying value.
Used 0.0"x" for the ROI multiple and 0.0"%" for percent-unit numbers. Note that
BudgetUsedPct is stored in percent units (95.5, not 0.955), so the Percentage
button double-counts it to 9550%; use a custom 0.0"%" format, or divide by 100
first if you want everything stored as true fractions.
 
Charts: clustered column for committed-versus-spent comparisons. Always exclude
the Sum or total row, or that one bar dwarfs the categories. Title the chart,
and label the series accurately (Contract Value, not Budget, in the vendor
workbook).
 
### Architecture decision worth defending
 
Excel is the calculation and analysis layer; Power BI (Stage 3) is the
visualization layer. Kept Excel charts deliberately minimal, one per workbook,
rather than rebuilding what Power BI will do better. Being able to explain that
separation, and knowing when not to add a visual, is itself a signal.
 
### Analytical findings (for interview storytelling)
 
Budget vs Actual: the program is 51% spent. The biggest unspent pool sits at
the Pilot gate (Stage view), and in the Business Unit view, Sustainability &
ESG holds about a third of all remaining budget in a single pilot.
 
Vendor Spend Deep-Dive: total vendor burn is $153.4K a month. The runway metric
(months left at current burn) surfaces risk the calendar-based RenewalDue field
misses entirely: three high-burn contracts exhaust their value within about
three months while none are flagged for renewal, the worst being Harbour Data,
about 1.6 months of money left against a July 2027 end date. About half of all
vendor spend ($722.7K) is program-level, not tied to any initiative, which the
project budget view is structurally blind to.
 
ROI Ledger: the portfolio expects 2.0x blended, but 2.5x on scoped work. The
gap is the two zero-ROI initiatives (Discovery and On Hold, $400K of budget with
no return estimate yet). ROI multiple climbs with stage maturity: Live 3.6x,
Scaling 3.0x, Pilot 1.7x, Discovery and On Hold 0x. Pilot carries the biggest
budget but the lowest multiple, the portfolio's risk concentration in ROI terms.
 
The through-line: the On Hold initiative (Portfolio Market Intelligence) surfaces
as the consistent drag in all three workbooks, spend with no return, budget
sitting idle, pulling the portfolio multiple down. That is the single story that
ties the stage together.
 
---
 
## Stage 3 - Power BI Dashboards (Not started)
 
Next chat picks up here. Three dashboards reading directly from the SharePoint
lists via the "SharePoint Online List" connector:
- Program Health (portfolio status, budget vs actual, risk)
- Product Analytics (initiatives performance, ROI, adoption)
- Engagement Analytics (champions, workshops, intake volume)
Bruno writes the DAX and builds the model; Claude guides. The merge concept from
Stage 2 returns here as table relationships rather than physical joins.
 
---
 
## Stage 4 - Power Apps form + Power Automate flow (Not started)
 
Power Apps form lets business units submit AI ideas, writes rows into the
Intake Queue list. Power Automate triggers on new items in Intake Queue and
uses AI to fill the AICategory field. Premium AI Builder isn't included in
Business Basic, so categorization happens through an HTTP call to a small
Python service or via the Anthropic API directly, depending on what the
standard connectors allow.
 
---
 
## Stage 5 - Python weekly digest (Not started)
 
Python script reads from SharePoint (via Microsoft Graph), aggregates a
one-page weekly status (intake counts, initiative stages, top movers, vendor
burn), and emails it. Claude scaffolds the skeleton; Bruno writes the logic.
 
---
 
## Stage 6 - Data Science / Predict & Decide (Not started, added to scope)
 
### Why this exists
 
The analytics layer (Stage 3 dashboards plus Stage 5 digest) answers "what
happened." This stage answers "what should we do next." The historical data on
what got built, what it cost, and what it returned is enough to train small
models that turn the program from a reporting function into a decision-support
function. This is the difference between "I built dashboards" and "I helped
the company decide where to put its AI capital."
 
### What gets built
 
Three small Python models, each a notebook or script that reads from the
SharePoint lists and writes its predictions back into a new "Predictions"
list that Power BI surfaces alongside the existing dashboards.
 
ROI forecast model. Trains on completed initiatives to predict the expected
ROI band of a proposed initiative from its features (business unit, request
type, vendor category, budget tier, risk level, expected timeline). The
prediction surfaces next to every new request, giving leadership a
quantitative screening signal before funding decisions.
 
Demand forecast model. Time-series on intake volume by business unit and
request type, projecting next-quarter demand. Tells the program when and
where to staff up before the surge hits.
 
Capital allocator. Given the year's AI budget and a slate of candidate
initiatives with predicted ROIs and risks, solves for the optimal portfolio
mix under budget and risk constraints. Same math as portfolio optimization
in finance. Output is a Power BI page with sliders for budget and risk
appetite that recommends where to invest.
 
### Directions to explore beyond the three core models
 
Worth knowing about for the manager conversation even if not all get built:
- Conversion likelihood model (probability that a raw intake request becomes
  a funded initiative)
- Business-unit maturity clustering (unsupervised clustering of BUs by their
  adoption profile, identifies which BUs are ready for the next investment
  tier vs which need foundational work)
- NLP theme analysis on intake text (cluster request descriptions by topic
  to surface emerging themes and portfolio gaps)
- Vendor performance scoring (which vendor categories deliver above their
  predicted ROI, informs sourcing)
- Time-to-value forecasting (predict Discovery-to-Live duration per category
  for realistic timeline setting)
### Stack
 
Python with pandas for data wrangling, scikit-learn for ROI prediction and
clustering, statsmodels or Prophet for the demand forecast, and pulp or
scipy.optimize for the capital allocator. Reads from SharePoint via the
Microsoft Graph (same auth pattern as PnP). Outputs land in a new Predictions
list in SharePoint, which Power BI picks up automatically.
 
### What "done" looks like
 
A small repo with three notebooks (one per core model), a methodology
markdown explaining what each model does and how to interpret it, and a
Power BI page that shows the outputs alongside the operational dashboards.
Simple regression and ARIMA-quality results are enough, because the
demonstration is the operating model and the storytelling, not state-of-the-art
accuracy.
 
### Feedback loop
 
The point of the stage is that predictions inform the next intake cycle.
Leadership sees expected ROI on incoming requests, sees where demand is
heading, and uses the capital allocator output to set next year's program
investment plan. That refreshed investment plan then shapes which intake
requests get prioritized, closing the loop.