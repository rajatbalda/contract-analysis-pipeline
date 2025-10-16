"""
Export contract database to CSV files
"""

import pandas as pd
import os

def export_database():
    """Export database to CSV files"""
    print("Exporting database to CSV files...")
    
    try:
        # Read Excel file
        contracts_df = pd.read_excel("contract_database.xlsx", sheet_name="Contracts")
        parameters_df = pd.read_excel("contract_database.xlsx", sheet_name="Parameters")
        
        # Export to CSV
        contracts_df.to_csv("contracts_export.csv", index=False)
        parameters_df.to_csv("parameters_export.csv", index=False)
        
        print("[SUCCESS] Exported to:")
        print("  - contracts_export.csv")
        print("  - parameters_export.csv")
        
        # Show summary
        print(f"\nSummary:")
        print(f"- Contracts: {len(contracts_df)}")
        print(f"- Parameters: {len(parameters_df)}")
        
    except Exception as e:
        print(f"[ERROR] Export failed: {str(e)}")

if __name__ == "__main__":
    export_database()
