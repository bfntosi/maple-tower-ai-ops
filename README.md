# Maple Tower REIT AI Ops

A reporting and analysis layer for an internal AI program, built end to end on
Microsoft 365 with no premium licensing.

Maple Tower REIT is fictional. The company, the people, the vendors and the
numbers are all synthetic, generated from a seeded Python script in this repo.
The problem it models is not fictional.

## Why this exists

Organizations stand up internal AI programs. Initiatives get funded, vendors get
contracted, workshops get run, and requests pile up from business units who want
something built. Then somebody asks how the program is doing, and the answer
lives in whichever spreadsheet the person running it happens to own.

That was the problem I wanted to work through. Not the AI itself, the operating
layer around it. What is running, what it cost, what came back, and who is
actually engaging with it.

## What is here

![Program Health](images/program-health.png)

Five SharePoint Lists as the data foundation. Three Excel workbooks doing the
calculation work through Power Query. A Power BI semantic model on top of the
same source, with three report pages.

**Data layer.** Initiatives, Vendors, Workshops, Champions and an Intake Queue.
Initiatives was built by hand to learn the manual flow and its failure modes. The
other four were provisioned with an idempotent PnP PowerShell script, so a
re-run creates only what is missing. That script is in `/scripts` and it is also
the definitive column spec, since every field type and choice value is declared
in it.

**Calculation layer.** Three workbooks in `/workbooks`, each pulling live from
SharePoint. Budget versus actual, vendor spend with a runway calculation, and an
ROI ledger. Each uses a two-sheet pattern, query output on one sheet and analysis
on the other, so a refresh that resizes the table cannot break the formulas.

**Model layer.** A star schema with dedicated Calendar and BusinessUnits
dimensions, seven relationships, and all measures in their own table. Report
pages in `/images`, the file itself in `/report`.

## Decisions worth explaining

Most of the interesting work was about what the data could not support.

**The business unit dimension is built separately.** The Initiatives table only
contains seven of the nine units. Letting it act as the authority would quietly
drop two units from every breakdown, and nothing on the page would tell you.

**One relationship is inactive on purpose.** Intake to Initiatives creates an
ambiguous filter path. Rather than leave Power BI to resolve it, the relationship
is disabled and stays disabled.

**Workshops cannot join on business unit at all.** The source records how many
units attended a session, not which ones. So it connects on date through the
Calendar dimension and does nothing else, because forcing that join would have
produced numbers that looked fine and meant nothing.

**Relationships were audited, not eyeballed.** Power BI infers cardinality from
the data, and on tables this small coincidental uniqueness fools it regularly.
`EVALUATE INFO.RELATIONSHIPS()` gives you what the model actually contains.

**Blended ROI excludes Discovery and On Hold.** Two initiatives have no returns
because they have not launched. Including them drags the headline from 2.5x to
2.0x and reads as underperformance rather than as work that has not started. The
exclusion lives in the measure itself rather than in a visual filter, so anyone
opening the model can see the scope, and the page states the caveat.

![Product Analytics](images/product-analytics.png)

## What the reporting surfaced

**Half of all vendor spend is not attached to any initiative.** Roughly $722.7K
sits at program level. The project budget view is structurally blind to it, so
every initiative looks cheaper than the program actually is. This is the finding
I would take to a program lead first, because it is a gap in how the money is
tracked rather than a number on a chart.

**The renewal flag points at the wrong contract.** Renewal is flagged on end
date, which has nothing to do with whether the money runs out first. Against
total monthly burn of $153.4K, three contracts exhaust their remaining value
inside three months. The worst has about 1.6 months left and an end date in
mid 2027. None of the three is flagged. The one contract that is flagged has
nearly twelve months of runway.

**Budget concentration sits at the least proven stage.** Pilot holds the largest
budget and has spent the least of it, and carries the lowest ROI multiple of any
active stage. Returns climb with maturity, Live 3.6x, Scaling 3.0x, Pilot 1.7x.
Worth noting that the causation is not obvious. Initiatives with better returns
may be the ones that get promoted, which would make this selection rather than
maturation.

**Two business units have no AI initiatives at all**, despite having champions
and attending workshops. Engagement without funded work is its own signal.

![Engagement and Adoption](images/engagement-adoption.png)

## What is not built

The reporting layer is complete. Three further stages were scoped and are not.

**Intake form and auto categorization.** A Power Apps form writing into the
Intake Queue, plus a flow that fills the blank AICategory field on new requests.
The seed data deliberately leaves 13 rows uncategorized so the flow has something
to do. This one is blocked rather than merely unbuilt. AI Builder is the obvious
tool and it is premium, so it is not available on Business Basic. The
categorization step would have to run through an HTTP call to a small service or
straight to a model API, and I have not settled which, or confirmed the standard
connectors permit it on this licence.

**Weekly digest.** A Python script reading through Microsoft Graph and emailing a
one page summary. No code, and the existing tenant auth is PnP PowerShell rather
than a Graph app registration, so that groundwork is outstanding too.

**Predictive layer.** ROI forecasting, demand forecasting, and a constrained
capital allocator. Worth being blunt about the data problem here: seven
initiatives is not a training set. Any model built on this would demonstrate a
method, not produce a number anyone should act on.

## Constraints that shaped this

The tenant is Microsoft 365 Business Basic. Power BI Pro is not included, so
nothing is published to the Power BI Service. There is no workspace, no scheduled
refresh and no shareable link. The screenshots in this repo are how anyone other
than me sees the dashboards.

That ceiling is the reason Stage 4 is stuck, and it is a fairly ordinary
situation. Most organizations have licence tiers that block the obvious path, and
the work is deciding what to do instead.

## Repository layout

```
/data         Seed CSVs, synthetic, generated with a fixed seed
/scripts      PnP provisioning script and the data generator
/workbooks    Three Excel workbooks with Power Query connections
/report       Power BI file
/theme        Power BI theme JSON
/images       Report page screenshots
/docs         Build log, schema reference, project status
```

## Notes on running this

The scripts will not run against this repo as-is. The provisioning script needs a
SharePoint tenant and an Entra ID app registration, and the workbooks and report
authenticate against lists that only exist in mine. The data generator runs
anywhere and reproduces the CSVs exactly.

They are here to be read rather than executed.

## Colour and layout

The theme in `/theme` is the palette used across all three pages. Teal is an
actual measured value, light grey is context such as budget or target. Green,
amber and red appear only where something is genuinely a status, which is intake
queue state and risk level. Nothing else gets colour, because a threshold you
made up is worse than no threshold at all.
