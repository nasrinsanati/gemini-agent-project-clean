# db_inspector.py
# DESCRIPTION: A utility script to inspect the raw contents of the ADK SQLite database.
# Usage: Run this script in the same directory as your 'my_agent_data.db' file.

import sqlite3
import os

DB_NAME = "my_agent_data.db"


def inspect_database():
    if not os.path.exists(DB_NAME):
        print(f"❌ Error: Database file '{DB_NAME}' not found.")
        return

    print(f"--- Inspecting {DB_NAME} ---")
    try:
        with sqlite3.connect(DB_NAME) as connection:
            cursor = connection.cursor()

            # Query to see session IDs and message content
            # You can modify this query to see other tables or columns
            result = cursor.execute(
                "SELECT session_id, author, content FROM events"
            )

            # Print headers
            headers = [description[0] for description in result.description]
            print(f"Columns: {headers}\n")

            # Print rows
            rows = result.fetchall()
            if not rows:
                print("(Database is empty)")
            else:
                for row in rows:
                    print(f"Session: {row[0]} | Author: {row[1]} | Content Snippet: {row[2][:50]}...")

    except sqlite3.OperationalError as e:
        print(f"❌ Database Error: {e}")


if __name__ == "__main__":
    inspect_database()