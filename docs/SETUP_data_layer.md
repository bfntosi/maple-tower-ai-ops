# Maple Tower REIT - Data Layer Setup

This is the data foundation for the AI Ops project. Five Microsoft Lists,
seeded from CSV. Build these first, then everything downstream (Power Query,
Power BI, Power Apps, Power Automate) reads from them.

---

## How to import (the path that actually works)

Microsoft Lists imports most reliably from a formatted Excel table, not raw
CSV. So for each file:

1. Open the CSV in Excel.
2. Select the data, Insert > Table (check "My table has headers").
3. Save As .xlsx.
4. In SharePoint, go to your project site > New > List > From Excel.
5. Upload the .xlsx, confirm the column types Lists guessed, name the list.
6. After import, fix any column types that came in wrong (see each table below).

One modeling decision worth knowing for the interview: the Owner, Sponsor,
SubmittedBy and Facilitator fields are kept as plain text, not Person columns.
Person columns have to resolve against real directory accounts, which breaks a
bulk import of fictional names. Text keeps the import clean. If you want to
show off Person columns later, convert one list and map the names to your own
test accounts. That tradeoff (clean import vs native people-picker) is a good
thing to be able to explain.

---

## 1. Initiatives  (initiatives.csv)
The active AI initiative portfolio. This is the spine of the Program Health
and Product Analytics dashboards.

| Column | Lists type | Notes |
|---|---|---|
| InitiativeID | Single line of text | Primary key, INIT-00x |
| InitiativeName | Single line of text | |
| BusinessUnit | Choice | 9 business units |
| Stage | Choice | Discovery, Pilot, Scaling, Live, On Hold |
| Owner | Single line of text | |
| ExecutiveSponsor | Single line of text | |
| ProblemStatement | Multiple lines of text | |
| Description | Multiple lines of text | |
| BudgetCAD | Currency | |
| ActualSpendCAD | Currency | |
| BudgetUsedPct | Number | one decimal |
| ExpectedROIMultiple | Number | one decimal, e.g. 3.4x |
| RiskLevel | Choice | Low, Medium, High |
| StartDate | Date | |
| TargetGoLive | Date | |
| PrimaryVendorID | Single line of text | links to Vendors.VendorID |

## 2. Intake Queue  (intake_queue.csv)
AI requests submitted by business units. Feeds the intake funnel and the
Power Automate categorization flow. New requests have a blank AICategory on
purpose, that is what the flow fills in.

| Column | Lists type | Notes |
|---|---|---|
| RequestID | Single line of text | Primary key, REQ-xxxx |
| Title | Single line of text | |
| BusinessUnit | Choice | |
| SubmittedBy | Single line of text | |
| DateSubmitted | Date | |
| RequestType | Choice | Automation, Analytics, GenAI / Copilot, Forecasting, Document Processing, Chatbot |
| Priority | Choice | Low, Medium, High, Critical |
| Status | Choice | New, Triaged, Approved, Rejected, Converted, On Hold |
| AICategory | Choice | blank for New rows; flow fills it |
| EstimatedEffort | Choice | S, M, L, XL |
| LinkedInitiativeID | Single line of text | set when Status = Converted |

## 3. Vendors  (vendor_sow.csv)
Vendor statements of work and spend. Feeds vendor spend and burn analysis.

| Column | Lists type | Notes |
|---|---|---|
| VendorID | Single line of text | Primary key |
| VendorName | Single line of text | |
| Category | Choice | |
| LinkedInitiativeID | Single line of text | links to Initiatives |
| ContractType | Choice | Fixed Fee, Time & Materials, Subscription, Retainer |
| SOWNumber | Single line of text | |
| ContractValueCAD | Currency | |
| SpendToDateCAD | Currency | |
| BurnRatePerMonthCAD | Currency | |
| StartDate | Date | |
| EndDate | Date | |
| Status | Choice | Active, Closed |
| RenewalDue | Choice | Yes, No |

## 4. Champions  (champions.csv)
The champions roster across business units. Feeds Engagement Analytics.

| Column | Lists type | Notes |
|---|---|---|
| ChampionID | Single line of text | Primary key |
| Name | Single line of text | |
| BusinessUnit | Choice | |
| Role | Choice | Analyst, Manager, Director, Coordinator, Specialist |
| DateOnboarded | Date | |
| SessionsAttended | Number | |
| EngagementScore | Number | 0 to 100 |
| Active | Choice | Yes, No |

## 5. Workshops  (workshops.csv)
Enablement sessions and attendance. Feeds Engagement Analytics.

| Column | Lists type | Notes |
|---|---|---|
| SessionID | Single line of text | Primary key |
| Date | Date | |
| Topic | Single line of text | |
| Facilitator | Single line of text | |
| Format | Choice | In Person, Virtual, Hybrid |
| Attendees | Number | |
| BusinessUnitsRepresented | Number | |
| SatisfactionScore | Number | one decimal, out of 5 |

---

## How the tables connect

- Intake Queue.LinkedInitiativeID  ->  Initiatives.InitiativeID  (a request that became an initiative)
- Vendors.LinkedInitiativeID  ->  Initiatives.InitiativeID  (which initiative a contract funds)
- Initiatives.PrimaryVendorID  ->  Vendors.VendorID  (the lead vendor on an initiative)
- Champions and Workshops join to everything else on BusinessUnit

In Power BI these become relationships; in Excel you join them with Power Query
merges or lookups. Either way, InitiativeID and VendorID are your join keys.

---

## Snapshot of the seed data

- 7 initiatives, $1.99M total budget, ~$1.0M spent
- 52 intake requests, 13 still uncategorized for the flow to handle
- 8 vendor SOWs with contract value, spend, and monthly burn
- 18 champions across 9 business units
- 14 workshop sessions with attendance and satisfaction scores
