import pandas as pd
import numpy as np
from typing import Dict, List, Tuple, Set
from datetime import datetime, date


class FDConglomerate:
    """
    Manages a Fixed Deposit with multiple tranches.
    Each tranche has its own principal and start date.
    Interest is calculated as simple interest on original principal.
    """
    
    def __init__(self, fd_rate: float = 0.07, break_cost: float = 0.01):
        self.fd_rate = fd_rate
        self.break_rate = fd_rate - break_cost  # 6% effective
        self.tranches: List[Dict] = []  # Each tranche: {principal, start_date}
    
    def add_contribution(self, amount: float, contribution_date: date):
        """Add a new tranche to the FD."""
        self.tranches.append({
            'principal': amount,
            'start_date': contribution_date
        })
    
    def get_total_principal(self) -> float:
        """Get sum of all tranche principals."""
        return sum(t['principal'] for t in self.tranches)
    
    def get_value_on_date(self, calc_date: date) -> Tuple[float, float]:
        """
        Calculate total FD value on given date (principal + interest).
        Interest = sum of (principal × rate × days/365) for each tranche.
        Returns: (total_value, total_interest)
        """
        if not self.tranches:
            return 0.0, 0.0
        
        total_interest = 0.0
        for tranche in self.tranches:
            days = (calc_date - tranche['start_date']).days
            if days < 0:
                days = 0
            interest = tranche['principal'] * self.break_rate * (days / 365)
            total_interest += interest
        
        total_principal = self.get_total_principal()
        return total_principal + total_interest, total_interest
    
    def break_fd(self, break_date: date) -> Tuple[float, float]:
        """
        Break entire FD and return total value (principal + interest).
        After break, FD is empty.
        Returns: (total_value, total_interest)
        """
        total_value, total_interest = self.get_value_on_date(break_date)
        self.tranches = []
        return total_value, total_interest
    
    def create_new_fd_from_remaining(self, remaining_amount: float, new_start_date: date):
        """
        After breaking, create new FD with remaining amount as single tranche.
        """
        self.tranches = [{
            'principal': remaining_amount,
            'start_date': new_start_date
        }]
    
    def is_empty(self) -> bool:
        return len(self.tranches) == 0


class HybridStrategy:
    """
    Strategy B: Hybrid SIP + FD + Tactical Deployment
    
    - 90% of SIP goes to Nifty 50 on 1st of every month
    - 10% goes to FD with proper maturity tracking
    - Tactical deployment: When Nifty drops X% from ATH, break ENTIRE FD
    - Deploy 15% of (principal + interest) to Nifty
    - Remaining 85% creates new FD with fresh 365-day cycle
    - Each monthly SIP adds a new tranche to current FD
    """
    
    def __init__(self, sip_amount: float = 10000, fd_rate: float = 0.07, 
                 fd_break_cost: float = 0.01, deployment_pct: float = 0.15):
        self.sip_amount = sip_amount
        self.nifty_sip_pct = 0.90
        self.fd_sip_pct = 0.10
        self.deployment_pct = deployment_pct
        
        self.total_invested = 0
        self.total_nifty_invested = 0
        self.nifty_units = 0
        self.fd = FDConglomerate(fd_rate=fd_rate, break_cost=fd_break_cost)
        
        self.investments = []
        self.fd_interest_earned = 0
        self.deployment_events = []
        
        self.current_ath = 0
        self.thresholds_deployed: Set[int] = set()
        
        self.last_update_date = None
        self.funds_in_fd = True
        self.original_fd_at_cycle_start = 0.0
    
    def run(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Run the hybrid strategy on the given dataframe.
        """
        df = df.copy()
        df = df.sort_values('Date').reset_index(drop=True)
        
        self.last_update_date = df.iloc[0]['Date'].date() if hasattr(df.iloc[0]['Date'], 'date') else df.iloc[0]['Date']
        self.current_ath = df.iloc[0]['Close']
        
        first_trading_days = self._get_first_trading_days(df)
        # Convert to date objects for consistent comparison
        sip_dates = set()
        for d in first_trading_days['Date'].tolist():
            if hasattr(d, 'date'):
                sip_dates.add(d.date())
            else:
                sip_dates.add(d)
        
        daily_states = []
        
        for idx, row in df.iterrows():
            date = row['Date'].date()
            close = row['Close']
            
            is_sip_day = date in sip_dates
            
            if is_sip_day:
                self._process_sip(date, close)
            
            if close > self.current_ath:
                self.current_ath = close
                self.thresholds_deployed.clear()
                self.original_fd_at_cycle_start = self.fd.get_total_principal()
            
            drop_pct = ((self.current_ath - close) / self.current_ath) * 100 if self.current_ath > 0 else 0
            
            thresholds_to_deploy = []
            threshold_level = 5
            while drop_pct >= threshold_level:
                if threshold_level not in self.thresholds_deployed:
                    thresholds_to_deploy.append(threshold_level)
                threshold_level += 5
            
            total_deployed_today = 0
            remaining_fd_value = None
            for threshold in thresholds_to_deploy:
                if self.funds_in_fd and not self.fd.is_empty():
                    deployed = self._deploy_at_threshold(date, close, threshold, remaining_fd_value)
                    self.thresholds_deployed.add(threshold)
                    total_deployed_today += deployed
                    if remaining_fd_value is None:
                        remaining_fd_value = remaining_amount if 'remaining_amount' in dir() else (self.fd.get_total_principal() if not self.fd.is_empty() else 0)
            
            nifty_value = self.nifty_units * close
            fd_value, fd_interest = self.fd.get_value_on_date(date)
            
            daily_states.append({
                'Date': date,
                'NiftyClose': close,
                'ATH': self.current_ath,
                'DropFromATH': drop_pct,
                'FDStatus': 'FD' if self.funds_in_fd else 'Nifty',
                'FDBalance': fd_value,
                'FDInterest': fd_interest,
                'FDTranches': len(self.fd.tranches),
                'NiftyUnits': self.nifty_units,
                'NiftyValue': nifty_value,
                'TotalPortfolioValue': nifty_value + fd_value,
                'TotalInvested': self.total_invested,
                'DailyDeploymentAmount': total_deployed_today,
                'IsSIPDay': is_sip_day
            })
            
            self.last_update_date = date
        
        return pd.DataFrame(daily_states)
    
    def _process_sip(self, sip_date, close):
        """Process monthly SIP."""
        self.total_invested += self.sip_amount
        nifty_contribution = self.sip_amount * self.nifty_sip_pct
        fd_contribution = self.sip_amount * self.fd_sip_pct
        self.total_nifty_invested += nifty_contribution
        
        units_bought = nifty_contribution / close
        self.nifty_units += units_bought
        
        if self.funds_in_fd:
            self.fd.add_contribution(fd_contribution, sip_date)
        else:
            self.fd.add_contribution(fd_contribution, sip_date)
            self.funds_in_fd = True
            self.original_fd_at_cycle_start = self.fd.get_total_principal()
        
        self.investments.append({
            'Date': sip_date,
            'Type': 'Monthly SIP',
            'NiftyClose': close,
            'SIPAmount': self.sip_amount,
            'NiftyInvestment': nifty_contribution,
            'FDContribution': fd_contribution,
            'UnitsBought': units_bought,
            'TotalNiftyUnits': self.nifty_units,
            'FDTotalPrincipal': self.fd.get_total_principal(),
            'FDValue': self.fd.get_value_on_date(sip_date)[0]
        })
    
    def _deploy_at_threshold(self, deploy_date, close, threshold):
        """Deploy 15% of original FD corpus at given threshold (fixed amount)."""
        total_fd_value, total_interest = self.fd.get_value_on_date(deploy_date)
        
        if total_fd_value <= 0:
            self.funds_in_fd = False
            return 0
        
        deploy_amount = self.original_fd_at_cycle_start * self.deployment_pct
        
        if deploy_amount > total_fd_value:
            deploy_amount = total_fd_value
        
        remaining_amount = total_fd_value - deploy_amount
        
        units_bought = deploy_amount / close
        self.nifty_units += units_bought
        self.fd_interest_earned += total_interest
        
        self.deployment_events.append({
            'Date': deploy_date,
            'Threshold': threshold,
            'TotalFDValue': total_fd_value,
            'OriginalFDAtCycleStart': self.original_fd_at_cycle_start,
            'FDInterestEarned': total_interest,
            'AmountDeployed': deploy_amount,
            'RemainingToNewFD': remaining_amount,
            'NiftyClose': close,
            'UnitsBought': units_bought,
            'FDTranchesAfter': 1
        })
        
        if remaining_amount > 0:
            self.fd.create_new_fd_from_remaining(remaining_amount, deploy_date)
            self.funds_in_fd = True
        else:
            self.funds_in_fd = False
            self.fd.tranches = []
        
        return deploy_amount
    
    def _get_first_trading_days(self, df: pd.DataFrame) -> pd.DataFrame:
        """Get the first trading day of each month."""
        df = df.copy()
        df['DateOnly'] = df['Date'].dt.date
        df['YearMonth'] = df['Date'].dt.to_period('M')
        first_days = df.groupby('YearMonth').first().reset_index()
        return first_days
    
    def get_final_value(self, final_close_price: float) -> float:
        """Get the final portfolio value at given closing price."""
        nifty_value = self.nifty_units * final_close_price
        calc_date = self.last_update_date if self.last_update_date else date.today()
        fd_value, _ = self.fd.get_value_on_date(calc_date)
        return nifty_value + fd_value
    
    def get_summary(self, final_close_price: float) -> Dict:
        """Get summary statistics."""
        final_value = self.get_final_value(final_close_price)
        absolute_returns = final_value - self.total_invested
        returns_pct = (absolute_returns / self.total_invested) * 100
        
        total_tactical_deployed = sum(e['AmountDeployed'] for e in self.deployment_events)
        
        return {
            'Strategy': 'Hybrid (90% SIP + 10% FD + Tactical)',
            'TotalInvested': self.total_invested,
            'TotalNiftyInvested': self.total_nifty_invested,
            'TotalFDContributed': self.total_invested - self.total_nifty_invested,
            'TotalNiftyUnits': self.nifty_units,
            'FDInterestEarned': self.fd_interest_earned,
            'FinalValue': final_value,
            'AbsoluteReturns': absolute_returns,
            'ReturnsPct': returns_pct,
            'DeploymentEvents': len(self.deployment_events),
            'TotalTacticalDeployed': total_tactical_deployed
        }
    
    def get_deployment_log(self) -> pd.DataFrame:
        """Get the log of all tactical deployment events."""
        return pd.DataFrame(self.deployment_events)
    
    def get_investment_log(self) -> pd.DataFrame:
        """Get the log of all SIP investments."""
        return pd.DataFrame(self.investments)


if __name__ == '__main__':
    from data_loader import download_nifty50_data
    
    print("Testing Hybrid Strategy with Correct FD Mechanics...")
    df = download_nifty50_data()
    
    strategy = HybridStrategy(sip_amount=10000)
    daily_states = strategy.run(df)
    
    print(f"\nDaily states (first 5 rows):")
    print(daily_states.head())
    
    print(f"\nDaily states (last 5 rows):")
    print(daily_states.tail())
    
    print(f"\nInvestment events: {len(strategy.investments)}")
    print(f"Deployment events: {len(strategy.deployment_events)}")
    
    if strategy.deployment_events:
        dep_df = pd.DataFrame(strategy.deployment_events)
        print(f"\nFirst 10 deployment events:")
        print(dep_df.head(10))
        
        # Show 2008 deployments
        print(f"\n2008 deployments:")
        dep_2008 = dep_df[dep_df['Date'].astype(str).str.startswith('2008')]
        print(dep_2008)
    
    final_close = df.iloc[-1]['Close']
    summary = strategy.get_summary(final_close)
    
    print(f"\nFinal Summary:")
    for k, v in summary.items():
        if isinstance(v, float):
            print(f"  {k}: {v:,.2f}")
        else:
            print(f"  {k}: {v}")
