import pandas as pd
import numpy as np
from typing import Dict, List, Tuple


class PureSIPStrategy:
    """
    Strategy A: 100% SIP into Nifty 50 on 1st of every month.
    """
    
    def __init__(self, sip_amount: float = 10000):
        self.sip_amount = sip_amount
        self.total_invested = 0
        self.total_units = 0
        self.investments = []
    
    def run(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Run the pure SIP strategy on the given dataframe.
        
        Args:
            df: DataFrame with 'Date' and 'Close' columns
            
        Returns:
            DataFrame with investment records
        """
        first_days = self._get_first_trading_days(df)
        
        results = []
        
        for _, row in first_days.iterrows():
            date = row['Date']
            close_price = row['Close']
            
            units_bought = self.sip_amount / close_price
            self.total_units += units_bought
            self.total_invested += self.sip_amount
            
            results.append({
                'Date': date,
                'NiftyClose': close_price,
                'SIPAmount': self.sip_amount,
                'UnitsBought': units_bought,
                'TotalUnits': self.total_units,
                'TotalInvested': self.total_invested,
                'PortfolioValue': self.total_units * close_price
            })
        
        return pd.DataFrame(results)
    
    def _get_first_trading_days(self, df: pd.DataFrame) -> pd.DataFrame:
        """Get the first trading day of each month."""
        df = df.copy()
        df['YearMonth'] = df['Date'].dt.to_period('M')
        first_days = df.groupby('YearMonth').first().reset_index()
        return first_days
    
    def get_final_value(self, final_close_price: float) -> float:
        """Get the final portfolio value at given closing price."""
        return self.total_units * final_close_price
    
    def get_summary(self, final_close_price: float) -> Dict:
        """Get summary statistics."""
        final_value = self.get_final_value(final_close_price)
        absolute_returns = final_value - self.total_invested
        returns_pct = (absolute_returns / self.total_invested) * 100
        
        return {
            'Strategy': 'Pure SIP (100% Nifty 50)',
            'TotalInvested': self.total_invested,
            'TotalUnits': self.total_units,
            'FinalValue': final_value,
            'AbsoluteReturns': absolute_returns,
            'ReturnsPct': returns_pct
        }


if __name__ == '__main__':
    from data_loader import download_nifty50_data
    
    print("Testing Pure SIP Strategy...")
    df = download_nifty50_data()
    
    strategy = PureSIPStrategy(sip_amount=10000)
    results = strategy.run(df)
    
    print(f"\nFirst 5 investments:")
    print(results.head())
    
    print(f"\nLast 5 investments:")
    print(results.tail())
    
    final_close = df.iloc[-1]['Close']
    summary = strategy.get_summary(final_close)
    
    print(f"\nFinal Summary:")
    for k, v in summary.items():
        print(f"  {k}: {v:,.2f}")
