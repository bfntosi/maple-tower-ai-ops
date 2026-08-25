"""
Maple Tower REIT - AI Ops seed data generator
================================================
Generates five interconnected datasets for the internal AI & Digital
Innovation team's tracking system. Output is CSV, ready to import into
Microsoft Lists (or load via Power Query into Excel / Power BI).

Company context:
    Maple Tower REIT is a fictional mid-sized Canadian commercial real
    estate operator. The AI & Digital Innovation team runs a small
    portfolio of AI initiatives, takes in requests from business units,
    manages vendor contracts, and runs a champions / workshop program to
    drive adoption.

Tables produced:
    1. initiatives.csv   - the active AI initiative portfolio
    2. intake_queue.csv  - AI requests submitted by business units
    3. vendor_sow.csv    - vendor statements of work and spend
    4. champions.csv     - the champions roster across business units
    5. workshops.csv     - enablement / workshop sessions and attendance

All money is CAD. Period covered: Jan 2025 to Jun 2026.

Author: Bruno Tosi (portfolio project)
"""

import numpy as np
import pandas as pd
from datetime import date, timedelta

# Fixed seed so the data is reproducible run to run.
RNG = np.random.default_rng(42)

PERIOD_START = date(2025, 1, 6)
TODAY = date(2026, 6, 7)

BUSINESS_UNITS = [
    "Asset Management",
    "Property Operations",
    "Sustainability & ESG",
    "Investments & Development",
    "Finance",
    "Investor Relations",
    "Tenant Experience",
    "Leasing",
    "IT & Digital",
]

PEOPLE = [
    "Amara Okafor", "Daniel Cheng", "Priya Nair", "Lucas Moreau",
    "Sofia Ramos", "Ethan Brooks", "Nadia Haddad", "Marcus Bennett",
    "Yuki Tanaka", "Olivia Stewart", "Rafael Costa", "Hannah Klein",
    "Devon Wallace", "Fatima Saleh", "Liam Gallagher", "Grace Adeyemi",
    "Tomas Novak", "Isabelle Roy", "Arjun Mehta", "Chloe Dubois",
]


def rand_date(start: date, end: date) -> date:
    """Uniform random date in [start, end]."""
    span = (end - start).days
    return start + timedelta(days=int(RNG.integers(0, max(span, 1) + 1)))


def person() -> str:
    return PEOPLE[RNG.integers(0, len(PEOPLE))]


# ---------------------------------------------------------------------------
# 1. INITIATIVE PORTFOLIO
# ---------------------------------------------------------------------------
# Hand-authored so each initiative is a realistic commercial real estate
# AI use case. Spend and ROI are derived from stage below.

initiatives_seed = [
    dict(id="INIT-001", name="Lease Abstraction AI", bu="Asset Management",
         stage="Live", problem="Manual lease abstraction takes 4-6 hours per lease",
         budget=320000, vendor="VEN-002",
         desc="Extracts key terms, dates and clauses from lease PDFs into a structured database."),
    dict(id="INIT-002", name="Tenant Service Assistant", bu="Tenant Experience",
         stage="Scaling", problem="After-hours tenant requests sit unanswered until morning",
         budget=280000, vendor="VEN-004",
         desc="Conversational assistant that triages tenant requests and routes work orders."),
    dict(id="INIT-003", name="Energy Optimization ML", bu="Sustainability & ESG",
         stage="Pilot", problem="HVAC runs on static schedules regardless of occupancy",
         budget=450000, vendor="VEN-001",
         desc="Predicts building load and tunes HVAC setpoints to cut energy use and emissions."),
    dict(id="INIT-004", name="Predictive Maintenance", bu="Property Operations",
         stage="Pilot", problem="Equipment fails without warning, driving emergency call-outs",
         budget=390000, vendor="VEN-005",
         desc="Flags elevators, chillers and pumps likely to fail before they do."),
    dict(id="INIT-005", name="Deal Screening Copilot", bu="Investments & Development",
         stage="Discovery", problem="Analysts spend days screening acquisition opportunities",
         budget=180000, vendor=None,
         desc="Summarizes offering memoranda and scores deals against investment criteria."),
    dict(id="INIT-006", name="Invoice Processing Automation", bu="Finance",
         stage="Live", problem="AP team keys 1,200+ vendor invoices a month by hand",
         budget=150000, vendor="VEN-003",
         desc="OCR plus rules to read, code and route vendor invoices for approval."),
    dict(id="INIT-007", name="Portfolio Market Intelligence", bu="Investor Relations",
         stage="On Hold", problem="Market and comparable data is scattered and manually compiled",
         budget=220000, vendor=None,
         desc="Aggregates market signals into a quarterly portfolio intelligence brief."),
]

# How far through budget each stage tends to be, and the risk it carries.
STAGE_PROFILE = {
    "Discovery": dict(spend=(0.05, 0.15), risk="Low", roi=(0.0, 0.0)),
    "Pilot":     dict(spend=(0.30, 0.55), risk="Medium", roi=(1.2, 2.0)),
    "Scaling":   dict(spend=(0.55, 0.80), risk="Medium", roi=(1.8, 3.0)),
    "Live":      dict(spend=(0.80, 1.00), risk="Low", roi=(2.5, 4.5)),
    "On Hold":   dict(spend=(0.10, 0.30), risk="High", roi=(0.0, 0.0)),
}

initiative_rows = []
for s in initiatives_seed:
    prof = STAGE_PROFILE[s["stage"]]
    spend_pct = RNG.uniform(*prof["spend"])
    actual = round(s["budget"] * spend_pct, -2)  # round to nearest 100
    roi_lo, roi_hi = prof["roi"]
    expected_roi = round(RNG.uniform(roi_lo, roi_hi), 1) if roi_hi > 0 else 0.0
    start = rand_date(PERIOD_START, date(2025, 9, 30))
    # Target go-live a few months out from start
    target = start + timedelta(days=int(RNG.integers(150, 330)))
    initiative_rows.append({
        "InitiativeID": s["id"],
        "InitiativeName": s["name"],
        "BusinessUnit": s["bu"],
        "Stage": s["stage"],
        "Owner": person(),
        "ExecutiveSponsor": person(),
        "ProblemStatement": s["problem"],
        "Description": s["desc"],
        "BudgetCAD": s["budget"],
        "ActualSpendCAD": int(actual),
        "BudgetUsedPct": round(actual / s["budget"] * 100, 1),
        "ExpectedROIMultiple": expected_roi,
        "RiskLevel": prof["risk"],
        "StartDate": start.isoformat(),
        "TargetGoLive": target.isoformat(),
        "PrimaryVendorID": s["vendor"] or "",
    })

initiatives = pd.DataFrame(initiative_rows)


# ---------------------------------------------------------------------------
# 3. VENDOR SOW TRACKER  (built before intake so we can reference initiatives)
# ---------------------------------------------------------------------------
vendors_seed = [
    ("VEN-001", "NorthGrid Energy AI", "Energy / ML", "INIT-003", "Time & Materials"),
    ("VEN-002", "ClausePoint Systems", "Document AI", "INIT-001", "Fixed Fee"),
    ("VEN-003", "Ledgerflow Automation", "Process Automation", "INIT-006", "Fixed Fee"),
    ("VEN-004", "Beacon Conversational", "Conversational AI", "INIT-002", "Subscription"),
    ("VEN-005", "Sentinel Predictive", "IoT / Predictive", "INIT-004", "Time & Materials"),
    ("VEN-006", "Maple Analytics Partners", "Advisory", "", "Retainer"),
    ("VEN-007", "Harbour Data Labs", "Data Engineering", "", "Time & Materials"),
    ("VEN-008", "Aurora Governance Co", "AI Governance", "", "Retainer"),
]

vendor_rows = []
for vid, name, vtype, init_id, ctype in vendors_seed:
    contract = int(RNG.integers(60, 480)) * 1000
    spend_pct = RNG.uniform(0.25, 0.95)
    spend = round(contract * spend_pct, -2)
    start = rand_date(date(2025, 3, 1), date(2025, 12, 31))
    end = start + timedelta(days=int(RNG.integers(360, 660)))
    months_elapsed = max((TODAY - start).days / 30.0, 1)
    burn = round(spend / months_elapsed, -2)
    status = "Active" if end >= TODAY else "Closed"
    renewal = "Yes" if (end - TODAY).days < 90 and status == "Active" else "No"
    vendor_rows.append({
        "VendorID": vid,
        "VendorName": name,
        "Category": vtype,
        "LinkedInitiativeID": init_id,
        "ContractType": ctype,
        "SOWNumber": f"SOW-{RNG.integers(1000, 9999)}",
        "ContractValueCAD": contract,
        "SpendToDateCAD": int(spend),
        "BurnRatePerMonthCAD": int(burn),
        "StartDate": start.isoformat(),
        "EndDate": end.isoformat(),
        "Status": status,
        "RenewalDue": renewal,
    })

vendors = pd.DataFrame(vendor_rows)


# ---------------------------------------------------------------------------
# 2. INTAKE QUEUE
# ---------------------------------------------------------------------------
# A mix of statuses. Some requests have been converted into the active
# initiatives above; most are in earlier triage stages. The AICategory
# field is intentionally left blank for brand-new requests so the
# Power Automate / AI Builder flow has something to categorize in the demo.

intake_templates = [
    ("Automate monthly rent roll reconciliation", "Finance", "Automation",
     "Operational efficiency"),
    ("Summarize tenant satisfaction survey comments", "Tenant Experience", "GenAI / Copilot",
     "Customer experience"),
    ("Predict lease renewal likelihood by tenant", "Leasing", "Forecasting",
     "Revenue growth"),
    ("Auto-classify maintenance tickets by trade", "Property Operations", "Automation",
     "Operational efficiency"),
    ("Draft first-pass investment memos", "Investments & Development", "GenAI / Copilot",
     "Operational efficiency"),
    ("Flag ESG reporting data gaps", "Sustainability & ESG", "Analytics",
     "Compliance & risk"),
    ("Chatbot for internal IT support", "IT & Digital", "Chatbot",
     "Operational efficiency"),
    ("Extract clauses from vendor contracts", "Finance", "Document Processing",
     "Compliance & risk"),
    ("Forecast common area maintenance costs", "Asset Management", "Forecasting",
     "Cost reduction"),
    ("Benchmark portfolio rents against market", "Investor Relations", "Analytics",
     "Revenue growth"),
    ("Automate certificate of insurance tracking", "Leasing", "Automation",
     "Compliance & risk"),
    ("Sentiment analysis on tenant emails", "Tenant Experience", "GenAI / Copilot",
     "Customer experience"),
    ("Detect anomalies in utility billing", "Sustainability & ESG", "Analytics",
     "Cost reduction"),
    ("Generate board meeting summaries", "Investor Relations", "GenAI / Copilot",
     "Operational efficiency"),
    ("Predict equipment failure from sensor data", "Property Operations", "Forecasting",
     "Operational efficiency"),
    ("Auto-route vendor invoices for approval", "Finance", "Automation",
     "Operational efficiency"),
    ("Score acquisition opportunities", "Investments & Development", "Analytics",
     "Revenue growth"),
    ("Summarize new lease documents", "Asset Management", "Document Processing",
     "Operational efficiency"),
]

PRIORITIES = ["Low", "Medium", "High", "Critical"]
PRIORITY_WEIGHTS = [0.25, 0.45, 0.25, 0.05]
# "Converted" is assigned only to the rows explicitly linked to a live
# initiative below, so every converted request points to a real initiative.
STATUS_OPTIONS = ["New", "Triaged", "Approved", "Rejected", "On Hold"]
STATUS_WEIGHTS = [0.22, 0.34, 0.22, 0.14, 0.08]

# Which intake rows map to the initiatives that already exist.
converted_links = {
    "Auto-route vendor invoices for approval": "INIT-006",
    "Predict equipment failure from sensor data": "INIT-004",
    "Score acquisition opportunities": "INIT-005",
}

intake_rows = []
req_n = 1000
for i in range(52):
    tmpl = intake_templates[RNG.integers(0, len(intake_templates))]
    title, bu, rtype, category = tmpl
    submitted = rand_date(PERIOD_START, TODAY)

    if title in converted_links:
        status = "Converted"
        linked = converted_links[title]
    else:
        status = RNG.choice(STATUS_OPTIONS, p=STATUS_WEIGHTS)
        linked = ""

    priority = RNG.choice(PRIORITIES, p=PRIORITY_WEIGHTS)
    # New requests have not been categorized yet -> leave blank for the flow.
    ai_category = "" if status == "New" else category
    effort = RNG.choice(["S", "M", "L", "XL"], p=[0.3, 0.4, 0.2, 0.1])

    intake_rows.append({
        "RequestID": f"REQ-{req_n}",
        "Title": title,
        "BusinessUnit": bu,
        "SubmittedBy": person(),
        "DateSubmitted": submitted.isoformat(),
        "RequestType": rtype,
        "Priority": priority,
        "Status": status,
        "AICategory": ai_category,
        "EstimatedEffort": effort,
        "LinkedInitiativeID": linked,
    })
    req_n += 1

intake = pd.DataFrame(intake_rows).sort_values("DateSubmitted").reset_index(drop=True)


# ---------------------------------------------------------------------------
# 4. CHAMPIONS ROSTER
# ---------------------------------------------------------------------------
champion_rows = []
used = set()
n_champions = 18
for i in range(n_champions):
    name = person()
    # avoid duplicate names where possible
    tries = 0
    while name in used and tries < 10:
        name = person()
        tries += 1
    used.add(name)
    bu = BUSINESS_UNITS[RNG.integers(0, len(BUSINESS_UNITS))]
    onboarded = rand_date(PERIOD_START, date(2026, 3, 31))
    sessions_attended = int(RNG.integers(0, 12))
    engagement = min(100, 30 + sessions_attended * 5 + int(RNG.integers(0, 20)))
    champion_rows.append({
        "ChampionID": f"CHM-{100 + i}",
        "Name": name,
        "BusinessUnit": bu,
        "Role": RNG.choice(["Analyst", "Manager", "Director", "Coordinator", "Specialist"]),
        "DateOnboarded": onboarded.isoformat(),
        "SessionsAttended": sessions_attended,
        "EngagementScore": engagement,
        "Active": "Yes" if RNG.uniform() > 0.12 else "No",
    })

champions = pd.DataFrame(champion_rows)


# ---------------------------------------------------------------------------
# 5. WORKSHOP / ENABLEMENT LOG
# ---------------------------------------------------------------------------
workshop_topics = [
    "AI Foundations for Real Estate Teams",
    "Responsible AI & Governance",
    "Prompting for Property Managers",
    "Copilot in Excel and Outlook",
    "Reading a Model: What ML Can and Cannot Do",
    "Data Quality Basics",
    "Lease Abstraction AI - Hands On",
    "Tenant Assistant - Office Hours",
    "Building Your First Power App",
    "Power Automate for Everyday Work",
    "AI Ethics Case Studies",
    "Measuring AI ROI",
    "Energy Optimization Pilot Review",
    "Champions Quarterly Sync",
]

workshop_rows = []
n_workshops = 14
for i in range(n_workshops):
    topic = workshop_topics[i % len(workshop_topics)]
    wdate = rand_date(date(2025, 3, 1), TODAY)
    attendees = int(RNG.integers(8, 42))
    bus_repr = int(RNG.integers(2, len(BUSINESS_UNITS) + 1))
    satisfaction = round(RNG.uniform(3.6, 4.9), 1)
    workshop_rows.append({
        "SessionID": f"WS-{200 + i}",
        "Date": wdate.isoformat(),
        "Topic": topic,
        "Facilitator": person(),
        "Format": RNG.choice(["In Person", "Virtual", "Hybrid"], p=[0.3, 0.5, 0.2]),
        "Attendees": attendees,
        "BusinessUnitsRepresented": bus_repr,
        "SatisfactionScore": satisfaction,
    })

workshops = pd.DataFrame(workshop_rows).sort_values("Date").reset_index(drop=True)


# ---------------------------------------------------------------------------
# WRITE OUTPUT
# ---------------------------------------------------------------------------
outdir = "/home/claude/maple_tower_data"
import os
os.makedirs(outdir, exist_ok=True)

tables = {
    "initiatives": initiatives,
    "intake_queue": intake,
    "vendor_sow": vendors,
    "champions": champions,
    "workshops": workshops,
}

for name, df in tables.items():
    path = f"{outdir}/{name}.csv"
    df.to_csv(path, index=False)
    print(f"{name+'.csv':22} {len(df):>3} rows  {len(df.columns):>2} cols")

print("\nQuick sanity checks")
print("-------------------")
print("Initiative stages: ", initiatives["Stage"].value_counts().to_dict())
print("Program budget CAD:", f"${initiatives['BudgetCAD'].sum():,}")
print("Program spend  CAD:", f"${initiatives['ActualSpendCAD'].sum():,}")
print("Intake statuses:   ", intake["Status"].value_counts().to_dict())
print("Uncategorized new: ", int((intake['AICategory'] == '').sum()), "requests await the flow")
print("Active vendors:    ", int((vendors['Status'] == 'Active').sum()), "of", len(vendors))
print("Active champions:  ", int((champions['Active'] == 'Yes').sum()), "of", len(champions))
