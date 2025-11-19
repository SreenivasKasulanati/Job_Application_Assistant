#!/usr/bin/env python
"""
Quick database query tool for Job Application Assistant
Usage: python query_db.py [table_name] [--limit N]
"""
import sqlite3
import sys
import pandas as pd

DB_PATH = 'data/application.db'

def show_summary():
    """Show summary of all tables"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    print("\n" + "="*80)
    print("DATABASE SUMMARY")
    print("="*80 + "\n")

    tables = ['preferences', 'jobs', 'applications']

    for table in tables:
        cursor.execute(f"SELECT COUNT(*) FROM {table}")
        count = cursor.fetchone()[0]
        print(f"{table.upper():20} {count:>10} rows")

    conn.close()
    print()

def show_table(table_name, limit=10):
    """Show data from a specific table"""
    conn = sqlite3.connect(DB_PATH)

    # Get count
    cursor = conn.cursor()
    cursor.execute(f"SELECT COUNT(*) FROM {table_name}")
    count = cursor.fetchone()[0]

    print(f"\n{table_name.upper()} - Total: {count} rows")
    print("="*80)

    if count == 0:
        print("(Table is empty)")
    else:
        # Get data
        query = f"SELECT * FROM {table_name} LIMIT {limit}"
        df = pd.read_sql_query(query, conn)

        print(f"\nShowing {min(count, limit)} of {count} rows:\n")
        print(df.to_string())

    conn.close()
    print()

def query_jobs_by_score(min_score=70, limit=20):
    """Show jobs above a certain match score"""
    conn = sqlite3.connect(DB_PATH)

    query = f"""
    SELECT id, title, company, location, match_score, is_remote, source
    FROM jobs
    WHERE match_score >= {min_score}
    ORDER BY match_score DESC
    LIMIT {limit}
    """

    df = pd.read_sql_query(query, conn)

    print(f"\nJOBS WITH MATCH SCORE >= {min_score}%")
    print("="*80)

    if len(df) == 0:
        print("(No jobs found)")
    else:
        print(df.to_string())

    conn.close()
    print()

def query_applications_by_status(status='all', limit=20):
    """Show applications by status"""
    conn = sqlite3.connect(DB_PATH)

    if status == 'all':
        query = f"""
        SELECT a.id, a.status, j.title, j.company, a.applied_at, a.notes
        FROM applications a
        LEFT JOIN jobs j ON a.job_id = j.id
        ORDER BY a.created_at DESC
        LIMIT {limit}
        """
    else:
        query = f"""
        SELECT a.id, a.status, j.title, j.company, a.applied_at, a.notes
        FROM applications a
        LEFT JOIN jobs j ON a.job_id = j.id
        WHERE a.status = '{status}'
        ORDER BY a.created_at DESC
        LIMIT {limit}
        """

    df = pd.read_sql_query(query, conn)

    status_text = status.upper() if status != 'all' else 'ALL'
    print(f"\nAPPLICATIONS - {status_text}")
    print("="*80)

    if len(df) == 0:
        print("(No applications found)")
    else:
        print(df.to_string())

    conn.close()
    print()

# Main execution
if __name__ == "__main__":
    if len(sys.argv) == 1:
        # No arguments - show summary
        show_summary()
        print("Usage:")
        print("  python query_db.py                    - Show summary")
        print("  python query_db.py preferences        - Show preferences")
        print("  python query_db.py jobs               - Show jobs")
        print("  python query_db.py applications       - Show applications")
        print("  python query_db.py jobs --limit 50    - Show 50 jobs")
        print("  python query_db.py top-jobs           - Show high-scoring jobs")
        print("  python query_db.py applied            - Show applied jobs")
        print()

    elif sys.argv[1] == 'top-jobs':
        min_score = int(sys.argv[2]) if len(sys.argv) > 2 else 70
        query_jobs_by_score(min_score=min_score)

    elif sys.argv[1] in ['applied', 'pending', 'interview', 'offer', 'rejected']:
        query_applications_by_status(status=sys.argv[1])

    elif sys.argv[1] in ['preferences', 'jobs', 'applications']:
        limit = 10
        if len(sys.argv) > 2 and sys.argv[2] == '--limit':
            limit = int(sys.argv[3])
        show_table(sys.argv[1], limit=limit)

    else:
        print(f"Unknown command: {sys.argv[1]}")
        print("Valid tables: preferences, jobs, applications")
        print("Valid commands: top-jobs, applied, pending, interview, offer, rejected")
