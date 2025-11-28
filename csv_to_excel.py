import pandas as pd
import argparse
import os
import sys

def convert_csv_to_excel(csv_file, excel_file):
    """
    Converts a CSV file to an Excel file.

    Args:
        csv_file (str): Path to the input CSV file.
        excel_file (str): Path to the output Excel file.
    """
    if not os.path.exists(csv_file):
        print(f"Error: The file '{csv_file}' does not exist.")
        sys.exit(1)

    try:
        print(f"Reading CSV file: {csv_file}...")
        df = pd.read_csv(csv_file)
        
        print(f"Writing to Excel file: {excel_file}...")
        # using openpyxl as engine is standard for xlsx
        df.to_excel(excel_file, index=False, engine='openpyxl')
        
        print("Conversion successful!")
        
    except Exception as e:
        print(f"An error occurred during conversion: {e}")
        sys.exit(1)

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Convert a CSV file to an Excel file.")
    parser.add_argument("csv_file", help="Path to the input CSV file")
    parser.add_argument("excel_file", help="Path to the output Excel file")

    args = parser.parse_args()

    convert_csv_to_excel(args.csv_file, args.excel_file)
