# 🐍 Jira → Snowflake Integration (Python Connector)

A lightweight, free-tier-friendly data pipeline that pulls Jira Cloud issues via REST API and loads them into Snowflake for SQL-based analytics.

> 📖 Companion to the blog: **[How I Connected Snowflake & Jira — and Why I Couldn’t Use the ‘Official’ Way](#)**

---

## 📌 What This Does

This project fetches issues from a Jira project, parses the response, and lands the data into a Snowflake table — both as structured columns and raw JSON (`VARIANT`) — so you can run SQL analytics, build dashboards, or feed BI tools.

```
Jira Cloud → Python (requests) → Snowflake Connector → Snowflake Table → SQL Analytics
```

## ✨ Features

- ✅ Works on Snowflake **free trial** (no EAI required)
- ✅ Uses Jira’s new `/rest/api/3/search/jql` endpoint (post-CHANGE-2046)
- ✅ Stores both structured columns and raw JSON for flexibility
- ✅ Modular Python codebase (config / Jira client / Snowflake client / main)
- ✅ Secrets managed via `.env` (never hardcoded)

---

## 🛠️ Prerequisites

- **Python 3.8+**
- **Jira Cloud account** (free) with at least one project + a few issues
- **Snowflake account** (free trial works fine)
- **Jira API token** → generate at [id.atlassian.com](https://id.atlassian.com/manage-profile/security/api-tokens)

---

## 📂 Project Structure

```
jira_snowflake_pipeline/
├── .env # secrets (not committed)
├── .env.example # template for .env
├── config.py # loads env vars
├── jira_client.py # fetches & parses Jira issues
├── snowflake_client.py # writes to Snowflake
├── main.py # orchestrator
├── requirements.txt # dependencies
├── sql/
│ ├── 01_setup.sql # database / schema / warehouse
│ ├── 02_create_table.sql
│ └── 03_analytics.sql # sample analytics queries
└── docs/
└── architecture.png
```

---

## ⚙️ Setup

### 1. Clone the repository

```bash
git clone https://github.com/<your-username>/jira-snowflake-pipeline.git
cd jira-snowflake-pipeline
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

**requirements.txt:**
```
requests
snowflake-connector-python
python-dotenv
```

### 3. Configure `.env`

Copy the template and fill in your values:

```bash
cp .env.example .env
```

**.env.example:**

```env
# Jira
JIRA_DOMAIN=your-domain.atlassian.net
JIRA_EMAIL=your_email@example.com
JIRA_API_TOKEN=your_jira_api_token
JIRA_PROJECT_KEY=SCRUM

# Snowflake
SNOWFLAKE_ACCOUNT=ORG-ACCOUNT
SNOWFLAKE_USER=your_user
SNOWFLAKE_PASSWORD=your_password
SNOWFLAKE_WAREHOUSE=JIRA_WH
SNOWFLAKE_DATABASE=JIRA_DEMO
SNOWFLAKE_SCHEMA=INTEGRATION
SNOWFLAKE_ROLE=ACCOUNTADMIN
```

### 4. Set up Snowflake objects

Run the SQL scripts in Snowsight:

```sql
-- sql/01_setup.sql
USE ROLE ACCOUNTADMIN;

CREATE OR REPLACE DATABASE jira_demo;
CREATE OR REPLACE SCHEMA jira_demo.integration;
CREATE OR REPLACE WAREHOUSE jira_wh
WAREHOUSE_SIZE = 'X-SMALL'
AUTO_SUSPEND = 60
AUTO_RESUME = TRUE;
```

```sql
-- sql/02_create_table.sql
USE DATABASE jira_demo;
USE SCHEMA integration;

CREATE OR REPLACE TABLE jira_issues (
issue_key STRING,
summary STRING,
issue_type STRING,
status STRING,
status_category STRING,
priority STRING,
assignee STRING,
reporter STRING,
project_key STRING,
created_at TIMESTAMP,
updated_at TIMESTAMP,
due_date DATE,
raw_data VARIANT,
loaded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP()
);
```

### 5. Run the pipeline

```bash
python main.py
```

Expected output:

```
🔄 Fetching issues from Jira...
✅ Fetched 5 issues
🔄 Loading into Snowflake...
✅ Inserted 5 issues into Snowflake
🎉 Done!
```

---

## 🧠 Code Walkthrough

### `config.py`
Loads environment variables and exposes them to the rest of the project.

### `jira_client.py`
- `fetch_jira_issues()` — calls Jira’s `/search/jql` endpoint with Basic Auth (email + API token)
- `parse_issue()` — extracts the fields we care about and keeps the raw JSON for downstream parsing

### `snowflake_client.py`
- `get_connection()` — opens a Snowflake connection from the config
- `insert_issues()` — bulk-inserts parsed issues; JSON goes into the `VARIANT` column via `PARSE_JSON`

### `main.py`
Three-step orchestration: **fetch → parse → load**.

---

## 📊 Sample Analytics Queries

`sql/03_analytics.sql`

```sql
-- Issues by status
SELECT status, COUNT(*) AS total
FROM jira_issues
GROUP BY status;

-- Issues by type
SELECT issue_type, COUNT(*) AS total
FROM jira_issues
GROUP BY issue_type;

-- Parse nested JSON via VARIANT
SELECT issue_key,
raw_data:fields.customfield_10020[0].name::STRING AS sprint_name,
raw_data:fields.creator.displayName::STRING AS created_by
FROM jira_issues;

-- Subtask → parent relationships
SELECT issue_key,
raw_data:fields.parent.key::STRING AS parent_issue
FROM jira_issues
WHERE raw_data:fields.parent IS NOT NULL;
```

---

## 🌀 Real-World Gotchas (Worth Knowing)

- **Atlassian deprecated `/rest/api/3/search`** ([CHANGE-2046](https://developer.atlassian.com/changelog/#CHANGE-2046)).
Use `/rest/api/3/search/jql` with a **bounded JQL** (e.g., `project=SCRUM`), `fields=*all`, and `nextPageToken` for pagination.

- **Snowflake EAI is not available on trial accounts** — that's why this project uses the Python Connector.

- **Static Jira API tokens** work for POCs but should be rotated regularly in production. For long-running pipelines, **OAuth 2.0** is the cleaner path.

---
