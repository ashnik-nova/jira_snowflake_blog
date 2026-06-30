from typing import Any

import requests
from requests.auth import HTTPBasicAuth
import urllib3
from config import JIRA_DOMAIN, JIRA_EMAIL, JIRA_API_TOKEN, JIRA_PROJECT_KEY

# Suppress SSL warnings (for corporate environments with SSL inspection)
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)


def fetch_jira_issues(max_results: int = 50) -> list[dict[str, Any]]:
    url = f"https://{JIRA_DOMAIN}/rest/api/3/search/jql"

    params: dict[str, str | int] = {
        "jql": f"project={JIRA_PROJECT_KEY}",
        "fields": "*all",
        "maxResults": max_results
    }

    headers = {"Accept": "application/json"}

    if not JIRA_EMAIL or not JIRA_API_TOKEN:
        raise ValueError("JIRA_EMAIL and JIRA_API_TOKEN must be set")

    auth = HTTPBasicAuth(JIRA_EMAIL, JIRA_API_TOKEN)

    # verify=False bypasses SSL certificate verification (needed for corporate proxies)
    response = requests.get(url, headers=headers, params=params, auth=auth, verify=False)

    if response.status_code != 200:
        raise Exception(f"Jira API failed: {response.status_code} - {response.text}")

    data = response.json()
    return data.get("issues", [])


def parse_issue(issue: dict[str, Any]) -> dict[str, Any]:
    fields: dict[str, Any] = issue.get("fields", {})

    return {
        "issue_key": issue.get("key"),
        "summary": fields.get("summary"),
        "issue_type": (fields.get("issuetype") or {}).get("name"),
        "status": (fields.get("status") or {}).get("name"),
        "status_category": (fields.get("status") or {}).get("statusCategory", {}).get("name"),
        "priority": (fields.get("priority") or {}).get("name"),
        "assignee": (fields.get("assignee") or {}).get("displayName"),
        "reporter": (fields.get("reporter") or {}).get("displayName"),
        "project_key": (fields.get("project") or {}).get("key"),
        "created_at": fields.get("created"),
        "updated_at": fields.get("updated"),
        "due_date": fields.get("duedate"),
        "raw_data": issue
    }