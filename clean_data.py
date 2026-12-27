import pandas as pd
import numpy as np
from pathlib import Path

BASE = Path(__file__).parent
DATA = BASE / "data"
raw = pd.read_csv(DATA / "raw_orders.csv")
raw_row_count = len(raw)
duplicate_rows_removed = int(raw["order_id"].duplicated().sum())
raw_utc_rows = int(raw["created_at"].astype(str).str.endswith("Z").sum())
raw["is_utc"] = raw["created_at"].astype(str).str.endswith("Z")

# Explicit Z timestamps are UTC; naive timestamps are interpreted as IST.
raw["order_ts_ist"] = pd.NaT
m = raw["is_utc"]
raw.loc[m, "order_ts_ist"] = (
    pd.to_datetime(raw.loc[m, "created_at"], utc=True)
      .dt.tz_convert("Asia/Kolkata").dt.tz_localize(None).values
)
raw.loc[~m, "order_ts_ist"] = pd.to_datetime(raw.loc[~m, "created_at"]).values

# Normalize city spellings and whitespace.
city_map = {
    "bombay": "Mumbai", "mumbai": "Mumbai",
    "bengaluru": "Bengaluru", "bangalore": "Bengaluru", "blr": "Bengaluru",
    "gurgaon": "Gurugram", "gurugram": "Gurugram",
    "hyderabad": "Hyderabad", "hyd": "Hyderabad"
}
raw["city"] = raw["city"].astype(str).str.strip().str.lower().map(city_map)

# Deduplicate order_id; app is preferred when legacy_pos and app mirror the same order.
raw = raw.sort_values(["order_id", "source_system"])
raw = raw.drop_duplicates("order_id", keep="last")
raw = raw[~raw["is_test"]].copy()

delivered = raw[raw["status"].eq("DELIVERED")].copy()
delivered["hour"] = delivered["order_ts_ist"].dt.hour
delivered["period"] = np.where(delivered["hour"].between(0, 3), "night", "day")
delivered["order_date"] = delivered["order_ts_ist"].dt.strftime("%Y-%m-%d")
delivered["order_ts_ist"] = delivered["order_ts_ist"].dt.strftime("%Y-%m-%d %H:%M:%S")

rider = pd.read_csv(DATA / "cost_rider_by_hour.csv").set_index("hour")["rider_cost_per_order"]
delivered["rider_cost"] = delivered["hour"].map(rider)
delivered["net_revenue"] = 0.22 * (delivered["gmv"] - delivered["discount"]) + delivered["delivery_fee"]
delivered["variable_contribution"] = delivered["net_revenue"] - delivered["rider_cost"] - 7.0
delivered.to_csv(DATA / "cleaned_delivered_orders.csv", index=False)

refunds = raw[raw["status"].eq("REFUNDED")].copy()
refunds["base_order_id"] = refunds["order_id"].str.replace(r"-R$", "", regex=True)
originals = delivered[["order_id", "customer_id", "city", "order_ts_ist"]].rename(
    columns={"order_id": "base_order_id", "order_ts_ist": "order_ts_ist"}
)
refunds = refunds.merge(originals, on="base_order_id", how="left", suffixes=("_refund", ""))
refunds["refund_amt"] = -refunds["gmv"]
refunds["period"] = np.where(pd.to_datetime(refunds["order_ts_ist"]).dt.hour.between(0, 3), "night", "day")
refunds[["order_id", "base_order_id", "customer_id", "city", "order_ts_ist", "refund_amt", "period"]].to_csv(
    DATA / "cleaned_refunds.csv", index=False
)

print(f"Raw rows: {raw_row_count}")
print(f"Removed duplicate order rows: {duplicate_rows_removed}")
print(f"Clean delivered orders: {len(delivered)}")
print(f"Raw UTC timestamp rows: {raw_utc_rows}")
