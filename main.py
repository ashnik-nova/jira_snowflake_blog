from jira_client import fetch_jira_issues, parse_issue
from snowflake_client import insert_issues


def main():
    print("🔄 Fetching issues from Jira...")
    raw_issues = fetch_jira_issues()
    print(f"✅ Fetched {len(raw_issues)} issues")

    print("🔄 Parsing issues...")
    parsed = [parse_issue(i) for i in raw_issues]

    print("🔄 Loading into Snowflake...")
    insert_issues(parsed)

    print("🎉 Done!")


if __name__ == "__main__":
    main()