import json
from typing import Any

import snowflake.connector
from snowflake.connector import SnowflakeConnection
from config import SNOWFLAKE_CONFIG


def get_connection() -> SnowflakeConnection:
    return snowflake.connector.connect(**SNOWFLAKE_CONFIG)  # type: ignore[arg-type]


def insert_issues(issues: list[dict[str, Any]]) -> None:
    conn = get_connection()
    cur = conn.cursor()

    insert_sql = """
        INSERT INTO jira_issues (
            issue_key, summary, issue_type, status, status_category,
            priority, assignee, reporter, project_key,
            created_at, updated_at, due_date, raw_data
        )
        SELECT
            %s, %s, %s, %s, %s,
            %s, %s, %s, %s,
            TRY_TO_TIMESTAMP_NTZ(%s, 'YYYY-MM-DDTHH24:MI:SS.FF3TZHTZM'),
            TRY_TO_TIMESTAMP_NTZ(%s, 'YYYY-MM-DDTHH24:MI:SS.FF3TZHTZM'),
            %s,
            PARSE_JSON(%s)
    """

    rows: list[tuple[Any, ...]] = [
        (
            i["issue_key"], i["summary"], i["issue_type"], i["status"], i["status_category"],
            i["priority"], i["assignee"], i["reporter"], i["project_key"],
            i["created_at"], i["updated_at"], i["due_date"], json.dumps(i["raw_data"])
        )
        for i in issues
    ]

    # Execute each row individually (executemany doesn't support SELECT with PARSE_JSON)
    for row in rows:
        cur.execute(insert_sql, row)

    conn.commit()
    cur.close()
    conn.close()

    print(f"✅ Inserted {len(rows)} issues into Snowflake")