# Scripts Directory

This directory contains utility scripts for database management and one-time fixes.

## Utility Scripts

- **check_db.py**: Check database schema and contents
- **query_db.py**: Query and inspect database records

## Usage

Run scripts from the project root:

```bash
python scripts/check_db.py
python scripts/query_db.py
```

## Fixes Directory

The `fixes/` subdirectory contains one-time migration scripts that were used to fix data issues. These are kept for reference but should not need to be run again.
