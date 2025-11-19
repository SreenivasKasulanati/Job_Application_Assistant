import sqlite3
import pandas as pd

# Connect to database
conn = sqlite3.connect('data/application.db')

print("=" * 80)
print("DATABASE TABLES")
print("=" * 80)

# Get all tables
cursor = conn.cursor()
cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
tables = cursor.fetchall()
print(f"\nTables: {[t[0] for t in tables]}\n")

# Function to show table details
def show_table_info(table_name):
    print(f"\n{'=' * 80}")
    print(f"TABLE: {table_name.upper()}")
    print('=' * 80)

    # Get schema
    cursor.execute(f"PRAGMA table_info({table_name});")
    columns = cursor.fetchall()

    print("\nColumns:")
    for col in columns:
        col_id, name, dtype, not_null, default, pk = col
        nullable = "NOT NULL" if not_null else "NULL"
        primary = " [PRIMARY KEY]" if pk else ""
        print(f"  {name:30} {dtype:15} {nullable:10}{primary}")

    # Get row count
    cursor.execute(f"SELECT COUNT(*) FROM {table_name};")
    count = cursor.fetchone()[0]
    print(f"\nTotal Rows: {count}")

    # Show first few rows if any exist
    if count > 0:
        df = pd.read_sql_query(f"SELECT * FROM {table_name} LIMIT 5", conn)
        print(f"\nFirst {min(count, 5)} rows:")
        print(df.to_string())
    else:
        print("\n(Table is empty)")

# Show info for each table
for table in tables:
    show_table_info(table[0])

print("\n" + "=" * 80)
print("SUMMARY")
print("=" * 80)

# Count rows in each table
for table in tables:
    cursor.execute(f"SELECT COUNT(*) FROM {table[0]};")
    count = cursor.fetchone()[0]
    print(f"{table[0]:20} {count:>10} rows")

conn.close()
print("\n✅ Database inspection complete!\n")
