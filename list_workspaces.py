#!/usr/bin/env python3
"""
A tiny, beginner-friendly Power BI REST API demo.

It lists your Power BI workspaces and, inside each one, the datasets and
reports it contains — using a token from the Azure CLI (so there's no app
registration to set up).

Prerequisites (one time):
    1. Install the Azure CLI.
    2. Run:  az login --allow-no-subscriptions   (sign in with your Fabric account)

Then run:
    python list_workspaces.py

How auth works here:
    This script shells out to the Azure CLI to get a short-lived access token
    scoped to the Power BI API, then calls the REST API with it. Your Fabric
    trial includes Power BI, so the same account works.
"""

import sys
import json
import subprocess

import requests

# The Power BI REST API base URL. "myorg" means "the signed-in user's org".
BASE_URL = "https://api.powerbi.com/v1.0/myorg"

# The resource (audience) the token must be scoped to for Power BI.
POWERBI_RESOURCE = "https://analysis.windows.net/powerbi/api"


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


def get(url, token):
    """Make an authenticated GET request to the Power BI API and return JSON."""
    response = requests.get(url, headers={"Authorization": f"Bearer {token}"})
    if response.status_code == 401:
        sys.exit("Unauthorized (401). Your token may be expired — run `az login` again.")
    if response.status_code == 403:
        sys.exit(
            "Forbidden (403). Your account may lack Power BI API access, or a "
            "tenant setting blocks it. Try the Power BI admin portal settings."
        )
    response.raise_for_status()
    return response.json()


def main():
    token = get_access_token()
    print("Got a Power BI token from the Azure CLI.\n")

    # List the workspaces (called "groups" in the API) you belong to.
    workspaces = get(f"{BASE_URL}/groups", token).get("value", [])
    print(f"Found {len(workspaces)} workspace(s).\n")

    # For each workspace, look inside for datasets and reports.
    for ws in workspaces:
        ws_id = ws["id"]
        print(f"📁 {ws['name']}")

        # Datasets live at /groups/{id}/datasets
        datasets = get(f"{BASE_URL}/groups/{ws_id}/datasets", token).get("value", [])
        if datasets:
            print(f"   Datasets ({len(datasets)}):")
            for ds in datasets:
                print(f"     - {ds['name']}")
        else:
            print("   Datasets: (none)")

        # Reports live at /groups/{id}/reports
        reports = get(f"{BASE_URL}/groups/{ws_id}/reports", token).get("value", [])
        if reports:
            print(f"   Reports ({len(reports)}):")
            for rp in reports:
                # webUrl opens the report in the Power BI service.
                print(f"     - {rp['name']}  ->  {rp.get('webUrl', '(no link)')}")
        else:
            print("   Reports: (none)")

        print()


if __name__ == "__main__":
    main()
