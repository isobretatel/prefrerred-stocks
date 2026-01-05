# Preferred Stocks Selector

A Python script to filter high-yield dividend stocks (including preferred-like securities) based on dividend yield. This includes traditional preferred stocks, REITs, BDCs, and other high-yield investments.

## Features

- Load preferred stock data from CSV files
- Calculate yield to call for each stock
- Filter stocks with yield to call >= 9% (or custom threshold)
- Display results in a formatted table
- Show summary statistics

## Usage

### Option 1: Download Real-Time Data

Download current high-yield dividend stock data from Yahoo Finance:

```bash
# Download default list of high-yield dividend stocks
python preferred_stocks_selector.py --download

# Download specific stocks (use company tickers)
python preferred_stocks_selector.py --download NLY TWO AGNC PSEC TSLX
```

### Option 2: Load from CSV File

Use your own preferred stock data:

```bash
python preferred_stocks_selector.py your_stocks.csv
```

## CSV File Format

The CSV file should have the following columns:

- `symbol`: Stock ticker symbol (e.g., "PFE.PR")
- `name`: Full company name (e.g., "Pfizer Inc. 4.75%")
- `current_price`: Current market price per share (e.g., 25.50)
- `call_price`: Call price per share (e.g., 25.00)
- `dividend_rate`: Annual dividend per share (e.g., 1.1875)
- `years_to_call`: Years until callable (optional, e.g., 5.5)

### Example CSV:

```csv
symbol,name,current_price,call_price,dividend_rate,years_to_call
PFE.PR,Pfizer Inc. 4.75%,25.50,25.00,1.1875,5.5
BAC.PR,Bank of America Corp 5.00%,26.75,25.00,1.3375,3.2
```

## Yield Calculation

For CSV data with call prices, the script calculates yield to call as:

```
Yield to Call = (Annual Dividend Rate / Current Price) * 100
```

For downloaded real-time data (common stocks), it calculates current dividend yield as:

```
Dividend Yield = (Annual Dividend Rate / Current Price) * 100
```

**Note**: This is a simplified calculation. For preferred stocks, true yield to call should account for:
- Time value of money
- Call premium
- Time remaining until call date
- Compounding effects

For more sophisticated analysis, consider using financial libraries like `numpy-financial`.

## Sample Output

### From CSV File

When run with `sample_preferred_stocks.csv`:

```
Preferred Stocks Selector - Yield to Call >= 9%
==================================================

All Preferred Stocks (30 stocks):
--------------------------------------------------------------------------------
Symbol     Name                          Price    Call     Div Rate  YTC
--------------------------------------------------------------------------------
PFE.PR     Pfizer Inc. 4.75%             $25.50   $25.00   $1.19      4.66%
...
TSLX.PR    TPG Specialty 9.75%           $14.25   $25.00   $1.40      9.85%

Preferred Stocks with Yield to Call >= 9% (9 stocks):
--------------------------------------------------------------------------------
...
TSLX.PR    TPG Specialty 9.75%           $14.25   $25.00   $1.40      9.85%

Summary:
Total stocks analyzed: 30
Stocks with YTC >= 9%: 9
Percentage qualifying: 30.0%
Highest YTC: TSLX.PR at 9.85%
```

### From Downloaded Data

When run with `--download`:

```
Preferred Stocks Selector - Yield to Call >= 9%
==================================================

All Preferred Stocks (5 stocks):
--------------------------------------------------------------------------------
Symbol     Name                           Price    Call     Div Rate   YTC
--------------------------------------------------------------------------------
NLY        Annaly Capital Management Inc. $22.90   $25.00   $2.80      12.23%
TWO        Two Harbors Investment Corp    $10.58   $25.00   $1.52      14.37%
AGNC       AGNC Investment Corp.          $10.93   $25.00   $1.44      13.17%
PSEC       Prospect Capital Corporation   $2.61    $25.00   $0.54      20.69%
TSLX       Sixth Street Specialty Lending, $21.66   $25.00   $1.84      8.50%

Preferred Stocks with Yield to Call >= 9% (4 stocks):
--------------------------------------------------------------------------------
NLY        Annaly Capital Management Inc. $22.90   $25.00   $2.80      12.23%
TWO        Two Harbors Investment Corp    $10.58   $25.00   $1.52      14.37%
AGNC       AGNC Investment Corp.          $10.93   $25.00   $1.44      13.17%
PSEC       Prospect Capital Corporation   $2.61    $25.00   $0.54      20.69%

Summary:
Total stocks analyzed: 5
Stocks with YTC >= 9%: 4
Percentage qualifying: 80.0%
Highest YTC: PSEC at 20.69%
```

## Requirements

- Python 3.6+
- For downloading real-time data: `pip install -r requirements.txt`
- Standard library only (for CSV loading)

## Customization

You can modify the minimum yield threshold by changing the `min_yield` parameter in the `filter_high_yield_stocks()` call within the `main()` function.

For more advanced yield to call calculations, consider implementing proper IRR calculations using the time to call and call premium.
