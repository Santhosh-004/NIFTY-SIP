import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
import os

# Set style
plt.style.use('seaborn-v0_8-whitegrid')
plt.rcParams['figure.figsize'] = (14, 8)
plt.rcParams['font.size'] = 11

# Load data
script_dir = os.path.dirname(os.path.abspath(__file__))
results_dir = os.path.join(os.path.dirname(script_dir), 'results')
data_dir = os.path.join(os.path.dirname(script_dir), 'data')

# Load hybrid daily states
hybrid_df = pd.read_csv(os.path.join(results_dir, 'hybrid_results.csv'), parse_dates=['Date'])
hybrid_df = hybrid_df.sort_values('Date')

# Load pure SIP results
pure_df = pd.read_csv(os.path.join(results_dir, 'pure_sip_results.csv'), parse_dates=['Date'])
pure_df = pure_df.sort_values('Date')

# Calculate Pure SIP portfolio value over time
# We need to merge with daily nifty prices
nifty_df = pd.read_csv(os.path.join(data_dir, 'nifty50_daily.csv'), parse_dates=['Date'])
nifty_df = nifty_df.sort_values('Date')

# Create figure with 2 subplots
fig, axes = plt.subplots(2, 1, figsize=(16, 12))

# ============ Plot 1: Portfolio Value Comparison ============
ax1 = axes[0]

# Pure SIP - need to calculate daily portfolio value
# Get first day of each month for SIP and calculate units accumulated
pure_daily = []
running_units = 0
for idx, row in nifty_df.iterrows():
    date = row['Date']
    close = row['Close']
    
    # Check if this is a SIP day (first trading day of month)
    is_first_day = (idx == 0) or (nifty_df.iloc[idx-1]['Date'].month != date.month)
    
    if is_first_day:
        running_units += 10000 / close
    
    portfolio_value = running_units * close
    pure_daily.append({
        'Date': date,
        'PortfolioValue': portfolio_value,
        'NiftyClose': close
    })

pure_daily_df = pd.DataFrame(pure_daily)

ax1.plot(hybrid_df['Date'], hybrid_df['TotalPortfolioValue'] / 100000, 
         label='Hybrid (SIP + FD + Tactical)', color='blue', linewidth=1.5)
ax1.plot(pure_daily_df['Date'], pure_daily_df['PortfolioValue'] / 100000, 
         label='Pure SIP (100% Nifty)', color='green', linewidth=1.5, alpha=0.8)

ax1.set_xlabel('Date')
ax1.set_ylabel('Portfolio Value (Lakhs Rs)')
ax1.set_title('Portfolio Value Over Time: Pure SIP vs Hybrid Strategy', fontsize=14, fontweight='bold')
ax1.legend(loc='upper left')
ax1.xaxis.set_major_formatter(mdates.DateFormatter('%Y'))
ax1.xaxis.set_major_locator(mdates.YearLocator())

# Add annotations for key events
# 2008 ATH
ax1.annotate('2008\nCrisis', xy=(pd.Timestamp('2009-03-01'), 3), fontsize=9, ha='center', color='red')
# COVID
ax1.annotate('COVID\nCrash', xy=(pd.Timestamp('2020-03-23'), 35), fontsize=9, ha='center', color='red')

ax1.grid(True, alpha=0.3)

# ============ Plot 2: Hybrid Portfolio Breakdown ============
ax2 = axes[1]

ax2.fill_between(hybrid_df['Date'], 0, hybrid_df['NiftyValue'] / 100000, 
                  label='Nifty 50 Value', color='green', alpha=0.6)
ax2.fill_between(hybrid_df['Date'], 0, hybrid_df['FDBalance'] / 100000, 
                  label='FD Balance', color='orange', alpha=0.6)

ax2.plot(hybrid_df['Date'], hybrid_df['TotalPortfolioValue'] / 100000, 
         label='Total Portfolio', color='blue', linewidth=1.5, linestyle='--')

ax2.set_xlabel('Date')
ax2.set_ylabel('Value (Lakhs Rs)')
ax2.set_title('Hybrid Strategy: Portfolio Breakdown (Nifty vs FD)', fontsize=14, fontweight='bold')
ax2.legend(loc='upper left')
ax2.xaxis.set_major_formatter(mdates.DateFormatter('%Y'))
ax2.xaxis.set_major_locator(mdates.YearLocator())
ax2.grid(True, alpha=0.3)

plt.tight_layout()
plt.savefig(os.path.join(results_dir, 'portfolio_comparison.png'), dpi=150, bbox_inches='tight')
print(f"Saved: portfolio_comparison.png")

# ============ Plot 3: FD Balance Over Time ============
fig2, ax3 = plt.subplots(figsize=(16, 6))

ax3.fill_between(hybrid_df['Date'], 0, hybrid_df['FDBalance'] / 100000, 
                  label='FD Balance', color='orange', alpha=0.7)
ax3.plot(hybrid_df['Date'], hybrid_df['FDBalance'] / 100000, color='darkorange', linewidth=1)

ax3.set_xlabel('Date')
ax3.set_ylabel('FD Balance (Lakhs Rs)')
ax3.set_title('FD Balance Over Time (Hybrid Strategy)', fontsize=14, fontweight='bold')
ax3.legend(loc='upper left')
ax3.xaxis.set_major_formatter(mdates.DateFormatter('%Y'))
ax3.xaxis.set_major_locator(mdates.YearLocator())
ax3.grid(True, alpha=0.3)

# Mark deployment events
deploy_df = pd.read_csv(os.path.join(results_dir, 'tactical_deployments.csv'), parse_dates=['Date'])
for _, row in deploy_df.iterrows():
    ax3.axvline(x=row['Date'], color='red', alpha=0.2, linewidth=0.5)

# Add legend for deployment lines
ax3.plot([], [], color='red', alpha=0.3, linewidth=0.5, label='Tactical Deployment')
ax3.legend(loc='upper left')

plt.tight_layout()
plt.savefig(os.path.join(results_dir, 'fd_balance_over_time.png'), dpi=150, bbox_inches='tight')
print(f"Saved: fd_balance_over_time.png")

# ============ Plot 4: Tactical Deployment Timeline ============
fig3, axes3 = plt.subplots(2, 1, figsize=(16, 10))

# Top: Deployment amounts over time
ax4 = axes3[0]
ax4.bar(deploy_df['Date'], deploy_df['AmountDeployed'] / 1000, width=20,
        color='red', alpha=0.7, label='Deployment Amount')
ax4.set_xlabel('Date')
ax4.set_ylabel('Amount Deployed (Thousands Rs)')
ax4.set_title('Tactical Deployment Amounts Over Time', fontsize=14, fontweight='bold')
ax4.legend()
ax4.xaxis.set_major_formatter(mdates.DateFormatter('%Y'))
ax4.xaxis.set_major_locator(mdates.YearLocator())
ax4.grid(True, alpha=0.3, axis='y')

# Bottom: Cumulative deployed vs Nifty
ax5 = axes3[1]
deploy_df['CumulativeDeployed'] = deploy_df['AmountDeployed'].cumsum()
ax5.plot(deploy_df['Date'], deploy_df['CumulativeDeployed'] / 100000, 
         label='Cumulative Deployed', color='red', linewidth=2, marker='o', markersize=3)

# Secondary y-axis for Nifty
ax5_twin = ax5.twinx()
ax5_twin.plot(nifty_df['Date'], nifty_df['Close'] / 1000, 
              color='green', alpha=0.5, linewidth=1, label='Nifty 50 (LHS)')

ax5.set_xlabel('Date')
ax5.set_ylabel('Cumulative Deployed (Lakhs Rs)', color='red')
ax5_twin.set_ylabel('Nifty 50 (Thousands)', color='green')
ax5.set_title('Cumulative Tactical Deployments vs Nifty Price', fontsize=14, fontweight='bold')
ax5.tick_params(axis='y', labelcolor='red')
ax5_twin.tick_params(axis='y', labelcolor='green')
ax5.xaxis.set_major_formatter(mdates.DateFormatter('%Y'))
ax5.xaxis.set_major_locator(mdates.YearLocator())

# Combined legend
lines1, labels1 = ax5.get_legend_handles_labels()
lines2, labels2 = ax5_twin.get_legend_handles_labels()
ax5.legend(lines1 + lines2, labels1 + labels2, loc='upper left')
ax5.grid(True, alpha=0.3)

plt.tight_layout()
plt.savefig(os.path.join(results_dir, 'deployment_timeline.png'), dpi=150, bbox_inches='tight')
print(f"Saved: deployment_timeline.png")

# ============ Plot 5: Monthly SIP Investment Timeline ============
fig4, axes4 = plt.subplots(2, 1, figsize=(16, 10))

# Pure SIP cumulative
ax6 = axes4[0]
pure_df_sorted = pure_df.sort_values('Date')
ax6.plot(pure_df_sorted['Date'], pure_df_sorted['TotalInvested'] / 100000, 
         label='Total Invested', color='blue', linewidth=2)
ax6.plot(pure_df_sorted['Date'], pure_df_sorted['PortfolioValue'] / 100000, 
         label='Portfolio Value', color='green', linewidth=2)
ax6.fill_between(pure_df_sorted['Date'], 
                  pure_df_sorted['TotalInvested'] / 100000, 
                  pure_df_sorted['PortfolioValue'] / 100000,
                  alpha=0.3, color='green', label='Returns')

ax6.set_xlabel('Date')
ax6.set_ylabel('Value (Lakhs Rs)')
ax6.set_title('Pure SIP: Investment vs Portfolio Value', fontsize=14, fontweight='bold')
ax6.legend(loc='upper left')
ax6.xaxis.set_major_formatter(mdates.DateFormatter('%Y'))
ax6.xaxis.set_major_locator(mdates.YearLocator())
ax6.grid(True, alpha=0.3)

# Hybrid cumulative
ax7 = axes4[1]
hybrid_monthly = hybrid_df[hybrid_df['IsSIPDay'] == True].copy()
if len(hybrid_monthly) > 0:
    ax7.plot(hybrid_monthly['Date'], hybrid_monthly['TotalPortfolioValue'] / 100000, 
             label='Total Portfolio Value', color='blue', linewidth=2)
    ax7.plot(hybrid_monthly['Date'], hybrid_monthly['NiftyValue'] / 100000, 
             label='Nifty Value', color='green', linewidth=2)
    ax7.plot(hybrid_monthly['Date'], hybrid_monthly['FDBalance'] / 100000, 
             label='FD Balance', color='orange', linewidth=2)

ax7.set_xlabel('Date')
ax7.set_ylabel('Value (Lakhs Rs)')
ax7.set_title('Hybrid: Portfolio Value Breakdown', fontsize=14, fontweight='bold')
ax7.legend(loc='upper left')
ax7.xaxis.set_major_formatter(mdates.DateFormatter('%Y'))
ax7.xaxis.set_major_locator(mdates.YearLocator())
ax7.grid(True, alpha=0.3)

plt.tight_layout()
plt.savefig(os.path.join(results_dir, 'sip_investment_timeline.png'), dpi=150, bbox_inches='tight')
print(f"Saved: sip_investment_timeline.png")

# ============ Plot 6: Year-by-Year Comparison ============
fig5, ax8 = plt.subplots(figsize=(16, 6))

yearly_df = pd.read_csv(os.path.join(results_dir, 'yearly_comparison.csv'))

x = yearly_df['Year']
width = 0.35

bars1 = ax8.bar(x - width/2, yearly_df['PureSIP_Value'] / 100000, width, 
                label='Pure SIP', color='green', alpha=0.7)
bars2 = ax8.bar(x + width/2, yearly_df['Hybrid_Value'] / 100000, width, 
                label='Hybrid', color='blue', alpha=0.7)

ax8.set_xlabel('Year')
ax8.set_ylabel('Portfolio Value (Lakhs Rs)')
ax8.set_title('Year-by-Year Portfolio Value Comparison', fontsize=14, fontweight='bold')
ax8.legend()
ax8.grid(True, alpha=0.3, axis='y')

# Add difference annotation
for i, row in yearly_df.iterrows():
    diff = row['Hybrid_Value'] - row['PureSIP_Value']
    color = 'green' if diff > 0 else 'red'
    ax8.annotate(f'{diff/1000:.0f}K', 
                 xy=(row['Year'], max(row['PureSIP_Value'], row['Hybrid_Value']) / 100000),
                 ha='center', va='bottom', fontsize=7, color=color)

plt.tight_layout()
plt.savefig(os.path.join(results_dir, 'yearly_comparison.png'), dpi=150, bbox_inches='tight')
print(f"Saved: yearly_comparison.png")

# ============ Summary Statistics Plot ============
fig6, axes6 = plt.subplots(2, 2, figsize=(14, 10))

# 1. Final Values Comparison
ax9 = axes6[0, 0]
strategies = ['Pure SIP', 'Hybrid']
values = [62.70, 62.40]  # Lakhs
colors = ['green', 'blue']
bars = ax9.bar(strategies, values, color=colors, alpha=0.7)
ax9.set_ylabel('Final Value (Lakhs Rs)')
ax9.set_title('Final Portfolio Value', fontsize=12, fontweight='bold')
ax9.set_ylim(0, 70)
for bar, val in zip(bars, values):
    ax9.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 1, 
             f'Rs {val:.2f}L', ha='center', fontsize=11)

# 2. Returns Comparison
ax10 = axes6[0, 1]
returns = [181.18, 179.85]
bars = ax10.bar(strategies, returns, color=colors, alpha=0.7)
ax10.set_ylabel('Returns %')
ax10.set_title('Total Returns %', fontsize=12, fontweight='bold')
ax10.set_ylim(0, 200)
for bar, val in zip(bars, returns):
    ax10.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 2, 
              f'{val:.2f}%', ha='center', fontsize=11)

# 3. Deployment Distribution
ax11 = axes6[1, 0]
deploy_df['Year'] = deploy_df['Date'].dt.year
yearly_deployments = deploy_df.groupby('Year')['AmountDeployed'].sum() / 1000
ax11.bar(yearly_deployments.index, yearly_deployments.values, color='red', alpha=0.7)
ax11.set_xlabel('Year')
ax11.set_ylabel('Amount Deployed (Thousands Rs)')
ax11.set_title('Yearly Tactical Deployments', fontsize=12, fontweight='bold')
ax11.grid(True, alpha=0.3, axis='y')

# 4. Returns % by Year
ax12 = axes6[1, 1]
yearly_df['ReturnPct_Pure'] = ((yearly_df['PureSIP_Value'] - yearly_df['PureSIP_Invested']) / yearly_df['PureSIP_Invested']) * 100
yearly_df['ReturnPct_Hybrid'] = ((yearly_df['Hybrid_Value'] - yearly_df['Hybrid_Invested']) / yearly_df['Hybrid_Invested']) * 100

ax12.plot(yearly_df['Year'], yearly_df['ReturnPct_Pure'], 
          label='Pure SIP', color='green', marker='o', linewidth=2)
ax12.plot(yearly_df['Year'], yearly_df['ReturnPct_Hybrid'], 
          label='Hybrid', color='blue', marker='s', linewidth=2)
ax12.axhline(y=0, color='black', linestyle='--', alpha=0.3)
ax12.set_xlabel('Year')
ax12.set_ylabel('Returns %')
ax12.set_title('Yearly Returns %', fontsize=12, fontweight='bold')
ax12.legend()
ax12.grid(True, alpha=0.3)

plt.tight_layout()
plt.savefig(os.path.join(results_dir, 'summary_statistics.png'), dpi=150, bbox_inches='tight')
print(f"Saved: summary_statistics.png")

print("\nAll charts saved to results/ directory!")
plt.show()
