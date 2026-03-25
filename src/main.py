import pandas as pd
import numpy as np
from datetime import datetime
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from data_loader import download_nifty50_data, load_nifty50_from_csv, calculate_ath, calculate_drop_from_ath
from pure_sip_strategy import PureSIPStrategy
from hybrid_strategy import HybridStrategy


def calculate_xirr(cash_flows, dates, guess=0.1):
    """
    Calculate the Extended Internal Rate of Return (XIRR).
    
    Args:
        cash_flows: List of cash flows (negative for investments, positive for returns)
        dates: List of dates corresponding to cash flows
        guess: Initial guess for the rate
        
    Returns:
        Annualized XIRR as a percentage
    """
    if len(cash_flows) != len(dates):
        raise ValueError("cash_flows and dates must have the same length")
    
    if len(cash_flows) < 2:
        return 0
    
    day_counts = [(d - dates[0]).days for d in dates]
    max_days = max(day_counts) if max(day_counts) > 0 else 1
    
    def xnpv(rate):
        return sum(cf / (1 + rate) ** (d / 365.0) for cf, d in zip(cash_flows, day_counts))
    
    def xirr_func(rate):
        return xnpv(rate)
    
    from scipy.optimize import brentq
    try:
        result = brentq(xirr_func, -0.99, 10.0, xtol=1e-10, maxiter=500)
        return result * 100
    except:
        return 0


def calculate_yearly_comparison(pure_sip_results: pd.DataFrame, hybrid_results: pd.DataFrame, 
                                 df: pd.DataFrame) -> pd.DataFrame:
    """Calculate year-by-year comparison of both strategies."""
    pure_sip_results = pure_sip_results.copy()
    hybrid_results = hybrid_results.copy()
    
    pure_sip_results['Date'] = pd.to_datetime(pure_sip_results['Date'])
    hybrid_results['Date'] = pd.to_datetime(hybrid_results['Date'])
    
    pure_sip_results['Year'] = pure_sip_results['Date'].dt.year
    hybrid_results['Year'] = hybrid_results['Date'].dt.year
    
    yearly_data = []
    
    years = sorted(set(pure_sip_results['Year'].tolist()))
    
    for year in years:
        pure_year = pure_sip_results[pure_sip_results['Year'] == year]
        hybrid_year = hybrid_results[hybrid_results['Year'] == year]
        
        if len(pure_year) > 0:
            year_end_date = pure_year.iloc[-1]['Date']
            year_end_close = df[df['Date'] <= year_end_date].iloc[-1]['Close']
            
            pure_value = pure_year.iloc[-1]['TotalUnits'] * year_end_close
            hybrid_value = (hybrid_year.iloc[-1]['NiftyValue'] + hybrid_year.iloc[-1]['FDBalance']) if len(hybrid_year) > 0 else hybrid_results.iloc[-1]['TotalPortfolioValue']
            
            pure_invested = pure_year.iloc[-1]['TotalInvested']
            hybrid_invested = hybrid_year.iloc[-1]['TotalInvested']
            
            yearly_data.append({
                'Year': year,
                'PureSIP_Value': pure_value,
                'Hybrid_Value': hybrid_value,
                'PureSIP_Invested': pure_invested,
                'Hybrid_Invested': hybrid_invested,
                'PureSIP_Returns': pure_value - pure_invested,
                'Hybrid_Returns': hybrid_value - hybrid_invested,
                'Hybrid_Outperformance': hybrid_value - pure_value
            })
    
    return pd.DataFrame(yearly_data)


def main():
    print("=" * 80)
    print("NIFTY 50 INVESTMENT STRATEGY COMPARISON")
    print("=" * 80)
    
    script_dir = os.path.dirname(os.path.abspath(__file__))
    data_dir = os.path.join(os.path.dirname(script_dir), 'data')
    results_dir = os.path.join(os.path.dirname(script_dir), 'results')
    
    os.makedirs(data_dir, exist_ok=True)
    os.makedirs(results_dir, exist_ok=True)
    
    nifty_csv_path = os.path.join(data_dir, 'nifty50_daily.csv')
    
    if os.path.exists(nifty_csv_path):
        print(f"\nLoading Nifty 50 data from {nifty_csv_path}...")
        df = load_nifty50_from_csv(nifty_csv_path)
    else:
        print("\nDownloading Nifty 50 data...")
        print("(Note: Yahoo Finance data typically available from 2007 onwards)")
        df = download_nifty50_data()
        df.to_csv(nifty_csv_path, index=False)
        print(f"Data saved to {nifty_csv_path}")
    
    print(f"\nData loaded: {len(df)} trading days")
    print(f"Date range: {df['Date'].min().strftime('%Y-%m-%d')} to {df['Date'].max().strftime('%Y-%m-%d')}")
    
    df = df.sort_values('Date').reset_index(drop=True)
    df = calculate_ath(df)
    df = calculate_drop_from_ath(df)
    
    SIP_AMOUNT = 10000
    
    print(f"\n{'=' * 80}")
    print("STRATEGY A: PURE SIP (100% into Nifty 50 on 1st of month)")
    print(f"{'=' * 80}")
    
    pure_sip = PureSIPStrategy(sip_amount=SIP_AMOUNT)
    pure_sip_results = pure_sip.run(df)
    
    final_close = df.iloc[-1]['Close']
    pure_summary = pure_sip.get_summary(final_close)
    
    print(f"\nTotal Invested: {pure_summary['TotalInvested']:,.0f}")
    print(f"Total Units Accumulated: {pure_summary['TotalUnits']:.4f}")
    print(f"Final Portfolio Value: {pure_summary['FinalValue']:,.0f}")
    print(f"Absolute Returns: {pure_summary['AbsoluteReturns']:,.0f}")
    print(f"Returns %: {pure_summary['ReturnsPct']:.2f}%")
    
    print(f"\n{'=' * 80}")
    print("STRATEGY B: HYBRID (90% SIP + 10% FD + TACTICAL DEPLOYMENT)")
    print(f"{'=' * 80}")
    
    hybrid = HybridStrategy(sip_amount=SIP_AMOUNT)
    hybrid_daily_states = hybrid.run(df)
    
    hybrid_summary = hybrid.get_summary(final_close)
    
    print(f"\nTotal Invested: {hybrid_summary['TotalInvested']:,.0f}")
    print(f"  - Nifty Investment (90%): {hybrid_summary['TotalNiftyInvested']:,.0f}")
    print(f"  - FD Contribution (10%): {hybrid_summary['TotalFDContributed']:,.0f}")
    print(f"Total Nifty Units: {hybrid_summary['TotalNiftyUnits']:.4f}")
    print(f"FD Interest Earned: {hybrid_summary['FDInterestEarned']:,.0f}")
    print(f"Final Portfolio Value: {hybrid_summary['FinalValue']:,.0f}")
    print(f"Absolute Returns: {hybrid_summary['AbsoluteReturns']:,.0f}")
    print(f"Returns %: {hybrid_summary['ReturnsPct']:.2f}%")
    print(f"Tactical Deployments: {hybrid_summary['DeploymentEvents']}")
    print(f"Amount Deployed Tactically: {hybrid_summary['TotalTacticalDeployed']:,.0f}")
    
    print(f"\n{'=' * 80}")
    print("COMPARISON SUMMARY")
    print(f"{'=' * 80}")
    
    diff = hybrid_summary['FinalValue'] - pure_summary['FinalValue']
    outperformance_pct = (diff / pure_summary['FinalValue']) * 100
    
    print(f"\n{'Metric':<30} {'Pure SIP':>20} {'Hybrid':>20}")
    print("-" * 70)
    print(f"{'Total Invested':<30} {pure_summary['TotalInvested']:>18,.0f} {hybrid_summary['TotalInvested']:>18,.0f}")
    print(f"{'Final Value':<30} {pure_summary['FinalValue']:>18,.0f} {hybrid_summary['FinalValue']:>18,.0f}")
    print(f"{'Absolute Returns':<30} {pure_summary['AbsoluteReturns']:>18,.0f} {hybrid_summary['AbsoluteReturns']:>18,.0f}")
    print(f"{'Returns %':<30} {pure_summary['ReturnsPct']:>18.2f}% {hybrid_summary['ReturnsPct']:>18.2f}%")
    print("-" * 70)
    print(f"{'Hybrid Outperformance':<30} {diff:>18,.0f} ({outperformance_pct:.2f}%)")
    
    deployment_log = hybrid.get_deployment_log()
    if len(deployment_log) > 0:
        print(f"\n{'=' * 80}")
        print("TACTICAL DEPLOYMENT EVENTS")
        print(f"{'=' * 80}")
        print(deployment_log.to_string(index=False))
        
        deployment_csv_path = os.path.join(results_dir, 'tactical_deployments.csv')
        deployment_log.to_csv(deployment_csv_path, index=False)
        print(f"\nDeployment log saved to {deployment_csv_path}")
    
    pure_sip_csv_path = os.path.join(results_dir, 'pure_sip_results.csv')
    pure_sip_results.to_csv(pure_sip_csv_path, index=False)
    print(f"\nPure SIP results saved to {pure_sip_csv_path}")
    
    hybrid_csv_path = os.path.join(results_dir, 'hybrid_results.csv')
    hybrid_daily_states.to_csv(hybrid_csv_path, index=False)
    print(f"Hybrid results saved to {hybrid_csv_path}")
    
    yearly_comparison = calculate_yearly_comparison(pure_sip_results, hybrid_daily_states, df)
    if len(yearly_comparison) > 0:
        yearly_csv_path = os.path.join(results_dir, 'yearly_comparison.csv')
        yearly_comparison.to_csv(yearly_csv_path, index=False)
        print(f"Yearly comparison saved to {yearly_csv_path}")
        
        print(f"\n{'=' * 80}")
        print("YEAR-BY-YEAR COMPARISON")
        print(f"{'=' * 80}")
        print(yearly_comparison.to_string(index=False))
    
    print(f"\n{'=' * 80}")
    print("BEAR MARKET ANALYSIS")
    print(f"{'=' * 80}")
    
    bear_markets = [
        {'name': '2008 Financial Crisis', 'start': '2008-01-01', 'end': '2009-03-09', 'expected_drop': 60},
        {'name': 'COVID-19 Crash', 'start': '2020-02-01', 'end': '2020-03-23', 'expected_drop': 40},
        {'name': '2022 Correction', 'start': '2022-01-01', 'end': '2022-10-10', 'expected_drop': 20},
    ]
    
    for bm in bear_markets:
        start_date = pd.Timestamp(bm['start'])
        end_date = pd.Timestamp(bm['end'])
        
        bm_data = df[(df['Date'] >= start_date) & (df['Date'] <= end_date)]
        
        if len(bm_data) > 0:
            start_close = bm_data.iloc[0]['Close']
            end_close = bm_data.iloc[-1]['Close']
            actual_drop = ((start_close - end_close) / start_close) * 100
            
            print(f"\n{bm['name']}:")
            print(f"  Period: {bm_data.iloc[0]['Date'].strftime('%Y-%m-%d')} to {bm_data.iloc[-1]['Date'].strftime('%Y-%m-%d')}")
            print(f"  Nifty: {start_close:,.2f} -> {end_close:,.2f} (Drop: {actual_drop:.1f}%)")
    
    print(f"\n{'=' * 80}")
    print("DATA NOTE")
    print(f"{'=' * 80}")
    print("""
    Note: Yahoo Finance (yfinance) provides Nifty 50 data from approximately 2007 onwards.
    For backtesting from 1991, you would need to obtain historical data from:
    - NSE India (historical data products)
    - Bloomberg Terminal
    - Refinitiv
    - Other commercial data providers
    
    The current analysis uses all available data from the data source.
    """)
    
    print("\nAnalysis complete!")


if __name__ == '__main__':
    main()
