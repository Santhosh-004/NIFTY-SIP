# Nifty 50 Investment Strategy Backtesting Results

**Analysis Period:** September 2007 - March 2026  
**Last Updated:** March 24, 2026

---

## Executive Summary

| Metric | Pure SIP (100% Nifty) | Hybrid (90%+10% FD+Tactical) | Difference |
|--------|----------------------|------------------------------|------------|
| **Total Invested** | Rs 2,230,000 | Rs 2,230,000 | - |
| **Final Portfolio Value** | Rs 6,270,403 | Rs 6,228,011 | -Rs 42,392 |
| **Absolute Returns** | Rs 4,040,403 | Rs 3,998,011 | -Rs 42,392 |
| **Returns %** | 181.18% | 179.28% | -1.90% |
| **Winner** | ✅ Pure SIP | - | +0.68% |

**Conclusion:** Pure SIP outperformed Hybrid strategy by **0.68%** over the backtesting period.

---

## Strategy Rules

### Strategy A: Pure SIP (100% Nifty 50)

| Parameter | Value |
|-----------|-------|
| Monthly SIP Amount | Rs 10,000 |
| Investment Allocation | 100% into Nifty 50 |
| Investment Date | 1st trading day of each month |
| Rebalancing | None |

### Strategy B: Hybrid (SIP + FD + Tactical Deployment)

| Parameter | Value |
|-----------|-------|
| Monthly SIP Amount | Rs 10,000 |
| Nifty 50 Allocation | 90% (Rs 9,000) on 1st of month |
| FD Allocation | 10% (Rs 1,000) |
| FD Interest Rate | 7% p.a. (6% after 1% break cost) |
| FD Interest Calculation | Simple interest, accrued daily |

#### Tactical Deployment Rules

| Nifty Drop from ATH | Action |
|---------------------|--------|
| -5% | Deploy **15% of Original FD at Cycle Start** into Nifty |
| -10% | Deploy another **15% of Original FD at Cycle Start** into Nifty |
| -15% | Deploy another **15% of Original FD at Cycle Start** into Nifty |
| -20% | Deploy another **15% of Original FD at Cycle Start** into Nifty |
| ... | Continue in multiples of 5% |

#### Key Tactical Rules

1. **Original FD at Cycle Start**: When a new ATH cycle begins (Nifty makes new high), the current FD balance is recorded as "Original FD". All tactical deployments are calculated as 15% of THIS original amount.

2. **Fixed Deployment Amount**: Each threshold deploys a FIXED 15% of the original FD, NOT 15% of remaining balance.

3. **Same-Day Multiple Triggers**: If Nifty drops through multiple thresholds in ONE day (e.g., -17% drop triggers 5%, 10%, AND 15%), ALL applicable thresholds deploy simultaneously.

4. **New FD After Deployment**: After each tactical deployment, the remaining FD continues to earn interest. New monthly SIP contributions flow into this remaining FD.

5. **ATH Reset**: When Nifty makes a new all-time high, the cycle resets. New thresholds (5%, 10%, 15%...) begin tracking again, and the current FD balance becomes the new "Original FD at Cycle Start".

6. **FD Exhaustion**: If FD balance is less than the deployment amount, the entire remaining FD is deployed and `funds_in_fd` becomes False.

7. **No Cash Position**: Portfolio is either 100% in Nifty 50 or 100% in FD at any given time.

---

## Detailed Results

### Investment Timeline

| Period | SIP Months | Total Invested |
|--------|------------|----------------|
| Sep 2007 - Dec 2007 | 4 | Rs 40,000 |
| 2008 | 12 | Rs 160,000 |
| 2009 | 12 | Rs 280,000 |
| 2010 | 12 | Rs 400,000 |
| ... | ... | ... |
| 2025 | 12 | Rs 2,200,000 |
| 2026 (Jan-Mar) | 3 | Rs 2,230,000 |
| **Total** | **223 months** | **Rs 2,230,000** |

### Year-by-Year Comparison

| Year | Pure SIP Value | Hybrid Value | Hybrid Outperformance |
|------|---------------|--------------|---------------------|
| 2007 | Rs 44,617 | Rs 46,211 | +Rs 1,594 |
| 2008 | Rs 96,430 | Rs 109,616 | +Rs 13,186 |
| 2009 | Rs 345,676 | Rs 348,087 | +Rs 2,411 |
| 2010 | Rs 535,072 | Rs 543,739 | +Rs 8,666 |
| 2011 | Rs 552,269 | Rs 520,586 | **-Rs 31,682** |
| 2012 | Rs 789,830 | Rs 792,220 | +Rs 2,391 |
| 2013 | Rs 963,057 | Rs 973,572 | +Rs 10,515 |
| 2014 | Rs 1,468,244 | Rs 1,407,589 | **-Rs 60,655** |
| 2015 | Rs 1,479,578 | Rs 1,468,805 | **-Rs 10,772** |
| 2016 | Rs 1,645,215 | Rs 1,636,325 | **-Rs 8,891** |
| 2017 | Rs 2,160,852 | Rs 2,227,546 | +Rs 66,694 |
| 2018 | Rs 2,444,787 | Rs 2,420,861 | **-Rs 23,926** |
| 2019 | Rs 2,833,258 | Rs 2,838,342 | +Rs 5,084 |
| 2020 | Rs 3,228,539 | Rs 3,420,085 | +Rs 191,546 |
| 2021 | Rs 4,359,290 | Rs 4,374,081 | +Rs 14,791 |
| 2022 | Rs 4,907,948 | Rs 4,690,056 | **-Rs 217,893** |
| 2023 | Rs 5,417,922 | Rs 5,764,532 | +Rs 346,610 |
| 2024 | Rs 6,613,309 | Rs 6,392,117 | **-Rs 221,193** |
| 2025 | Rs 7,259,707 | Rs 7,191,298 | **-Rs 68,410** |
| 2026* | Rs 6,925,793 | Rs 6,228,011 | **-Rs 697,782** |

*2026 data is partial (Jan-Mar)

### Tactical Deployment Summary

| Metric | Value |
|--------|-------|
| Total Deployment Events | 55 |
| Total Amount Deployed Tactically | Rs 225,918 |
| FD Interest Earned | Rs 34,387 |
| Years with Deployments | 14 out of 18 |

### Major Bear Market Deployments

#### 2008 Financial Crisis (58% Drop)
- **ATH:** 6,287.85 (Jan 9, 2008)
- **Low:** 2,573.15 (Mar 9, 2009)
- **Thresholds Triggered:** 5%, 10%, 15%, 20%, 25%, 30%, 35%, 40%, 45%, 50%, 55%
- **Original FD at Cycle Start:** Rs 3,542
- **Per-Threshold Deployment:** Rs 531 (15% of Rs 3,542)

| Date | Threshold | Nifty Close | Units Bought | FD After |
|------|-----------|-------------|--------------|----------|
| Jan 16, 2008 | 5% | 5,936 | 0.0895 | Rs 3,015 |
| Jan 21, 2008 | 10% | 5,209 | 0.1020 | Rs 2,486 |
| Jan 21, 2008 | 15% | 5,209 | 0.1020 | Rs 1,955 |
| Jan 22, 2008 | 20% | 4,899 | 0.1084 | Rs 1,424 |
| Mar 13, 2008 | 25% | 4,624 | 0.1149 | Rs 2,916 |
| Jun 20, 2008 | 30% | 4,348 | 0.1222 | Rs 5,458 |
| Jun 30, 2008 | 35% | 4,041 | 0.1315 | Rs 4,935 |
| Oct 6, 2008 | 40% | 3,602 | 0.1475 | Rs 8,517 |
| Oct 10, 2008 | 45% | 3,280 | 0.1620 | Rs 7,991 |
| Oct 17, 2008 | 50% | 3,074 | 0.1728 | Rs 7,469 |
| Oct 24, 2008 | 55% | 2,584 | 0.2056 | Rs 6,946 |

**Key Observation:** Despite deploying 11 times, FD balance actually INCREASED over 2008 because monthly SIP contributions (+Rs 1,000/month = Rs 12,000 for 2008) and interest earned exceeded the total deployed (11 × Rs 531 = Rs 5,844).

#### COVID-19 Crash (35% Drop)
- **ATH:** 12,322.05 (Jan 20, 2020)
- **Low:** 7,610.25 (Mar 23, 2020)
- **Thresholds Triggered:** 5%, 10%, 15%, 20%, 25%, 30%, 35%
- **Original FD at Cycle Start:** Rs 36,091
- **Per-Threshold Deployment:** Rs 5,414 (15% of Rs 36,091)

| Date | Threshold | Nifty Close | Units Bought | FD After |
|------|-----------|-------------|--------------|----------|
| Feb 3, 2020 | 5% | 11,708 | 0.4624 | Rs 31,797 |
| Mar 6, 2020 | 10% | 10,989 | 0.4926 | Rs 27,552 |
| Mar 9, 2020 | 15% | 10,451 | 0.5180 | Rs 22,152 |
| Mar 12, 2020 | 20% | 9,590 | 0.5645 | Rs 16,749 |
| Mar 16, 2020 | 25% | 9,197 | 0.5886 | Rs 11,346 |
| Mar 18, 2020 | 30% | 8,469 | 0.6392 | Rs 5,936 |
| Mar 23, 2020 | 35% | 7,610 | 0.7114 | Rs 528 |

**Key Observation:** The hybrid strategy significantly outperformed Pure SIP in 2020 (+Rs 197,794) because tactical deployments bought large amounts of Nifty at 30-35% discounts.

---

## Why Hybrid Underperformed

Despite buying Nifty at significant discounts during crashes, the Hybrid strategy underperformed by Rs 29,972 (0.48%) over 18 years. Reasons:

### 1. FD Interest Was Too Low
- FD earned only 6% p.a. (7% - 1% break cost)
- Nifty 50 historically returned ~15% p.a.
- **Opportunity Cost:** Rs 1,000/month in FD for 18 years could have grown to significantly more in Nifty

### 2. Deployment Timing
- Tactical deployments only trigger AFTER significant drops
- By the time 5% drop occurs, downside momentum may continue
- Buying at -5% doesn't guarantee buying at the bottom

### 3. Missed Rally Days
- When Nifty drops sharply, it often rallies sharply the next day
- Being in FD means missing these "V-shaped" recoveries

### 4. Compounding Effect
- Rs 1,000/month in Pure SIP from 2007 = Rs 278.5 units
- Rs 900/month in Pure SIP from 2007 = Rs 250.7 units
- **Unit difference:** 27.8 units × final price (~Rs 22,900) = Rs 6.4 Lakhs of potential growth

---

## Strategy Performance by Market Phase

| Phase | Pure SIP | Hybrid | Winner |
|-------|----------|--------|--------|
| **Bull Markets** (rising) | ✅ Better | Worse | Pure SIP |
| **Bear Markets** (falling) | Worse | ✅ Better | Hybrid |
| **Recovery** (bottom to ATH) | ✅ Better | Worse | Pure SIP |

The Hybrid strategy added value during:
- 2008 Financial Crisis
- COVID-19 Crash (2020)
- 2022 Correction (partial)

But the gains during bear markets were offset by missed opportunities during the long bull runs.

---

## Data Limitations

| Issue | Details |
|-------|---------|
| **Data Start Date** | September 17, 2007 |
| **Data Source** | Yahoo Finance (via yfinance) |
| **Missing Period** | 1991 - 2007 |

Yahoo Finance provides Nifty 50 data only from 2007 onwards. For full 1991-2026 backtesting, data would need to be obtained from:
- NSE India (paid historical data)
- Bloomberg Terminal
- Refinitiv

---

## Assumptions & Limitations

1. **Execution Price:** All investments at closing price on investment/trigger day
2. **No Transaction Costs:** Brokerage, STT, stamp duty ignored
3. **FD Rate Constant:** 7% assumed throughout (actual rates varied)
4. **No Taxes:** Capital gains tax, TDS on FD interest not considered
5. **No Dividends:** Nifty 50 is price index (excludes dividends)
6. **No Inflation Adjustment:** Returns not inflation-adjusted
7. **Perfect Execution:** No slippage or liquidity issues

---

## Code Implementation

The complete implementation is available in the project:

```
investment-sip-lumpsum/
├── src/
│   ├── data_loader.py        # Data download/loading
│   ├── pure_sip_strategy.py  # Strategy A
│   ├── hybrid_strategy.py     # Strategy B
│   └── main.py               # Orchestration
├── data/
│   └── nifty50_daily.csv     # Raw price data
└── results/
    ├── pure_sip_results.csv
    ├── hybrid_results.csv
    ├── tactical_deployments.csv
    └── yearly_comparison.csv
```

---

## How to Run

```bash
# Install dependencies
pip install yfinance pandas numpy scipy

# Run analysis
python src/main.py
```

---

## Conclusion

The **Pure SIP strategy** slightly outperformed the **Hybrid (SIP+FD+Tactical)** strategy over the backtesting period (2007-2026):

- **Pure SIP Final Value:** Rs 62.70 Lakhs
- **Hybrid Final Value:** Rs 62.28 Lakhs
- **Difference:** Rs 42,392 (0.68%)

The Hybrid strategy's tactical deployments successfully bought Nifty at 30-55% discounts during major crashes (2008, COVID-19), but the opportunity cost of holding 10% in FD (earning 6%) versus being fully invested (historically ~15% returns) resulted in net underperformance.

**Key Finding:** The Hybrid strategy outperformed Pure SIP during bear markets (2008: +Rs 13K, 2020: +Rs 192K, 2023: +Rs 347K) but underperformed during bull markets and recoveries due to FD opportunity cost.

**Recommendation:** For long-term wealth creation, a simple 100% SIP into Nifty 50 would have marginally outperformed the more complex Hybrid strategy over this period. The tactical "buy the dip" approach sounds attractive but didn't compensate for the lower FD returns and missed rally days.
