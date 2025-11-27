# Polymarket Positions Scraper

Streamlit web application for scraping betting positions from Polymarket profiles.

## Features

- 📊 Scrape positions from Polymarket profile pages
- 📥 Export data to Excel format
- 🎯 Extract: market URL, outcome (dist), average price, current price, and value
- 🔄 Handles dynamic React content using Playwright
- ✅ Robust error handling

## Installation

1. Install Python dependencies:
```bash
pip install -r requirements.txt
```

2. Install Playwright browsers:
```bash
playwright install chromium
```

## Usage

Run the Streamlit app:
```bash
streamlit run app.py
```

The app will open in your browser at `http://localhost:8501`

## Input

Enter a Polymarket profile URL with positions tab, for example:
```
https://polymarket.com/@FirstOrder?tab=positions
```

## Output

The scraper extracts:
- **market**: Absolute URL of the market event
- **dist**: Outcome label (Yes, No, Up, Down, etc.)
- **avg **: Average price paid (note trailing space)
- **Current**: Current price of the outcome
- **value**: Full value string with total value, PnL, and PnL%

## Requirements

- Python 3.8+
- Streamlit
- Playwright
- Pandas
- OpenPyXL


