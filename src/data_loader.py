import yfinance as yf
import pandas as pd
from datetime import datetime
import os


def download_nifty50_data(start_date='1991-01-01', end_date=None):
    """
    Download Nifty 50 historical data using yfinance.
    Note: Yahoo Finance typically has data from 2007 onwards for Nifty 50.
    """
    if end_date is None:
        end_date = datetime.now().strftime('%Y-%m-%d')
    
    nifty = yf.Ticker('^NSEI')
    df = nifty.history(start=start_date, end=end_date)
    
    df.index = pd.to_datetime(df.index)
    df.index = df.index.tz_localize(None)
    
    df = df.reset_index()
    df.columns = ['Date', 'Open', 'High', 'Low', 'Close', 'Volume', 'Dividends', 'Stock Splits']
    
    df = df[['Date', 'Open', 'High', 'Low', 'Close', 'Volume']]
    
    return df


def load_nifty50_from_csv(filepath):
    """Load Nifty 50 data from a CSV file."""
    df = pd.read_csv(filepath, parse_dates=['Date'])
    df = df.sort_values('Date').reset_index(drop=True)
    return df


def get_first_trading_day_of_month(df, year, month):
    """Get the first trading day of a given month."""
    month_start = pd.Timestamp(year=year, month=month, day=1)
    month_data = df[(df['Date'].dt.year == year) & (df['Date'].dt.month == month)]
    if len(month_data) == 0:
        return None
    return month_data.iloc[0]


def get_1st_trading_days(df):
    """Get all first trading days of each month in the dataset."""
    df = df.copy()
    df['YearMonth'] = df['Date'].dt.to_period('M')
    
    first_days = df.groupby('YearMonth').first().reset_index()
    first_days['Date'] = first_days['Date']
    
    return first_days[['Date', 'Open', 'High', 'Low', 'Close', 'Volume']]


def calculate_ath(df):
    """Calculate All-Time High for each day."""
    df = df.copy()
    df['ATH'] = df['Close'].cummax()
    return df


def calculate_drop_from_ath(df):
    """Calculate the percentage drop from ATH for each day."""
    df = df.copy()
    df = calculate_ath(df)
    df['DropFromATH'] = ((df['ATH'] - df['Close']) / df['ATH']) * 100
    return df


if __name__ == '__main__':
    print("Downloading Nifty 50 data...")
    df = download_nifty50_data()
    print(f"Downloaded {len(df)} rows")
    print(f"Date range: {df['Date'].min()} to {df['Date'].max()}")
    
    output_path = os.path.join(os.path.dirname(__file__), '..', 'data', 'nifty50_daily.csv')
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    df.to_csv(output_path, index=False)
    print(f"Saved to {output_path}")
