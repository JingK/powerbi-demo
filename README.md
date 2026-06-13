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

## What to try next

- **List datasets inside a workspace:** call
  `GET {BASE_URL}/groups/{workspaceId}/datasets`.
- **List reports:** `GET {BASE_URL}/reports`.
- **Run a query / refresh a dataset:** see the
  [Power BI REST API reference](https://learn.microsoft.com/rest/api/power-bi/).
```
