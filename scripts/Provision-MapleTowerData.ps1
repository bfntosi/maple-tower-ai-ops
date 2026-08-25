<#
.SYNOPSIS
    Provisions the Maple Tower REIT AI Ops data layer on SharePoint.

.DESCRIPTION
    Creates four Microsoft Lists with their columns, choice values, and seed
    data:
        - Vendors        (from vendor_sow.csv)
        - Workshops      (from workshops.csv)
        - Champions      (from champions.csv)
        - Intake Queue   (from intake_queue.csv)

    The Initiatives list was built manually first and is not touched here.

    This is idempotent: lists and fields that already exist are skipped, so
    re-running is safe.

.PARAMETER SiteUrl
    Full URL of the SharePoint site, e.g.
    https://btosi.sharepoint.com/sites/MapleTowerREITAIOps

.PARAMETER ClientId
    Application (Client) ID of the Entra app you registered with
    Register-PnPEntraIDAppForInteractiveLogin.

.PARAMETER CsvFolder
    Local folder that contains the four CSV files listed above.

.EXAMPLE
    .\Provision-MapleTowerData.ps1 `
        -SiteUrl "https://btosi.sharepoint.com/sites/MapleTowerREITAIOps" `
        -ClientId "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx" `
        -CsvFolder "C:\MapleTower\data"
#>

param(
    [Parameter(Mandatory)] [string] $SiteUrl,
    [Parameter(Mandatory)] [string] $ClientId,
    [Parameter(Mandatory)] [string] $CsvFolder
)

$ErrorActionPreference = 'Stop'

# -----------------------------------------------------------------------------
# Connect, reusing an existing PnP session if there is one.
# -----------------------------------------------------------------------------
try {
    $web = Get-PnPWeb -ErrorAction Stop
    Write-Host "Already connected to: $($web.Title)" -ForegroundColor Green
} catch {
    Write-Host "Connecting to $SiteUrl ..." -ForegroundColor Cyan
    Connect-PnPOnline -Url $SiteUrl -Interactive -ClientId $ClientId
}

# -----------------------------------------------------------------------------
# Helper functions. Each one is idempotent: it checks for existence first
# and skips if already present, so the script can be re-run.
# -----------------------------------------------------------------------------

function Ensure-List {
    param([string]$Title)
    $existing = Get-PnPList -Identity $Title -ErrorAction SilentlyContinue
    if ($existing) {
        Write-Host "  List '$Title' already exists, skipping" -ForegroundColor Yellow
    } else {
        New-PnPList -Title $Title -Template GenericList -EnableContentTypes:$false | Out-Null
        Write-Host "  Created list '$Title'" -ForegroundColor Green
    }
}

function Rename-TitleField {
    # The default Title column always exists. We rename its display label
    # but its internal name stays "Title", which we use when setting values.
    param([string]$ListName, [string]$NewDisplayName)
    Set-PnPField -List $ListName -Identity "Title" -Values @{Title = $NewDisplayName} | Out-Null
    Write-Host "  Renamed Title to '$NewDisplayName' on '$ListName'" -ForegroundColor Gray
}

function Ensure-Field {
    param(
        [string]   $ListName,
        [string]   $InternalName,
        [string]   $DisplayName,
        [string]   $Type,
        [string[]] $Choices = $null
    )
    $existing = Get-PnPField -List $ListName -Identity $InternalName -ErrorAction SilentlyContinue
    if ($existing) {
        Write-Host "    Field '$InternalName' exists, skipping" -ForegroundColor Yellow
        return
    }
    $params = @{
        List             = $ListName
        InternalName     = $InternalName
        DisplayName      = $DisplayName
        Type             = $Type
        AddToDefaultView = $true
    }
    if ($Choices) { $params.Choices = $Choices }
    Add-PnPField @params | Out-Null
    Write-Host "    Added field $InternalName ($Type)" -ForegroundColor Gray
}

# -----------------------------------------------------------------------------
# Shared schema bits
# -----------------------------------------------------------------------------

$BusinessUnits = @(
    "Asset Management","Property Operations","Sustainability & ESG",
    "Investments & Development","Finance","Investor Relations",
    "Tenant Experience","Leasing","IT & Digital"
)

# =============================================================================
# LIST: Vendors
# =============================================================================
Write-Host "`n== Vendors ==" -ForegroundColor Cyan
Ensure-List "Vendors"
Rename-TitleField "Vendors" "VendorID"

Ensure-Field "Vendors" "VendorName"          "VendorName"          "Text"
Ensure-Field "Vendors" "Category"            "Category"            "Choice"   @("Energy / ML","Document AI","Process Automation","Conversational AI","IoT / Predictive","Advisory","Data Engineering","AI Governance")
Ensure-Field "Vendors" "LinkedInitiativeID"  "LinkedInitiativeID"  "Text"
Ensure-Field "Vendors" "ContractType"        "ContractType"        "Choice"   @("Fixed Fee","Time & Materials","Subscription","Retainer")
Ensure-Field "Vendors" "SOWNumber"           "SOWNumber"           "Text"
Ensure-Field "Vendors" "ContractValueCAD"    "ContractValueCAD"    "Currency"
Ensure-Field "Vendors" "SpendToDateCAD"      "SpendToDateCAD"      "Currency"
Ensure-Field "Vendors" "BurnRatePerMonthCAD" "BurnRatePerMonthCAD" "Currency"
Ensure-Field "Vendors" "StartDate"           "StartDate"           "DateTime"
Ensure-Field "Vendors" "EndDate"             "EndDate"             "DateTime"
Ensure-Field "Vendors" "VendorStatus"        "Status"              "Choice"   @("Active","Closed")
Ensure-Field "Vendors" "RenewalDue"          "RenewalDue"          "Choice"   @("Yes","No")

$rows = Import-Csv -Path (Join-Path $CsvFolder "vendor_sow.csv")
Write-Host "  Importing $($rows.Count) rows..." -ForegroundColor Cyan
foreach ($r in $rows) {
    Add-PnPListItem -List "Vendors" -Values @{
        Title               = $r.VendorID
        VendorName          = $r.VendorName
        Category            = $r.Category
        LinkedInitiativeID  = $r.LinkedInitiativeID
        ContractType        = $r.ContractType
        SOWNumber           = $r.SOWNumber
        ContractValueCAD    = [decimal]$r.ContractValueCAD
        SpendToDateCAD      = [decimal]$r.SpendToDateCAD
        BurnRatePerMonthCAD = [decimal]$r.BurnRatePerMonthCAD
        StartDate           = [datetime]$r.StartDate
        EndDate             = [datetime]$r.EndDate
        VendorStatus        = $r.Status
        RenewalDue          = $r.RenewalDue
    } | Out-Null
}
Write-Host "  Done." -ForegroundColor Green

# =============================================================================
# LIST: Workshops
# =============================================================================
Write-Host "`n== Workshops ==" -ForegroundColor Cyan
Ensure-List "Workshops"
Rename-TitleField "Workshops" "SessionID"

Ensure-Field "Workshops" "EventDate"                "Date"                     "DateTime"
Ensure-Field "Workshops" "Topic"                    "Topic"                    "Text"
Ensure-Field "Workshops" "Facilitator"              "Facilitator"              "Text"
Ensure-Field "Workshops" "Format"                   "Format"                   "Choice" @("In Person","Virtual","Hybrid")
Ensure-Field "Workshops" "Attendees"                "Attendees"                "Number"
Ensure-Field "Workshops" "BusinessUnitsRepresented" "BusinessUnitsRepresented" "Number"
Ensure-Field "Workshops" "SatisfactionScore"        "SatisfactionScore"        "Number"

$rows = Import-Csv -Path (Join-Path $CsvFolder "workshops.csv")
Write-Host "  Importing $($rows.Count) rows..." -ForegroundColor Cyan
foreach ($r in $rows) {
    Add-PnPListItem -List "Workshops" -Values @{
        Title                    = $r.SessionID
        EventDate                = [datetime]$r.Date
        Topic                    = $r.Topic
        Facilitator              = $r.Facilitator
        Format                   = $r.Format
        Attendees                = [int]$r.Attendees
        BusinessUnitsRepresented = [int]$r.BusinessUnitsRepresented
        SatisfactionScore        = [decimal]$r.SatisfactionScore
    } | Out-Null
}
Write-Host "  Done." -ForegroundColor Green

# =============================================================================
# LIST: Champions
# =============================================================================
Write-Host "`n== Champions ==" -ForegroundColor Cyan
Ensure-List "Champions"
Rename-TitleField "Champions" "ChampionID"

Ensure-Field "Champions" "ChampionName"     "Name"             "Text"
Ensure-Field "Champions" "BusinessUnit"     "BusinessUnit"     "Choice"   $BusinessUnits
Ensure-Field "Champions" "Role"             "Role"             "Choice"   @("Analyst","Manager","Director","Coordinator","Specialist")
Ensure-Field "Champions" "DateOnboarded"    "DateOnboarded"    "DateTime"
Ensure-Field "Champions" "SessionsAttended" "SessionsAttended" "Number"
Ensure-Field "Champions" "EngagementScore"  "EngagementScore"  "Number"
Ensure-Field "Champions" "Active"           "Active"           "Choice"   @("Yes","No")

$rows = Import-Csv -Path (Join-Path $CsvFolder "champions.csv")
Write-Host "  Importing $($rows.Count) rows..." -ForegroundColor Cyan
foreach ($r in $rows) {
    Add-PnPListItem -List "Champions" -Values @{
        Title            = $r.ChampionID
        ChampionName     = $r.Name
        BusinessUnit     = $r.BusinessUnit
        Role             = $r.Role
        DateOnboarded    = [datetime]$r.DateOnboarded
        SessionsAttended = [int]$r.SessionsAttended
        EngagementScore  = [int]$r.EngagementScore
        Active           = $r.Active
    } | Out-Null
}
Write-Host "  Done." -ForegroundColor Green

# =============================================================================
# LIST: Intake Queue
# =============================================================================
# Twist: the CSV has a Title column for the request title, so we keep the
# default Title field (renamed to RequestID for display) for the RequestID
# value, and add a separate field for the request's actual title text.
Write-Host "`n== Intake Queue ==" -ForegroundColor Cyan
Ensure-List "Intake Queue"
Rename-TitleField "Intake Queue" "RequestID"

Ensure-Field "Intake Queue" "RequestTitle"       "Title"              "Text"
Ensure-Field "Intake Queue" "BusinessUnit"       "BusinessUnit"       "Choice"   $BusinessUnits
Ensure-Field "Intake Queue" "SubmittedBy"        "SubmittedBy"        "Text"
Ensure-Field "Intake Queue" "DateSubmitted"      "DateSubmitted"      "DateTime"
Ensure-Field "Intake Queue" "RequestType"        "RequestType"        "Choice"   @("Automation","Analytics","GenAI / Copilot","Forecasting","Document Processing","Chatbot")
Ensure-Field "Intake Queue" "Priority"           "Priority"           "Choice"   @("Low","Medium","High","Critical")
Ensure-Field "Intake Queue" "RequestStatus"      "Status"             "Choice"   @("New","Triaged","Approved","Rejected","Converted","On Hold")
Ensure-Field "Intake Queue" "AICategory"         "AICategory"         "Choice"   @("Operational efficiency","Customer experience","Revenue growth","Compliance & risk","Cost reduction")
Ensure-Field "Intake Queue" "EstimatedEffort"    "EstimatedEffort"    "Choice"   @("S","M","L","XL")
Ensure-Field "Intake Queue" "LinkedInitiativeID" "LinkedInitiativeID" "Text"

$rows = Import-Csv -Path (Join-Path $CsvFolder "intake_queue.csv")
Write-Host "  Importing $($rows.Count) rows..." -ForegroundColor Cyan
foreach ($r in $rows) {
    # Build the value bag, but omit empty optional fields so blank cells
    # really stay blank rather than getting an empty-string value.
    $values = @{
        Title           = $r.RequestID
        RequestTitle    = $r.Title
        BusinessUnit    = $r.BusinessUnit
        SubmittedBy     = $r.SubmittedBy
        DateSubmitted   = [datetime]$r.DateSubmitted
        RequestType     = $r.RequestType
        Priority        = $r.Priority
        RequestStatus   = $r.Status
        EstimatedEffort = $r.EstimatedEffort
    }
    if ($r.AICategory)         { $values.AICategory         = $r.AICategory }
    if ($r.LinkedInitiativeID) { $values.LinkedInitiativeID = $r.LinkedInitiativeID }

    Add-PnPListItem -List "Intake Queue" -Values $values | Out-Null
}
Write-Host "  Done." -ForegroundColor Green

Write-Host "`nAll four lists provisioned. Check the SharePoint site." -ForegroundColor Green
