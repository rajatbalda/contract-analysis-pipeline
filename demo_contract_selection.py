"""
Demo: How to Select and Analyze Contracts
"""

import os
import glob

def show_available_contracts():
    """Show available contracts in upload folder"""
    
    upload_folder = "upload"
    
    if not os.path.exists(upload_folder):
        print(f"Upload folder '{upload_folder}' not found!")
        return []
    
    # Get all contract files
    extensions = ["*.pdf", "*.docx", "*.txt"]
    contracts = []
    
    for ext in extensions:
        pattern = os.path.join(upload_folder, ext)
        contracts.extend(glob.glob(pattern))
    
    if not contracts:
        print("No contract files found in upload folder.")
        return []
    
    print("Available Contract Files:")
    print("=" * 50)
    
    for i, contract in enumerate(contracts, 1):
        file_name = os.path.basename(contract)
        file_size = os.path.getsize(contract)
        file_size_kb = file_size / 1024
        
        print(f"{i:2d}. {file_name}")
        print(f"    Size: {file_size_kb:.1f} KB")
        print(f"    Command: python enhanced_contract_pipeline.py \"{contract}\"")
        print()
    
    return contracts

def show_usage_examples():
    """Show usage examples"""
    
    print("How to Analyze Contracts:")
    print("=" * 50)
    print()
    
    print("1. ENHANCED PIPELINE (Recommended):")
    print("   python enhanced_contract_pipeline.py \"upload/Rahmenvertrag_SGS_Samsung.pdf\"")
    print()
    
    print("2. CURRENT PIPELINE:")
    print("   python contract_pipeline.py \"upload/Rahmenvertrag_SGS_Samsung.pdf\"")
    print()
    
    print("3. COMPARE EXTRACTION METHODS:")
    print("   python compare_extraction.py \"upload/Rahmenvertrag_SGS_Samsung.pdf\"")
    print()
    
    print("4. BATCH PROCESS ALL CONTRACTS:")
    print("   python batch_contract_analyzer.py")
    print()
    
    print("5. INTERACTIVE SELECTION:")
    print("   python interactive_contract_analyzer.py")
    print()

def main():
    """Main function"""
    print("Contract Analysis - File Selection Guide")
    print("=" * 50)
    print()
    
    # Show available contracts
    contracts = show_available_contracts()
    
    if contracts:
        print()
        show_usage_examples()
        
        print("Quick Commands for Your Files:")
        print("-" * 30)
        for contract in contracts:
            file_name = os.path.basename(contract)
            print(f"# {file_name}")
            print(f"python enhanced_contract_pipeline.py \"{contract}\"")
            print()
    else:
        print("Please add contract files to the 'upload' folder first.")
        print("Supported formats: PDF, DOCX, TXT")

if __name__ == "__main__":
    main()
