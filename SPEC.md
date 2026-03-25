# Nifty 50 Investment Strategy Comparison: SIP vs Hybrid (SIP + FD)

## Project Overview

This project compares two investment strategies over the period from 1991 to 2026:

1. **Strategy A (Pure SIP):** 100% of SIP amount invested into Nifty 50 on the 1st of every month
2. **Strategy B (Hybrid):** 90% of SIP invested into Nifty 50 on the 1st of every month, with 10% held in a Fixed Deposit (FD) and deployed tactically during market corrections

---

## Investment Parameters

### SIP Configuration
- **Monthly SIP Amount:** ₹10,000 (fixed throughout the experiment)
- **Investment Date:** 1st of every month (or next trading day if 1st is a holiday/weekend)
- **Period:** January 1991 to March 2026

### Strategy A: Pure SIP
- 100% of ₹10,000 = ₹10,000 invested in Nifty 50 index on the 1st of each month
- No tactical allocation changes
- Total invested over period: ~₹4.22 lakhs (422 months × ₹10,000)

### Strategy B: Hybrid SIP + FD + Tactical Deployment

#### Base Allocation
- **Nifty 50 (90%):** ₹9,000 invested on the 1st of each month
- **FD (10%):** ₹1,000 held in FD @ 7% per annum

#### FD Terms
- **FD Interest Rate:** 7% per annum
- **Breaking Cost:** 1% penalty on interest (effectively 6% earned)
- **Interest Calculation:** Simple interest based on actual days invested
- **Compounding:** No compounding; interest calculated on original principal

#### Tactical Deployment Rules (Dip-Buying Strategy)
| Nifty 50 Drop from ATH | Action |
|------------------------|--------|
| -5% | Deploy 15% of ORIGINAL FD corpus (at cycle start) into Nifty 50 |
| -10% | Deploy another 15% of ORIGINAL FD corpus into Nifty 50 |
| -15% | Deploy another 15% of ORIGINAL FD corpus into Nifty 50 |
| -20% | Deploy another 15% of ORIGINAL FD corpus into Nifty 50 |
| ... | Continue in multiples of 5% |

#### Key Rules for Tactical Deployment
1. **ATH Definition:** All-Time High is the highest closing price Nifty 50 has ever reached
2. **ATH Reset:** When Nifty makes a new ATH after a correction, thresholds reset (start fresh from 5%), and a new FD cycle begins
3. **Original FD Corpus:** At the start of each ATH cycle, the FD balance is recorded as the "Original FD Corpus". All tactical deployments are calculated as 15% of THIS original amount, NOT the current balance
4. **Fixed Deployment Amount:** The amount deployed at each threshold is FIXED (15% of original FD at cycle start). Example: if Original FD = Rs 10,000, each deployment = Rs 1,500, regardless of how much remains in FD
5. **New FD Creation:** After each tactical deployment, the REMAINING FD amount becomes the new FD (continuing to earn interest)
6. **Threshold Tracking:** Monitor daily; trigger when Nifty drops X% from ATH (where X is multiples of 5)
7. **Replenishment:** The 10% SIP continues flowing into the new FD to rebuild the corpus
8. **Multiple Thresholds Same Day:** If Nifty drops 15% in one day, deploy 45% (5%+10%+15%) = Rs 4,500 (3 x 1,500) of original FD
9. **Partial Deployment:** If remaining FD balance is less than the fixed deployment amount, deploy only what's available
10. **No Cash Position:** Portfolio is always either fully in FD or fully deployed into Nifty 50 (no idle cash)

---

## Data Requirements

### Nifty 50 Daily Data
- **Source:** National Stock Exchange (NSE) historical data
- **Period:** January 1, 1991 to March 24, 2026
- **Fields Required:**
  - Date (trading day)
  - Open price
  - High price
  - Low price
  - Close price (primary)
  - Volume
  - ( ATH calculation based on cumulative max of close prices)

### Data Points to Extract
1. Daily closing prices
2. All-Time High (ATH) tracking per day
3. Monthly 1st trading day prices
4. Days when thresholds (5%, 10%, 15%...) were crossed

---

## Calculation Methodology

### Strategy A: Pure SIP Returns
```
For each month (1st trading day):
  units_bought = 10,000 / nifty_close_price_on_1st
  total_units += units_bought
  
Final Value = total_units * nifty_close_price_final_day
```

### Strategy B: Hybrid Returns

#### State Management
- **FD Corpus:** Single unified FD balance (either all in FD or deployed)
- **Original FD At Cycle Start:** Recorded when ATH is set; used to calculate fixed deployment amounts
- **Deployed Units:** Nifty 50 units accumulated from SIP and tactical deployments
- **Active Thresholds:** Set of triggered threshold percentages (reset on new ATH)

#### Monthly SIP Flow (1st of each month)
```
nifty_investment = 9,000
fd_contribution = 1,000

units_bought = nifty_investment / current_close
nifty_units += units_bought

if funds_in_fd:
    fd_balance += fd_contribution
else:
    fd_balance = fd_contribution
    funds_in_fd = True
    original_fd_at_cycle_start = fd_balance
```

#### Tactical Deployment (on threshold breach)
```
for each day:
  current_ath = max(all_time_highs_up_to_today)
  current_drop_pct = (current_ath - current_close) / current_ath * 100
  
  for threshold in [5, 10, 15, 20, ...]:
    if current_drop_pct >= threshold AND threshold not yet deployed:
      deploy_amount = original_fd_at_cycle_start * 0.15  # FIXED amount
      if deploy_amount > fd_balance:
          deploy_amount = fd_balance  # Deploy only what's available
      units_bought = deploy_amount / current_close
      nifty_units += units_bought
      fd_balance -= deploy_amount
      mark threshold as deployed
      if fd_balance <= 0:
          funds_in_fd = False
```

#### FD Interest Calculation
```
if funds_in_fd AND days_elapsed > 0:
    daily_interest = (fd_balance * 6%) / 365 * days_elapsed
    fd_balance += daily_interest
    fd_interest_earned += daily_interest
```

#### New ATH Reset
```
if current_close > current_ath:
    current_ath = current_close
    reset all thresholds to not deployed
    original_fd_at_cycle_start = fd_balance  # New cycle starts with current FD
```

#### Final Value
```
Final Value = (nifty_units * final_nifty_close) + fd_balance
```

---

## Performance Metrics to Calculate

### For Both Strategies
1. **Total Amount Invested:** Sum of all SIP contributions
2. **Final Portfolio Value:** Current value at end of period
3. **Absolute Returns:** Final Value - Total Invested
4. **XIRR (Internal Rate of Return):** Annualized return rate
5. **Total Returns %:** (Absolute Returns / Total Invested) × 100

### For Strategy B (Additional)
1. **Total FD Interest Earned:** Sum of all interest credited
2. **FD Breakage Events:** Count of threshold deployments
3. **Average Days FD Was Held:** Total days / number of breakages
4. **Tactical Gain/Loss:** P&L from tactical deployments specifically

### Comparative Analysis
1. **Difference in Final Values:** Strategy B - Strategy A
2. **Outperformance Percentage:** ((Strategy B Value - Strategy A Value) / Strategy A Value) × 100
3. **Year-by-Year Comparison:** Breakdown by calendar year
4. **Bear Market Performance:** Compare during known bear periods (2008, 2020, etc.)

---

## Key Bear Market Periods (For Context)

| Period | Approximate Drop | Cause |
|--------|------------------|-------|
| 1992 | ~30% | Harshad Mehta scam |
| 2000-2001 | ~50% | Dot-com bubble |
| 2008 | ~60% | Global Financial Crisis |
| 2011 | ~20% | European debt crisis |
| 2015-2016 | ~15% | Demonetization |
| 2020 | ~40% | COVID-19 pandemic |
| 2022 | ~20% | Rate hikes, inflation |

---

## Assumptions and Limitations

### Assumptions
1. **Execution Price:** All investments execute at the closing price on the investment/trigger day
2. **No Slippage:** Transaction costs (brokerage, STT, etc.) are ignored
3. **FD Continuity:** FD can be partially broken at any time; 1% penalty applies only to earned interest
4. **Threshold Memory:** System remembers which thresholds have been triggered per ATH cycle (reset on new ATH)
5. **SIP Punctuality:** SIP happens on 1st of every month without fail
6. **FD Interest:** Paid at 6% simple interest for actual days held (7% - 1% break cost)
7. **Unified FD:** Only one FD at a time; no separate cash or multiple FD accounts
8. **All-In State:** At any point, funds are either 100% in Nifty 50 or 100% in FD

### Limitations
1. **Tax Implications:** Not considered (capital gains tax, TDS on FD interest)
2. **Inflation Adjustment:** Not considered
3. **FD Rate Fluctuation:** 7% FD rate assumed constant throughout (actual rates varied)
4. **Nifty 50 vs Index Fund:** Returns assume zero tracking error (actual index funds have slight deviation)
5. **Dividend Adjustment:** Nifty 50 is a price index (does not include dividends)

---

## Output Requirements

### 1. Terminal Output
- Summary statistics for both strategies
- Year-by-year comparison table
- Key event log (threshold breaches)

### 2. Data Files
- `nifty50_daily_data.csv` - Raw historical data
- `sip_strategy_results.csv` - Monthly breakdown for Strategy A
- `hybrid_strategy_results.csv` - Monthly breakdown for Strategy B
- `comparison_summary.csv` - Final comparison metrics

### 3. Visualization (if implemented)
- Portfolio value growth chart (both strategies)
- Investment timeline with threshold markers
- Rolling XIRR comparison

---

## Implementation Plan

### Phase 1: Data Acquisition
- [ ] Obtain/purchase Nifty 50 daily data (1991-2026)
- [ ] Clean and validate data
- [ ] Store in CSV format

### Phase 2: Strategy A Implementation
- [ ] Build SIP calculator for pure Nifty 50
- [ ] Calculate final values and returns

### Phase 3: Strategy B Implementation
- [ ] Build hybrid model with FD component
- [ ] Implement ATH tracking
- [ ] Implement tactical deployment logic
- [ ] Calculate FD interest accrual

### Phase 4: Analysis
- [ ] Generate comparison metrics
- [ ] Year-by-year breakdown
- [ ] Bear market analysis
- [ ] Generate summary report

---

## File Structure

```
investment-sip-lumpsum/
├── SPEC.md                          # This file
├── README.md                        # Project overview
├── data/
│   └── nifty50_daily_1991_2026.csv  # Raw historical data
├── src/
│   ├── __init__.py
│   ├── data_loader.py               # Load and clean data
│   ├── pure_sip_strategy.py         # Strategy A implementation
│   ├── hybrid_strategy.py           # Strategy B implementation
│   ├── metrics.py                   # Calculate returns, XIRR, etc.
│   └── main.py                      # Orchestration
├── results/
│   ├── pure_sip_results.csv
│   ├── hybrid_results.csv
│   └── comparison_summary.csv
└── tests/
    └── test_strategies.py           # Unit tests
```

---

## Confirmed Clarifications

1. **FD Replenishment:** ✅ Confirmed - 10% SIP continues flowing into FD every month regardless of market direction
2. **ATH Reset:** ✅ Confirmed - When Nifty makes a new ATH after a correction, thresholds reset (start fresh from 5%)
3. **FD Penalty:** ✅ Confirmed - 1% penalty applies only to interest portion, not principal
4. **Multiple Thresholds Same Day:** ✅ Confirmed - If Nifty drops 15% in one day, deploy 45% (5%+10%+15%) of FD corpus at those levels
5. **New FD Creation:** ✅ Confirmed - After tactical deployment, remaining FD continues as single unified FD; portfolio is either all in Nifty 50 or all in FD

---

## Success Criteria

The experiment will be considered successful if:
1. All daily data from 1991-2026 is accurately processed
2. Both strategies are calculated correctly per the specification
3. Results are reproducible and mathematically verifiable
4. Clear comparison shows which strategy outperforms and under what conditions
