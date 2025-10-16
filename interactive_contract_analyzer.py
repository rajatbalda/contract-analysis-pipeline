"""
Interactive Contract Analyzer - Choose contracts from upload folder
"""

import os
import sys
import asyncio
import glob
from pathlib import Path

# Add src to path for imports
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from enhanced_contract_pipeline import EnhancedContractPipeline
from contract_pipeline import ContractPipeline
from compare_extraction import compare_extraction


def get_available_contracts():
    """Get list of available contract files in upload folder"""
    upload_folder = "upload"
    
    if not os.path.exists(upload_folder):
        print(f"Upload folder '{upload_folder}' not found!")
        return []
    
    # Supported file extensions
    extensions = ["*.pdf", "*.docx", "*.txt"]
    contracts = []
    
    for ext in extensions:
        pattern = os.path.join(upload_folder, ext)
        contracts.extend(glob.glob(pattern))
    
    return sorted(contracts)


def display_contracts(contracts):
    """Display available contracts with numbers"""
    if not contracts:
        print("No contract files found in upload folder.")
        return
    
    print("\nAvailable Contract Files:")
    print("=" * 50)
    
    for i, contract in enumerate(contracts, 1):
        file_name = os.path.basename(contract)
        file_size = os.path.getsize(contract)
        file_size_kb = file_size / 1024
        
        print(f"{i:2d}. {file_name}")
        print(f"    Path: {contract}")
        print(f"    Size: {file_size_kb:.1f} KB")
        print()


def get_user_choice(contracts):
    """Get user's choice of contract"""
    while True:
        try:
            choice = input(f"\nEnter contract number (1-{len(contracts)}) or 'q' to quit: ").strip()
            
            if choice.lower() == 'q':
                return None
            
            choice_num = int(choice)
            if 1 <= choice_num <= len(contracts):
                return contracts[choice_num - 1]
            else:
                print(f"Please enter a number between 1 and {len(contracts)}")
                
        except ValueError:
            print("Please enter a valid number or 'q' to quit")


def get_analysis_type():
    """Get user's choice of analysis type"""
    print("\nAnalysis Options:")
    print("=" * 30)
    print("1. Enhanced Pipeline (Multi-engine extraction + AI)")
    print("2. Current Pipeline (Basic extraction + AI)")
    print("3. Compare Extraction Methods")
    print("4. All Methods (Compare + Enhanced)")
    
    while True:
        try:
            choice = input("\nEnter analysis type (1-4): ").strip()
            choice_num = int(choice)
            
            if 1 <= choice_num <= 4:
                return choice_num
            else:
                print("Please enter a number between 1 and 4")
                
        except ValueError:
            print("Please enter a valid number")


async def run_enhanced_pipeline(file_path):
    """Run enhanced pipeline"""
    print(f"\nRunning Enhanced Pipeline on: {os.path.basename(file_path)}")
    print("=" * 60)
    
    pipeline = EnhancedContractPipeline()
    result = await pipeline.process_contract(file_path)
    
    if result["status"] == "success":
        summary = result["summary"]
        print(f"\n[SUCCESS] Enhanced contract processing completed!")
        print(f"Contract ID: {summary['contract_id']}")
        print(f"Contract Type: {summary['contract_type']}")
        print(f"Parties: {summary['contract_party_1']} & {summary['contract_party_2']}")
        print(f"Duration: {summary['duration_months']} months")
        print(f"Confidence: {summary['confidence_score']:.2f}")
        print(f"Parameters: {summary['parameters_extracted']}/{summary['total_parameters']}")
    else:
        print(f"\n[ERROR] Processing failed: {result.get('error', 'Unknown error')}")


async def run_current_pipeline(file_path):
    """Run current pipeline"""
    print(f"\nRunning Current Pipeline on: {os.path.basename(file_path)}")
    print("=" * 60)
    
    pipeline = ContractPipeline()
    result = await pipeline.process_contract(file_path)
    
    if result["status"] == "success":
        summary = result["summary"]
        print(f"\n[SUCCESS] Contract processing completed!")
        print(f"Contract ID: {summary['contract_id']}")
        print(f"Contract Type: {summary['contract_type']}")
        print(f"Parties: {summary['contract_party_1']} & {summary['contract_party_2']}")
        print(f"Duration: {summary['duration_months']} months")
        print(f"Confidence: {summary['confidence_score']:.2f}")
        print(f"Parameters: {summary['parameters_extracted']}/{summary['total_parameters']}")
    else:
        print(f"\n[ERROR] Processing failed: {result.get('error', 'Unknown error')}")


def run_comparison(file_path):
    """Run extraction comparison"""
    print(f"\nComparing Extraction Methods for: {os.path.basename(file_path)}")
    print("=" * 60)
    
    compare_extraction(file_path)


async def main():
    """Main interactive function"""
    print("Interactive Contract Analyzer")
    print("=" * 40)
    
    # Get available contracts
    contracts = get_available_contracts()
    
    if not contracts:
        print("No contract files found in upload folder.")
        print("Please add contract files (PDF, DOCX, TXT) to the 'upload' folder.")
        return
    
    # Display available contracts
    display_contracts(contracts)
    
    # Get user's choice
    selected_contract = get_user_choice(contracts)
    
    if not selected_contract:
        print("Goodbye!")
        return
    
    # Get analysis type
    analysis_type = get_analysis_type()
    
    # Run selected analysis
    if analysis_type == 1:
        await run_enhanced_pipeline(selected_contract)
    elif analysis_type == 2:
        await run_current_pipeline(selected_contract)
    elif analysis_type == 3:
        run_comparison(selected_contract)
    elif analysis_type == 4:
        run_comparison(selected_contract)
        print("\n" + "="*60)
        await run_enhanced_pipeline(selected_contract)
    
    print(f"\n[INFO] Analysis completed for: {os.path.basename(selected_contract)}")


if __name__ == "__main__":
    asyncio.run(main())
