import os
import pandas as pd
from bs4 import BeautifulSoup
from datetime import datetime
import re

# Use this variable to select the report language: 'en' for English, 'fr' for French.
REPORT_LANGUAGE = 'fr' 

def get_deal_table_header(lang):
    """Returns the correct header string for the 'Deals' table based on language."""
    if lang == 'fr':
        return 'Transactions'
    else: # Default to English
        return 'Deals'

def parse_mt5_report(file_path, lang):
    """
    Parses a single MT5 HTML report and extracts trade data.
    Returns a list of dictionaries, where each dictionary represents a trade.
    """
    trades = []
    symbol_name = os.path.basename(file_path).split('_')[0]
    deal_header = get_deal_table_header(lang)

    with open(file_path, 'r', encoding='utf-16') as f:
        soup = BeautifulSoup(f, 'html.parser')

    # Find the row containing the "Transactions" header
    header_row = soup.find('div', string=lambda text: text and deal_header in text)
    
    if not header_row:
        print(f"Warning: No '{deal_header}' section found in {file_path}")
        return trades

    # Navigate up to the parent row (<tr>) and then to the table's parent (the main table)
    deal_section_start = header_row.find_parent('tr').find_next_sibling('tr')
    
    # Column index mapping is still the same as before
    if lang == 'fr':
        time_idx, direction_idx, volume_idx, price_idx, commission_idx, profit_idx = 0, 4, 5, 6, 8, 10
    else: # English
        time_idx, direction_idx, volume_idx, price_idx, commission_idx, profit_idx = 0, 4, 5, 6, 8, 10
        
    current_row = deal_section_start.find_next_sibling('tr')
    while current_row:
        # Check if the row contains trade data (by looking at the number of columns)
        cols = [col.text.strip() for col in current_row.find_all('td')]
        if len(cols) > 5 and cols[time_idx] != '':
            # The row contains a trade entry
            try:
                trade = {
                    'time': datetime.strptime(cols[time_idx], '%Y.%m.%d %H:%M:%S'),
                    'type': 'Buy' if cols[direction_idx].lower().strip() == 'buy' or cols[direction_idx].lower().strip() == 'achat' else 'Sell',
                    'symbol': symbol_name,
                    'volume': float(cols[volume_idx].replace(',', '.')), 
                    'price': float(cols[price_idx].replace(',', '.')),
                    'commission': float(cols[commission_idx].replace(',', '.') if cols[commission_idx] else 0.0),
                    'profit': float(re.sub(r'[^\d.-]', '', cols[profit_idx].replace(',', '.'))) if cols[profit_idx] else 0.0,
                }
                trades.append(trade)
            except (ValueError, IndexError) as e:
                # Skip rows that don't have the expected data format, such as the "balance" row
                pass
        
        # Move to the next sibling row
        current_row = current_row.find_next_sibling('tr')
        
    return trades

def consolidate_reports(report_dir, output_file='consolidated_trades.csv', lang='en'):
    """
    Consolidates trade data from all MT5 HTML reports in a directory into a single CSV.
    """
    all_trades = []
    report_files = [f for f in os.listdir(report_dir) if f.endswith('.htm') or f.endswith('.html')]

    if not report_files:
        print(f"No HTML reports found in {report_dir}")
        return

    print(f"Found {len(report_files)} reports. Consolidating...")

    for file_name in report_files:
        file_path = os.path.join(report_dir, file_name)
        trades = parse_mt5_report(file_path, lang)
        all_trades.extend(trades)
        print(f"  - Parsed {len(trades)} trades from {file_name}")

    if not all_trades:
        print("No trades were extracted from any reports.")
        return

    df = pd.DataFrame(all_trades)
    df.sort_values(by='time', inplace=True)
    df.to_csv(output_file, index=False)
    print(f"\nConsolidation complete! Saved {len(df)} total trades to {output_file}")

if __name__ == "__main__":
    # Example usage:
    # Set the path to your reports and the language.
    report_directory = 'strategiesBacktest' 
    consolidate_reports(report_directory, lang=REPORT_LANGUAGE)