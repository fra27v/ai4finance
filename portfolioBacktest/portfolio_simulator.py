import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns

def calculate_portfolio_metrics(df):
    """
    Calculates key portfolio-level metrics.
    """
    total_profit = df['profit'].sum()
    
    # Calculate drawdown
    df['equity_curve'] = df['profit'].cumsum()
    peak_equity = df['equity_curve'].cummax()
    drawdown = peak_equity - df['equity_curve']
    max_drawdown = drawdown.max()
    
    # Calculate profit factor
    gross_profit = df[df['profit'] > 0]['profit'].sum()
    gross_loss = abs(df[df['profit'] < 0]['profit'].sum())
    profit_factor = gross_profit / gross_loss if gross_loss != 0 else np.inf
    
    return total_profit, max_drawdown, profit_factor, df['equity_curve']

def analyze_diversification(df):
    """
    Analyzes the correlation of daily returns between instruments.
    """
    # Resample to daily returns
    df['daily_return'] = df.groupby('symbol')['profit'].transform(lambda x: x.cumsum())
    daily_df = df.set_index('time').groupby(['symbol', pd.Grouper(freq='D')])['daily_return'].last().unstack(level=0).diff().fillna(0)
    
    # Calculate correlation matrix
    correlation_matrix = daily_df.corr()
    
    return correlation_matrix

def run_portfolio_backtest(consolidated_file='consolidated_trades.csv'):
    """
    Reads consolidated data, simulates portfolio performance, and plots results.
    """
    try:
        df = pd.read_csv(consolidated_file, parse_dates=['time'])
    except FileNotFoundError:
        print(f"Error: The file '{consolidated_file}' was not found. Please run consolidate_reports.py first.")
        return

    print("\nStarting portfolio simulation...")
    
    # --- Performance Metrics ---
    total_profit, max_drawdown, profit_factor, equity_curve = calculate_portfolio_metrics(df)
    
    print("\n--- Portfolio Performance Summary ---")
    print(f"Total Profit: ${total_profit:.2f}")
    print(f"Maximum Portfolio Drawdown: ${max_drawdown:.2f}")
    print(f"Profit Factor: {profit_factor:.2f}")

    # --- Equity Curve Plot ---
    plt.style.use('ggplot')
    plt.figure(figsize=(12, 6))
    equity_curve.plot(title='Portfolio Equity Curve')
    plt.xlabel('Date')
    plt.ylabel('Equity ($)')
    plt.grid(True)
    plt.show()

    # --- Diversification Analysis ---
    if df['symbol'].nunique() > 1:
        print("\n--- Diversification Analysis ---")
        correlation_matrix = analyze_diversification(df)
        print("Daily Returns Correlation Matrix:")
        print(correlation_matrix.round(2))
        
        plt.figure(figsize=(10, 8))
        sns.heatmap(correlation_matrix, annot=True, cmap='coolwarm', fmt=".2f")
        plt.title('Correlation of Daily Returns Between Instruments')
        plt.show()
    else:
        print("\nNote: Only one instrument found. Diversification analysis skipped.")

if __name__ == "__main__":
    # Example usage:
    run_portfolio_backtest()