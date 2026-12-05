import sqlite3

connection = sqlite3.connect("data/jira_app.db")
cursor = connection.cursor()

for table in ["issue_types", "issue_statuses", "priorities"]:
    print(f"\n--- {table.upper()} ---")
    cursor.execute(f"SELECT * FROM {table}")

    columns = [column[0] for column in cursor.description]

    for row in cursor.fetchall():
        print(dict(zip(columns, row)))

connection.close()
