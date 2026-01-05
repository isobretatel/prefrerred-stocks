#!/usr/bin/env python3
"""
Preferred Stocks Selector - Filter stocks by yield to call >= 9%
"""

import csv
from dataclasses import dataclass
from typing import List, Optional
import sys
try:
    import yfinance as yf
    YFINANCE_AVAILABLE = True
except ImportError:
    YFINANCE_AVAILABLE = False


@dataclass
class PreferredStock:
    """Data class representing a preferred stock"""
    symbol: str
    name: str
    current_price: float
    call_price: float
    dividend_rate: float  # Annual dividend per share
    years_to_call: Optional[float] = None  # Years until callable
    yield_to_call: Optional[float] = None

    def calculate_yield_to_call(self) -> Optional[float]:
        """
        Calculate the yield to call for the preferred stock.

        Yield to call = (Annual Dividend / Current Price) * 100
        This is a simplified calculation. In reality, YTC considers:
        - Time value of money
        - Call premium
        - Time to call
        """
        if self.current_price <= 0:
            return None

        # Annual dividend yield
        dividend_yield = (self.dividend_rate / self.current_price) * 100

        # For simplicity, we'll use the current dividend yield as YTC
        # In a more sophisticated implementation, you'd calculate the IRR
        # considering the call price and time to call
        self.yield_to_call = dividend_yield
        return self.yield_to_call


def load_stocks_from_csv(filename: str) -> List[PreferredStock]:
    """Load preferred stocks data from CSV file"""
    stocks = []

    try:
        with open(filename, 'r', newline='', encoding='utf-8') as csvfile:
            reader = csv.DictReader(csvfile)

            for row in reader:
                try:
                    stock = PreferredStock(
                        symbol=row.get('symbol', '').strip(),
                        name=row.get('name', '').strip(),
                        current_price=float(row.get('current_price', 0)),
                        call_price=float(row.get('call_price', 0)),
                        dividend_rate=float(row.get('dividend_rate', 0)),
                        years_to_call=float(row.get('years_to_call', 0)) if row.get('years_to_call') else None
                    )
                    stocks.append(stock)
                except (ValueError, KeyError) as e:
                    print(f"Warning: Skipping invalid row: {e}")
                    continue

    except FileNotFoundError:
        print(f"Error: File '{filename}' not found.")
        return []
    except Exception as e:
        print(f"Error reading CSV file: {e}")
        return []

    return stocks


def download_preferred_stocks(symbols: List[str] = None) -> List[PreferredStock]:
    """
    Download real preferred stocks data from Yahoo Finance.

    Args:
        symbols: List of preferred stock symbols. If None, uses a default list of popular preferred stocks.

    Returns:
        List of PreferredStock objects with downloaded data
    """
    if not YFINANCE_AVAILABLE:
        print("Error: yfinance library not available. Install with: pip install yfinance")
        return []

    # Default list of popular preferred stocks if none provided
    # Note: Preferred stock symbols vary by exchange and may require different suffixes
    if symbols is None:
        # Try multiple formats for each company
        base_symbols = [
            "NLY", "TWO", "NRZ", "AGNC", "STAR", "PSEC", "TSLX", "SCM", "TCPC", "HRZN", "MAIN", "OXSQ"
        ]
        symbols = []
        # Try different preferred stock suffixes
        suffixes = ["", ".PR", "-A", "-B", "-C", "_pa", "_pb", "_pc", ".A", ".B", ".C"]
        for base in base_symbols:
            for suffix in suffixes:
                symbols.append(f"{base}{suffix}")

    stocks = []
    print(f"Downloading data for {len(symbols)} preferred stocks...")

    # Download data in batches to avoid rate limits
    batch_size = 10
    for i in range(0, len(symbols), batch_size):
        batch_symbols = symbols[i:i + batch_size]
        print(f"Processing batch {i//batch_size + 1}/{(len(symbols) + batch_size - 1)//batch_size}...")

        try:
            # Download data for this batch
            tickers = yf.Tickers(" ".join(batch_symbols))
            for symbol in batch_symbols:
                try:
                    ticker = tickers.tickers.get(symbol)
                    if ticker is None:
                        print(f"Warning: Could not find data for {symbol}")
                        continue

                    # Get basic info
                    info = ticker.info

                    # Get current price
                    current_price = info.get('currentPrice') or info.get('regularMarketPrice')
                    if current_price is None:
                        print(f"Warning: No price data for {symbol}")
                        continue

                    # Get dividend rate (annual)
                    dividend_rate = info.get('dividendRate', 0)

                    # Get company name
                    name = info.get('shortName', info.get('longName', symbol))

                    # For preferred stocks, call price is typically par value ($25)
                    # This is a simplification - real call prices vary
                    call_price = 25.00

                    # Years to call - this would need more sophisticated analysis
                    # For now, we'll set it to None and note it in the calculation
                    years_to_call = None

                    stock = PreferredStock(
                        symbol=symbol,
                        name=name,
                        current_price=float(current_price),
                        call_price=call_price,
                        dividend_rate=float(dividend_rate),
                        years_to_call=years_to_call
                    )

                    stocks.append(stock)
                    print(f"Downloaded {symbol}: ${current_price:.2f}")

                except Exception as e:
                    print(f"Warning: Error processing {symbol}: {e}")
                    continue

        except Exception as e:
            print(f"Error downloading batch: {e}")
            continue

    print(f"Successfully downloaded data for {len(stocks)} preferred stocks.")
    return stocks


def filter_high_yield_stocks(stocks: List[PreferredStock], min_yield: float = 9.0) -> List[PreferredStock]:
    """Filter stocks with yield to call >= min_yield"""
    filtered_stocks = []

    for stock in stocks:
        yield_to_call = stock.calculate_yield_to_call()
        if yield_to_call is not None and yield_to_call >= min_yield:
            filtered_stocks.append(stock)

    return filtered_stocks


def filter_below_par_stocks(stocks: List[PreferredStock]) -> List[PreferredStock]:
    """Filter stocks trading below par value ($25.00)"""
    return [stock for stock in stocks if stock.current_price < stock.call_price]


def display_stocks(stocks: List[PreferredStock], title: str = "Preferred Stocks"):
    """Display stock information in a formatted table"""
    if not stocks:
        print(f"\n{title}: No stocks found.")
        return

    print(f"\n{title} ({len(stocks)} stocks):")
    print("-" * 80)
    print(f"{'Symbol':<10} {'Name':<30} {'Price':<8} {'Call':<8} {'Div Rate':<10} {'YTC':<8}")
    print("-" * 80)

    for stock in stocks:
        yield_str = f"{stock.yield_to_call:.2f}%" if stock.yield_to_call else "N/A"
        print(f"{stock.symbol:<10} {stock.name:<30} ${stock.current_price:<7.2f} ${stock.call_price:<7.2f} ${stock.dividend_rate:<9.2f} {yield_str:<8}")


def main():
    """Main function to run the preferred stocks selector"""
    print("Preferred Stocks Selector - Yield to Call >= 9%")
    print("=" * 50)

    # Check command line arguments
    if len(sys.argv) < 2:
        print("Usage:")
        print("  python preferred_stocks_selector.py <filename.csv>    # Load from CSV file")
        print("  python preferred_stocks_selector.py --download       # Download real-time data")
        print("  python preferred_stocks_selector.py --download SYMBOL1 SYMBOL2 ... # Download specific stocks")
        sys.exit(1)

    stocks = []

    if sys.argv[1] == "--download":
        # Download real-time data
        if len(sys.argv) > 2:
            # Download specific symbols
            symbols = sys.argv[2:]
        else:
            # Download default list
            symbols = None

        stocks = download_preferred_stocks(symbols)

        if not stocks:
            print("Error: Failed to download preferred stock data.")
            print("Make sure yfinance is installed: pip install yfinance")
            sys.exit(1)

    else:
        # Load from CSV file
        csv_file = sys.argv[1]
        stocks = load_stocks_from_csv(csv_file)

        if not stocks:
            print(f"Error: No valid stock data found in '{csv_file}'.")
            print("Please check your CSV file format and try again.")
            sys.exit(1)

    # Display all stocks
    display_stocks(stocks, "All Preferred Stocks")

    # Filter for high yield stocks
    high_yield_stocks = filter_high_yield_stocks(stocks, 9.0)

    # Filter for below par stocks
    below_par_stocks = filter_below_par_stocks(stocks)

    # Filter for both high yield AND below par
    high_yield_below_par = [stock for stock in high_yield_stocks if stock.current_price < stock.call_price]

    # Display filtered results
    display_stocks(high_yield_stocks, "Preferred Stocks with Yield to Call >= 9%")
    display_stocks(high_yield_below_par, "High Yield (>= 9%) AND Below Par Stocks")

    # Summary
    total_stocks = len(stocks)
    qualifying_stocks = len(high_yield_stocks)
    below_par_count = len(below_par_stocks)
    high_yield_below_par_count = len(high_yield_below_par)

    print(f"\nSummary:")
    print(f"Total stocks analyzed: {total_stocks}")
    print(f"Stocks with YTC >= 9%: {qualifying_stocks}")
    print(f"Stocks trading below par: {below_par_count}")
    print(f"Stocks with YTC >= 9% AND below par: {high_yield_below_par_count}")
    print(f"Percentage qualifying (YTC >= 9%): {(qualifying_stocks / total_stocks * 100) if total_stocks > 0 else 0:.1f}%")
    print(f"Percentage below par: {(below_par_count / total_stocks * 100) if total_stocks > 0 else 0:.1f}%")

    if high_yield_below_par:
        # Find the highest yield stock among below-par stocks
        highest_yield = max(high_yield_below_par, key=lambda x: x.yield_to_call or 0)
        print(f"Highest YTC (below par): {highest_yield.symbol} at {highest_yield.yield_to_call:.2f}%")


if __name__ == "__main__":
    main()
