import sqlite3
import pandas as pd
from pathlib import Path

base = Path(__file__).parent
db = sqlite3.connect(base / "zippto.db")
for name, path in {
    "raw_orders": "data/raw_orders.csv",
    "clean_delivered_orders": "data/cleaned_delivered_orders.csv",
    "clean_refunds": "data/cleaned_refunds.csv",
    "stores": "data/stores.csv",
    "experiment_assignment": "data/experiment_assignment.csv",
}.items():
    df = pd.read_csv(base / path)
    if name == "stores":
        df["night_enabled"] = df["night_enabled"].astype(str).str.lower().map({"true": 1, "false": 0})
    df.to_sql(name, db, if_exists="replace", index=False)
db.close()
print("Created zippto.db. Run SQL/answers.sql in SQLite.")
