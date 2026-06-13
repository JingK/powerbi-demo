#!/usr/bin/env python3
"""
Power BI demo, part 2 — explore a dataset and run real DAX queries.

By default it inspects the RetentionModel dataset:
  - lists dataflows across your workspaces
  - lists the model's tables and measures
  - computes the retention KPIs (real numbers from your data)

Usage:
    python explore_more.py                 # the guided tour above
    python explore_more.py "EVALUATE ..."  # run your own DAX query instead

Prerequisites: `az login --allow-no-subscriptions` (same as list_workspaces.py).
"""

import sys
import json
import subprocess

import requests

BASE_URL = "https://api.powerbi.com/v1.0/myorg"
POWERBI_RESOURCE = "https://analysis.windows.net/powerbi/api"

TARGET_DATASET = "RetentionModel"

# A small KPI query built from the measures that exist in this model.
KPI_DAX = (
    'EVALUATE ROW('
    '"Eligible Students", [Eligible Students], '
    '"Retained Students", [Retained Students], '
    '"F2F Retention Rate", [F2F Retention Rate], '
    '"Award Recipients", [Award Recipients in cohort]'
    ')'
)


def get_access_token():
    """Ask the Azure CLI for a Power BI access token (requires `az login` first)."""
    try:
        result = subprocess.run(
            ["az", "account", "get-access-token", "--resource", POWERBI_RESOURCE],
            capture_output=True,
            text=True,
        )
    except FileNotFoundError:
        sys.exit("Azure CLI not found. Install it, then run `az login`.")
    if result.returncode != 0:
        print("Could not get an access token. Did you run `az login`?")
        print(result.stderr.strip())
        sys.exit(1)
    return json.loads(result.stdout)["accessToken"]


def api_get(url, token):
    response = requests.get(url, headers={"Authorization": f"Bearer {token}"})
    response.raise_for_status()
    return response.json()


def run_dax(token, group_id, dataset_id, dax):
    """Run a DAX query against a dataset via the executeQueries endpoint."""
    url = f"{BASE_URL}/groups/{group_id}/datasets/{dataset_id}/executeQueries"
    body = {"queries": [{"query": dax}], "serializerSettings": {"includeNulls": True}}
    response = requests.post(
        url,
        headers={"Authorization": f"Bearer {token}", "Content-Type": "application/json"},
        json=body,
    )
    if response.status_code == 403:
        sys.exit(
            "Forbidden (403). The 'Dataset Execute Queries REST API' tenant setting "
            "may be off, or you need Build permission on the dataset."
        )
    if response.status_code >= 400:
        # Surface the real Power BI error instead of a generic message.
        sys.exit(f"Query failed (HTTP {response.status_code}): {response.text[:300]}")
    return response.json()["results"][0]["tables"][0]["rows"]


def list_dataflows(token, workspaces):
    print("=== Dataflows ===")
    found = False
    for ws in workspaces:
        for flow in api_get(f"{BASE_URL}/groups/{ws['id']}/dataflows", token).get("value", []):
            found = True
            print(f"  📊 {flow['name']}  (workspace: {ws['name']})")
    if not found:
        print("  (no dataflows found)")
    print()


def find_dataset(token, workspaces, name):
    for ws in workspaces:
        for ds in api_get(f"{BASE_URL}/groups/{ws['id']}/datasets", token).get("value", []):
            if ds["name"] == name:
                return ws["id"], ds["id"]
    return None, None


def main():
    token = get_access_token()
    workspaces = api_get(f"{BASE_URL}/groups", token).get("value", [])

    list_dataflows(token, workspaces)

    group_id, dataset_id = find_dataset(token, workspaces, TARGET_DATASET)
    if not dataset_id:
        print(f"Could not find a dataset named {TARGET_DATASET!r}.")
        return

    # If the user passed their own DAX, just run that and stop.
    if len(sys.argv) > 1:
        dax = " ".join(sys.argv[1:])
        print(f"=== Custom query against {TARGET_DATASET} ===\n  DAX: {dax}\n")
        for i, row in enumerate(run_dax(token, group_id, dataset_id, dax)[:20], 1):
            print(f"  Row {i}: {row}")
        return

    # Otherwise: a guided tour of the model.
    print(f"=== Tables in {TARGET_DATASET} ===")
    for row in run_dax(token, group_id, dataset_id, "EVALUATE INFO.VIEW.TABLES()"):
        if not row.get("[IsHidden]"):
            print(f"  - {row['[Name]']}  ({row.get('[StorageMode]', '')})")

    print(f"\n=== Measures in {TARGET_DATASET} ===")
    for row in run_dax(token, group_id, dataset_id, "EVALUATE INFO.VIEW.MEASURES()"):
        print(f"  - {row['[Name]']}  (on table {row.get('[Table]', '')})")

    print(f"\n=== Retention KPIs (live numbers) ===")
    for row in run_dax(token, group_id, dataset_id, KPI_DAX):
        for key, value in row.items():
            label = key.strip("[]")
            # Show the retention rate as a percentage.
            if "Rate" in label and isinstance(value, (int, float)):
                print(f"  {label}: {value:.1%}")
            else:
                print(f"  {label}: {value}")


if __name__ == "__main__":
    main()
