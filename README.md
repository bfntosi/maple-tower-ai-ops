# maple-tower-ai-ops

Reporting and analysis layer for an internal AI program using **SharePoint**, **Power Query**, and **Power BI**.

## Overview

This repository defines a lightweight analytics foundation for tracking AI program activity and outcomes:

- **SharePoint** acts as the operational system of record for submissions and review updates.
- **Power Query** extracts, normalizes, and enriches SharePoint data for analytics use.
- **Power BI** models and visualizes the curated dataset for leadership and operations reporting.

## Data Flow

1. Program data is entered and maintained in SharePoint lists.
2. Power Query connects to SharePoint list endpoints and applies reusable transformations.
3. Curated tables are loaded into Power BI semantic models.
4. Dashboards expose KPI trends, delivery health, and adoption insights.

## SharePoint Source Model

Recommended core fields for each AI initiative:

- `InitiativeId` (text, unique)
- `Team` (choice/text)
- `Owner` (person)
- `UseCase` (text)
- `Status` (choice: Planned, In Progress, Pilot, Production, On Hold)
- `StartDate` (date)
- `TargetDate` (date)
- `ActualDate` (date, nullable)
- `BusinessValueUSD` (number, nullable)
- `HoursSavedMonthly` (number, nullable)
- `RiskLevel` (choice: Low, Medium, High)
- `LastUpdated` (datetime)

## Power Query Transformation Guidance

Apply the following baseline transformations:

- Expand only required SharePoint fields.
- Standardize data types for all KPI columns.
- Normalize status values and trim text fields.
- Add derived columns:
  - `IsDelivered`
  - `DaysToTarget`
  - `IsLate`
- Keep transformation steps deterministic and refresh-safe.

## Power BI Reporting Scope

Minimum dashboard views:

- **Portfolio Summary**: counts by status, owner, team.
- **Delivery Performance**: on-time vs late delivery trend.
- **Value Tracking**: aggregated business value and time savings.
- **Risk & Exceptions**: high-risk initiatives and stale updates.

Suggested KPIs:

- Total initiatives
- Production initiatives
- On-time delivery rate
- Estimated value realized (USD)
- Monthly hours saved

## Operating Model

- Refresh cadence: daily scheduled refresh.
- Access model: workspace app with role-based audience segmentation.
- Governance: data owners validate SharePoint records weekly.

## Next Steps

1. Create the SharePoint list with the source model fields above.
2. Implement Power Query transformations in the dataset.
3. Build and publish the initial Power BI report pages listed above.
4. Add data quality checks for missing owners, dates, and status values.
