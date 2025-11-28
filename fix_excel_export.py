import pandas as pd
import os

def fix_excel_export():
    print("Starting Excel report generation...")
    
    # 1. Load Stock Data and Fix Timezone
    print("Loading stock data...")
    stock_data = pd.read_csv('adanipower_stock_data.csv')
    if 'Date' in stock_data.columns:
        stock_data['Date'] = pd.to_datetime(stock_data['Date'])
        # Remove timezone info
        stock_data['Date'] = stock_data['Date'].dt.tz_localize(None)
        print("Fixed timezone in stock data.")
    
    # 2. Load Summary Stats
    print("Loading summary stats...")
    summary_stats = pd.read_excel('summary_statistics.xlsx', sheet_name='Sheet1')
    
    # 3. Load Option Pricing Data
    print("Loading option pricing data...")
    option_pricing_df = pd.read_excel('option_pricing_table.xlsx', sheet_name='Summary')
    detailed_pricing_df = pd.read_excel('option_pricing_table.xlsx', sheet_name='Detailed')
    
    # 4. Load Greeks Comparison
    print("Loading Greeks comparison...")
    comparison_df = pd.read_excel('greeks_and_iv.xlsx', sheet_name='Greeks_Comparison')
    
    # 5. Load Portfolio and Hedging Data
    print("Loading portfolio and hedging data...")
    portfolio_df = pd.read_excel('portfolio_hedging.xlsx', sheet_name='Portfolio_Composition')
    hedge_summary = pd.read_excel('portfolio_hedging.xlsx', sheet_name='Hedge_Summary')
    pnl_df = pd.read_excel('portfolio_hedging.xlsx', sheet_name='PnL_Simulation')
    
    # 6. Load VaR Comparison
    print("Loading VaR comparison...")
    var_comparison = pd.read_excel('var_analysis.xlsx', sheet_name='VaR_Comparison')
    
    # 7. Write Consolidated Report
    output_file = 'FRAM_Complete_Report.xlsx'
    print(f"Writing to {output_file}...")
    
    with pd.ExcelWriter(output_file, engine='openpyxl') as writer:
        # Part A
        stock_data.to_excel(writer, sheet_name='A_Stock_Data', index=False)
        summary_stats.to_excel(writer, sheet_name='A_Summary_Stats', index=False)
        
        # Part B
        option_pricing_df.to_excel(writer, sheet_name='B_Option_Prices', index=False)
        detailed_pricing_df.to_excel(writer, sheet_name='B_Detailed_Pricing', index=False)
        
        # Part C
        comparison_df.to_excel(writer, sheet_name='C_Greeks_Comparison', index=False)
        
        # Part D
        portfolio_df.to_excel(writer, sheet_name='D_Portfolio', index=False)
        hedge_summary.to_excel(writer, sheet_name='D_Hedge_Summary', index=False)
        pnl_df.to_excel(writer, sheet_name='D_PnL_Simulation', index=False)
        
        # Part E
        var_comparison.to_excel(writer, sheet_name='E_VaR_Comparison', index=False)
        
    print(f"✅ Complete report saved to '{output_file}'")

if __name__ == "__main__":
    try:
        fix_excel_export()
    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()
