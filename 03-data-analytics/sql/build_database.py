"""Load the cleaned Stage 2 files into a SQLite database.

Run from this folder:  python build_database.py
It creates olist.db, which you can open in DB Browser for SQLite (free) or query with run_queries.py.
"""
import sqlite3
from pathlib import Path

import pandas as pd

DATA = Path("../../02-dataset-understanding/cleaned")
TABLES = {"orders": "orders_clean.csv", "order_items": "order_items_clean.csv", "products": "products_clean.csv",
          "customers": "customers_clean.csv", "sellers": "sellers_clean.csv"}
ZIP_AS_TEXT = {"customer_zip_code_prefix": str, "seller_zip_code_prefix": str}

Path("olist.db").unlink(missing_ok=True)
with sqlite3.connect("olist.db") as db:
    for table, file in TABLES.items():
        data = pd.read_csv(DATA / file, dtype=ZIP_AS_TEXT).convert_dtypes()  # keeps 1/0 flags as whole numbers
        data.to_sql(table, db, index=False)
        print(f"{table}: {len(data):,} rows")
    db.execute("CREATE INDEX idx_orders ON orders(order_id)")
    db.execute("CREATE INDEX idx_items ON order_items(order_id)")
    db.execute("CREATE INDEX idx_products ON products(product_id)")
