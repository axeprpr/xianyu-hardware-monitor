#!/usr/bin/env python3
"""Initialize database and import hardware catalog."""
import subprocess
import sys

if __name__ == "__main__":
    print("Running database migrations...")
    subprocess.run(["alembic", "upgrade", "head"], check=True)
    print("Importing hardware catalog...")
    subprocess.run([sys.executable, "-m", "app.seeds.hardware_catalog"], check=True)
    print("Database initialization complete!")
