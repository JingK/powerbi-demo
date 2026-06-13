# powerbi-demo — call the Power BI REST API

Lists your Power BI **workspaces** and the **datasets** in your "My workspace".
Works with a **Microsoft Fabric trial** account (Fabric includes Power BI).

```
powerbi-demo/
  list_workspaces.py    # python list_workspaces.py
  requirements.txt
```

## How authentication works (the easy way)

Instead of registering an app in Azure, this demo borrows a token from the
**Azure CLI**:

```
az login  ──▶  Azure CLI holds your sign-in
                    │
                    ▼
   the script asks: az account get-access-token (for Power BI)
                    │
                    ▼
   it calls the Power BI REST API with that token
```

## Setup

```bash
# 1. Install the Azure CLI (macOS):
brew install azure-cli

# 2. Sign in with your Microsoft Fabric account:
az login

# 3. Set up this project:
cd powerbi-demo
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
```

## Run it

```bash
python list_workspaces.py
```

Expected output (will vary with your account):

```
Got a Power BI token from the Azure CLI.

Workspaces you can see (1):
  - My Team Workspace  (id: 3f2a...)

Datasets in your 'My workspace' (2):
  - Sales Sample  (id: a91c...)
  - Financials    (id: 7b30...)
```

A brand-new trial may show **0 workspaces / 0 datasets** — that's normal.
Publish a report or upload a dataset in the Power BI service, then re-run.

## Troubleshooting

| You see... | Meaning / fix |
|---|---|
| `Azure CLI not found` | Install it: `brew install azure-cli` |
| `Did you run az login?` | Run `az login` and sign in |
| `Unauthorized (401)` | Token expired — run `az login` again |
| `Forbidden (403)` | Your account/tenant blocks Power BI API access (often a work tenant — ask IT, or use a personal trial tenant) |

## Part 2 — explore a dataset and run DAX (`explore_more.py`)

```bash
python explore_more.py                 # guided tour of the RetentionModel dataset
python explore_more.py "EVALUATE ROW(\"rate\", [F2F Retention Rate])"   # your own DAX
```

The guided tour lists dataflows, the model's tables and measures, and computes
live KPIs by running DAX queries through the `executeQueries` endpoint:

```
=== Retention KPIs (live numbers) ===
  Eligible Students: 9080
  Retained Students: 6400
  F2F Retention Rate: 70.5%
  Award Recipients: 263
```

> Tip: to discover a model's tables/measures, query `EVALUATE INFO.VIEW.TABLES()`
> or `EVALUATE INFO.VIEW.MEASURES()` — they work even when `INFO.TABLES()` doesn't.

## Restyling a report — `retention_theme.json`

The REST API can't redesign a report's visuals, but a **theme** restyles colors,
fonts, and card styling in one click. To apply `retention_theme.json`:

1. Open the report in the **Power BI service** (or Power BI Desktop).
2. **View → Themes → Browse for themes**.
3. Select `retention_theme.json`.

The report instantly adopts the new palette, fonts, and rounded card styling.
Tweak the hex values in the file and re-import to iterate on the look.

## What else to try

- **List reports:** `GET {BASE_URL}/reports`.
- **Refresh a dataset:** `POST {BASE_URL}/datasets/{id}/refreshes`.
- Full reference: the
  [Power BI REST API docs](https://learn.microsoft.com/rest/api/power-bi/).
