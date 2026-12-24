"""Run every query in delivery_analysis.sql and save each result as a CSV in query_results/.

Run build_database.py first, then:  python run_queries.py
"""
import re
import sqlite3
from pathlib import Path

import pandas as pd

OUT = Path("query_results")
OUT.mkdir(exist_ok=True)
sql = Path("delivery_analysis.sql").read_text(encoding="utf-8")
parts = re.split(r"^-- name: (\w+)\n", sql, flags=re.M)[1:]

with sqlite3.connect("olist.db") as db:
    for name, query in zip(parts[::2], parts[1::2]):
        result = pd.read_sql(query, db)
        result.to_csv(OUT / f"{name}.csv", index=False)
        print(f"\n{name}\n{result.head(8).to_string(index=False)}")
