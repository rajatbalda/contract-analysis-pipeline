"""
View contract database contents
"""

import sys
import os
import pandas as pd
from datetime import datetime

# Add src to path for imports
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from src.utils.contract_database import ContractDatabase


def view_database():
    """View contract database contents"""
    print("Contract Database Viewer")
    print("=" * 50)
    
    # Initialize database
    db = ContractDatabase()
    
    # Get database statistics
    stats = db.get_database_stats()
    print(f"Database Statistics:")
    print(f"- Total Contracts: {stats.get('total_contracts', 0)}")
    print(f"- Total Parameters: {stats.get('total_parameters', 0)}")
    print(f"- Database Size: {stats.get('database_size_mb', 0):.2f} MB")
    print(f"- Average Confidence: {stats.get('average_confidence', 0):.2f}")
    
    if stats.get('contract_types'):
        print(f"\nContract Types:")
        for contract_type, count in stats['contract_types'].items():
            print(f"  - {contract_type}: {count}")
    
    if stats.get('status_distribution'):
        print(f"\nStatus Distribution:")
        for status, count in stats['status_distribution'].items():
            print(f"  - {status}: {count}")
    
    # Get all contracts
    contracts = db.get_all_contracts()
    
    if contracts:
        print(f"\nAll Contracts in Database:")
        print("-" * 50)
        
        for i, contract in enumerate(contracts, 1):
            print(f"\n{i}. Contract ID: {contract.get('contract_id', 'N/A')}")
            print(f"   File: {contract.get('file_name', 'N/A')}")
            print(f"   Type: {contract.get('contract_type', 'N/A')}")
            print(f"   Name: {contract.get('contract_name', 'N/A')}")
            print(f"   Party 1: {contract.get('contract_party_1', 'N/A')}")
            print(f"   Party 2: {contract.get('contract_party_2', 'N/A')}")
            print(f"   Start Date: {contract.get('start_date', 'N/A')}")
            print(f"   End Date: {contract.get('end_date', 'N/A')}")
            print(f"   Duration: {contract.get('duration_months', 'N/A')} months")
            print(f"   Contract Number: {contract.get('contract_number', 'N/A')}")
            print(f"   Potential Revenue: {contract.get('potential_revenue', 'N/A')}")
            print(f"   Confidence: {contract.get('ai_confidence_score', 0):.2f}")
            print(f"   Status: {contract.get('status', 'N/A')}")
            print(f"   Extraction Date: {contract.get('extract_date', 'N/A')}")
    else:
        print("\nNo contracts found in database.")


def view_contract_details(contract_id: str):
    """View detailed information for a specific contract"""
    print(f"Contract Details: {contract_id}")
    print("=" * 50)
    
    # Initialize database
    db = ContractDatabase()
    
    # Get contract
    contract = db.get_contract(contract_id)
    
    if contract:
        print(f"Contract ID: {contract.get('contract_id', 'N/A')}")
        print(f"File Name: {contract.get('file_name', 'N/A')}")
        print(f"File Path: {contract.get('file_path', 'N/A')}")
        print(f"Contract Type: {contract.get('contract_type', 'N/A')}")
        print(f"Contracting Parties: {contract.get('contracting_parties', 'N/A')}")
        print(f"Effective Date: {contract.get('effective_date', 'N/A')}")
        print(f"Termination Date: {contract.get('termination_date', 'N/A')}")
        print(f"Contract Value: {contract.get('contract_value_amount', 'N/A')} {contract.get('contract_value_currency', '')}")
        print(f"Payment Terms: {contract.get('payment_terms', 'N/A')}")
        print(f"Key Obligations: {contract.get('key_obligations', 'N/A')}")
        print(f"Termination Clauses: {contract.get('termination_clauses', 'N/A')}")
        print(f"Liability Limits: {contract.get('liability_limits', 'N/A')}")
        print(f"Governing Law: {contract.get('governing_law', 'N/A')}")
        print(f"AI Confidence Score: {contract.get('ai_confidence_score', 0):.2f}")
        print(f"Status: {contract.get('status', 'N/A')}")
        print(f"Extraction Date: {contract.get('extraction_date', 'N/A')}")
        print(f"Notes: {contract.get('notes', 'N/A')}")
    else:
        print(f"Contract {contract_id} not found in database.")


def search_contracts(search_term: str):
    """Search contracts by term"""
    print(f"Searching contracts for: {search_term}")
    print("=" * 50)
    
    # Initialize database
    db = ContractDatabase()
    
    # Search contracts
    results = db.search_contracts({"contract_type": search_term})
    
    if results:
        print(f"Found {len(results)} contracts:")
        for i, contract in enumerate(results, 1):
            print(f"\n{i}. {contract.get('contract_id', 'N/A')} - {contract.get('contract_type', 'N/A')}")
    else:
        print("No contracts found matching search criteria.")


def export_to_csv():
    """Export database to CSV files"""
    print("Exporting database to CSV files...")
    
    try:
        # Read Excel file
        contracts_df = pd.read_excel("contract_database.xlsx", sheet_name="Contracts")
        parameters_df = pd.read_excel("contract_database.xlsx", sheet_name="Parameters")
        
        # Export to CSV
        contracts_df.to_csv("contracts_export.csv", index=False)
        parameters_df.to_csv("parameters_export.csv", index=False)
        
        print("✅ Exported to:")
        print("  - contracts_export.csv")
        print("  - parameters_export.csv")
        
    except Exception as e:
        print(f"❌ Export failed: {str(e)}")


def main():
    """Main function"""
    if len(sys.argv) > 1:
        command = sys.argv[1]
        
        if command == "view":
            view_database()
        elif command == "details" and len(sys.argv) > 2:
            contract_id = sys.argv[2]
            view_contract_details(contract_id)
        elif command == "search" and len(sys.argv) > 2:
            search_term = sys.argv[2]
            search_contracts(search_term)
        elif command == "export":
            export_to_csv()
        else:
            print("Usage:")
            print("  python view_database.py view")
            print("  python view_database.py details <contract_id>")
            print("  python view_database.py search <search_term>")
            print("  python view_database.py export")
    else:
        view_database()


if __name__ == "__main__":
    main()
