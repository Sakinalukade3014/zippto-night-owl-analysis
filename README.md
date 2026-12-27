# Zippto Night Owl — Round 2 Data Analyst Project

Analysis of the midnight-to-4 AM grocery delivery experiment using the supplied 16-week dataset.

## Project structure
- `data/cleaned_delivered_orders.csv` — cleaned, non-test delivered orders with IST timestamps and derived metrics.
- `data/cleaned_refunds.csv` — refunds linked to original delivered orders.
- `SQL/answers.sql` — SQL for the 12 assignment questions.
- `docs/analysis_report.md` — results, methodology, data-quality log and one-page CFO memo.
- `app.py` — Streamlit dashboard.
- `clean_data.py` — reproducible raw-data cleaning script.

## Key results
- Clean delivered orders (all weeks): **316,981**
- Delivered orders since launch: **173,726**
- Night share since launch: **16.89%**
- Night repeat rate: **85.72%**
- Contribution margin/order: **Night -₹21.52; Day ₹97.17**
- Experiment lift in night orders per assigned user: **14.85%** (free delivery vs control)

## Data and methodology
Use the supplied source ZIP. The script:
1. Converts timestamps ending in `Z` from UTC to Asia/Kolkata; treats timestamps without a timezone suffix as IST.
2. Deduplicates on `order_id`, retaining the app row where a duplicate legacy/app pair exists.
3. Standardizes city names to Bengaluru, Mumbai, Gurugram and Hyderabad.
4. Excludes test orders and keeps delivered orders for order-level operating metrics.
5. Keeps refund transactions separately and links them to the original order using the `-R` suffix.

Cost assumptions from `cost_sheet.json`: goods gross margin 22%; packaging ₹7/order; night store cost ₹2,300 per night-enabled store-night; rider costs by hour from `cost_rider_by_hour.csv`.

**Night store cost allocation:** 16 night-enabled stores × 56 calendar nights × ₹2,300 = ₹20,60,800. This includes store-nights with zero orders, as required. This full cost is deducted from night contribution and divided by all night orders.

## Run locally
```bash
pip install -r requirements.txt
streamlit run app.py
```

For GitHub, upload this folder as a public repository created after the brief unlocked. Do not commit credentials.
