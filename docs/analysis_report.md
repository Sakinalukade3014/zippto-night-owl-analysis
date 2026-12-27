# Zippto Night Owl — Business Analysis Report

**Project:** Midnight grocery delivery experiment  
**Analysis window:** 28 September 2026 through 22 November 2026 (inclusive) for launch-period metrics.  
**Timezone:** Asia/Kolkata (IST).  
**Source:** Supplied Zippto Night Owl v1.1 dataset.

## Executive summary

The night-delivery experiment generated 29,343 delivered night orders, representing 16.89% of all delivered orders since launch. Night customers show strong repeat behavior (85.72% placed at least two night orders), and night delivery has a higher on-time rate than day delivery (80.31% vs 66.58%). However, the estimated contribution margin is negative at **-₹21.52 per night order**, compared with **₹97.17 per day order**. The primary economic pressure is the fixed cost of operating 16 night-enabled stores across 56 nights, including nights with no orders.

The free-delivery experiment group placed 0.7467 night orders per assigned user versus 0.6501 in control, a 14.85% lift. This is evidence of higher night-order frequency in the treatment group, but it does not by itself prove incremental profit or long-term habit formation.

## Answers to the 12 business questions

| # | Business question | Answer | Query |
|---|---|---|
| 1 | Cleaned delivered orders, all 16 weeks | **316,981** | `answers.sql` Q1 |
| 2 | Net GMV by city since launch, ranked | **1 Bengaluru ₹32,123,771.74; 2 Mumbai ₹29,164,027.49; 3 Gurugram ₹17,017,372.66; 4 Hyderabad ₹16,815,852.52** | `answers.sql` Q2 |
| 3 | Night share of delivered orders since launch | **16.89%** (29,343 / 173,726) | `answers.sql` Q3 |
| 4 | Average GMV/order since launch | **Night ₹475.08; Day ₹575.30** | `answers.sql` Q4 |
| 5 | On-time rate since launch | **Night 80.31%; Day 66.58%** | `answers.sql` Q5 |
| 6 | Contribution margin per order | **Night -₹21.52; Day ₹97.17** | `answers.sql` Q6 |
| 7 | Most negative city contribution per night order | **Hyderabad: -₹52.14 per night order** | `answers.sql` Q7 |
| 8 | Night repeat rate | **85.72%** (7,687 of 8,968 customers with at least one night order placed 2+) | `answers.sql` Q8 |
| 9 | Refund rate (refunded GMV / GMV) | **Night 2.72%; Day 1.81%** | `answers.sql` Q9 |
| 10 | Duplicate order rows removed | **3,702** (duplicate `order_id` rows beyond the retained row) | `answers.sql` Q10 |
| 11 | Raw rows timestamped UTC | **102,224** (timestamps ending in `Z`) | `answers.sql` Q11 |
| 12 | Night orders per assigned user | **Free delivery: 0.7467 (15,754 / 21,098); Control: 0.6501 (13,589 / 20,902); lift: +14.85%** | `answers.sql` Q12 |

## Methodology and data quality

### Cleaning decisions
- **Duplicate orders:** 3,702 extra rows removed by deduplicating `order_id`. Duplicate pairs were mirrored across `legacy_pos` and `app`; the app record was retained.
- **City normalization:** 57,029 raw rows had a non-canonical city spelling/format (e.g. Bombay, Bangalore, BLR, Gurgaon, Hyd, lowercase or trailing spaces). Standardized to Bengaluru, Mumbai, Gurugram and Hyderabad.
- **Mixed timestamps:** 102,224 raw rows had timestamps explicitly ending in `Z`; these were converted from UTC to IST. Naive timestamps were treated as IST, as specified by the source-system convention in the dataset.
- **Test orders:** 917 raw test rows; 900 remained after duplicate removal and were excluded from analysis.
- **Refunds:** 10,005 refund transactions remained after deduplication. Refunds are negative GMV rows and were linked to original delivered orders using the refund order ID suffix `-R`. Refund rates are assigned to the original order's city and night/day period.
- **Order population:** Q1 counts non-test delivered orders after deduplication. Launch-period operating metrics use delivered, non-test orders placed from 28 September 2026 00:00 IST onward.

### Contribution margin calculation
Net revenue per order = `22% × (GMV − discount) + delivery fee`.  
Variable contribution = net revenue − rider cost by order hour − ₹7 packaging.  
Night contribution additionally deducts night store costs. The observation window has 56 calendar nights and 16 night-enabled stores, so total fixed night store cost is `56 × 16 × ₹2,300 = ₹20,60,800`. This cost is included even for store-nights with no orders and is divided by all 29,343 night orders. Day contribution does not include night store cost.

### Important interpretation notes
- Night AOV is lower than day AOV, and night refund rate is higher.
- Night on-time performance is better than day, so the negative margin is not explained by weaker on-time delivery in this dataset.
- High repeat rate and positive order-frequency lift are encouraging demand signals, but neither establishes profitability.
- The experiment comparison is descriptive. A causal conclusion should also check assignment integrity, pre-period balance, statistical uncertainty and whether free delivery's incremental orders cover the subsidy.

## One-page CFO memo

**To:** Chief Financial Officer  
**Subject:** Zippto Night Owl — economics of midnight delivery  
**Decision requested:** Continue only with a targeted, measured pilot while correcting unit economics.

### What the data says
Night orders account for 16.89% of delivered orders since launch. The night customer repeat rate is 85.72%, and the free-delivery group records 14.85% more night orders per assigned user than control. Night delivery is also more punctual than day delivery (80.31% vs 66.58%).

The economics are unfavorable today: night contribution is **-₹21.52/order**, while day contribution is **+₹97.17/order**. Night AOV is ₹475.08 versus ₹575.30 during the day, and night refund rate is 2.72% versus 1.81%. The fixed night-store cost totals ₹20.61 lakh over 56 nights across 16 enabled stores, including zero-order store-nights. Hyderabad has the weakest city-level night contribution at -₹52.14/order.

### Recommendation
1. **Do not scale all-city night operations yet.** Keep the pilot constrained until night contribution reaches break-even.
2. **Optimize store footprint and operating nights.** Review low-volume store-nights and consolidate night coverage, especially in Hyderabad and Gurugram, while measuring service-level impact.
3. **Test targeted incentives, not blanket free delivery.** The treatment group has higher night-order frequency, but evaluate incremental contribution after the delivery subsidy before expanding.
4. **Address refund drivers and basket size.** Investigate why night refunds are higher and test bundles/minimum basket thresholds to improve AOV.
5. **Use a weekly city/store-night scorecard.** Track orders per store-night, contribution per order, AOV, refund rate, on-time rate and repeat behavior.

### Guardrails for expansion
Expand only when contribution per night order is non-negative for a sustained period, refund rate is controlled, on-time performance remains acceptable, and incremental treatment contribution exceeds incentive cost. Run a statistically sound experiment with confidence intervals before claiming the free-delivery intervention creates profitable habit formation.

**Bottom line:** Demand and repeat behavior are promising, but current night unit economics are loss-making. Optimize footprint and incentives before scaling.
