"""
Test script to download NSE option chain data for Adani Power
"""
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from nsepy import get_option_chain
from nsepy.derivatives import get_expiry_date

# Stock symbol
symbol = 'ADANIPOWER'

# Get current date and expiry dates
today = datetime.now().date()
print(f"Today's date: {today}")

# Get next 3 expiry dates for the stock
try:
    # Get expiries for the next few months
    expiries = []
    for year in [2025, 2026]:
        for month in range(1, 13):
            try:
                expiry = get_expiry_date(year=year, month=month)
                if expiry >= today:
                    expiries.append(expiry)
                if len(expiries) >= 5:
                    break
            except:
                pass
        if len(expiries) >= 5:
            break

    print(f"\nAvailable expiry dates:")
    for i, exp in enumerate(expiries[:5]):
        days_to_expiry = (exp - today).days
        print(f"  {i+1}. {exp} ({days_to_expiry} days)")

    # Try to get option chain for the nearest expiry
    if expiries:
        nearest_expiry = expiries[0]
        print(f"\nAttempting to download option chain for expiry: {nearest_expiry}")

        option_chain = get_option_chain(symbol, nearest_expiry)

        if option_chain is not None and not option_chain.empty:
            print(f"\nOption chain data successfully downloaded!")
            print(f"Shape: {option_chain.shape}")
            print(f"\nColumns: {list(option_chain.columns)}")
            print(f"\nFirst few rows:")
            print(option_chain.head(10))

            # Show available strikes
            if 'Strike Price' in option_chain.columns:
                strikes = sorted(option_chain['Strike Price'].unique())
                print(f"\nAvailable strikes: {strikes}")
        else:
            print("Option chain data is empty")

except Exception as e:
    print(f"Error downloading option chain: {e}")
    print(f"Error type: {type(e).__name__}")
    import traceback
    traceback.print_exc()

print("\nTest completed")
