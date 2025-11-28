"""
Download real NSE option chain data for Adani Power using NSE India website API
"""
import requests
import pandas as pd
import json
from datetime import datetime
import time

def get_nse_option_chain(symbol):
    """
    Download option chain data from NSE India website

    Parameters:
    symbol (str): Stock symbol (e.g., 'ADANIPOWER')

    Returns:
    dict: Option chain data
    """
    # NSE API URL for option chain
    url = f'https://www.nseindia.com/api/option-chain-equities?symbol={symbol}'

    # Headers to mimic browser request (NSE requires these)
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
        'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
        'Accept-Language': 'en-US,en;q=0.5',
        'Accept-Encoding': 'gzip, deflate',
        'Connection': 'keep-alive',
        'Upgrade-Insecure-Requests': '1'
    }

    # Create session to get cookies first
    session = requests.Session()

    # First, visit the NSE homepage to get cookies
    base_url = 'https://www.nseindia.com'
    try:
        print("Step 1: Getting NSE cookies...")
        session.get(base_url, headers=headers, timeout=10)
        time.sleep(1)  # Small delay

        # Now fetch the option chain data
        print(f"Step 2: Fetching option chain for {symbol}...")
        response = session.get(url, headers=headers, timeout=10)

        if response.status_code == 200:
            print(f"[DEBUG] Response text length: {len(response.text)}")
            print(f"[DEBUG] Response first 500 chars: {response.text[:500]}")

            try:
                data = response.json()
                print("[SUCCESS] Option chain data downloaded successfully!")
                print(f"[DEBUG] Data has {len(data)} keys")
                if isinstance(data, dict) and len(data) > 0:
                    print(f"[DEBUG] Keys: {list(data.keys())}")
                return data
            except json.JSONDecodeError as e:
                print(f"[ERROR] JSON decode error: {e}")
                return None
        else:
            print(f"Error: Status code {response.status_code}")
            print(f"Response: {response.text[:500]}")
            return None

    except Exception as e:
        print(f"Error downloading option chain: {e}")
        import traceback
        traceback.print_exc()
        return None

def parse_option_chain(data):
    """
    Parse NSE option chain JSON data into a clean DataFrame

    Parameters:
    data (dict): Raw option chain data from NSE

    Returns:
    pd.DataFrame: Parsed option chain with call and put data
    """
    if not data or 'records' not in data:
        print("No valid data to parse")
        return None

    records = data['records']['data']

    options_data = []

    for record in records:
        try:
            strike = record['strikePrice']
            expiry = record['expiryDate']

            # Parse call options
            if 'CE' in record:
                call = record['CE']
                options_data.append({
                    'Strike': strike,
                    'Expiry': expiry,
                    'Type': 'Call',
                    'Last_Price': call.get('lastPrice', None),
                    'Bid_Price': call.get('bidprice', None),
                    'Ask_Price': call.get('askPrice', None),
                    'Volume': call.get('totalTradedVolume', 0),
                    'Open_Interest': call.get('openInterest', 0),
                    'IV': call.get('impliedVolatility', None)
                })

            # Parse put options
            if 'PE' in record:
                put = record['PE']
                options_data.append({
                    'Strike': strike,
                    'Expiry': expiry,
                    'Type': 'Put',
                    'Last_Price': put.get('lastPrice', None),
                    'Bid_Price': put.get('bidprice', None),
                    'Ask_Price': put.get('askPrice', None),
                    'Volume': put.get('totalTradedVolume', 0),
                    'Open_Interest': put.get('openInterest', 0),
                    'IV': put.get('impliedVolatility', None)
                })
        except Exception as e:
            continue

    df = pd.DataFrame(options_data)

    # Convert expiry to datetime
    if not df.empty:
        df['Expiry'] = pd.to_datetime(df['Expiry'], format='%d-%b-%Y')

    return df

# Test the function
if __name__ == "__main__":
    print("="*60)
    print("NSE OPTION CHAIN DOWNLOADER - ADANI POWER")
    print("="*60)

    symbol = 'ADANIPOWER'

    # Download option chain
    data = get_nse_option_chain(symbol)

    print(f"\nReturned data: {data is not None}")
    print(f"Data type: {type(data)}")

    if data:
        print(f"\n[DEBUG] Inside if data block")
        print(f"Data keys: {list(data.keys())[:10]}")

        # Parse the data
        print("[DEBUG] Calling parse_option_chain...")
        df = parse_option_chain(data)
        print(f"[DEBUG] parse_option_chain returned: {df is not None if df is not None else 'None'}")

        if df is not None and not df.empty:
            print(f"\n[SUCCESS] Parsed {len(df)} option contracts")
            print(f"\nData shape: {df.shape}")
            print(f"\nColumns: {list(df.columns)}")

            # Show summary
            print(f"\nExpiry dates available:")
            expiries = sorted(df['Expiry'].unique())
            for i, exp in enumerate(expiries):
                count = len(df[df['Expiry'] == exp])
                days_to_expiry = (exp.date() - datetime.now().date()).days
                print(f"  {i+1}. {exp.date()} ({days_to_expiry} days) - {count} contracts")

            print(f"\nStrike prices available:")
            strikes = sorted(df['Strike'].unique())
            print(f"  Range: {min(strikes)} to {max(strikes)}")
            print(f"  Count: {len(strikes)} strikes")

            # Show sample data
            print(f"\nSample data (first 10 rows):")
            print(df.head(10).to_string())

            # Get underlying spot price
            if 'records' in data and 'underlyingValue' in data['records']:
                spot_price = data['records']['underlyingValue']
                print(f"\n[SUCCESS] Current spot price: Rs.{spot_price}")

            # Save to CSV
            output_file = 'nse_option_chain_adanipower.csv'
            df.to_csv(output_file, index=False)
            print(f"\n[SUCCESS] Data saved to: {output_file}")

            # Also save raw JSON
            with open('nse_option_chain_raw.json', 'w') as f:
                json.dump(data, f, indent=2)
            print(f"[SUCCESS] Raw data saved to: nse_option_chain_raw.json")

        else:
            print("Failed to parse option chain data")
    else:
        print("Failed to download option chain data")

    print("\n" + "="*60)
    print("Test completed")
    print("="*60)
