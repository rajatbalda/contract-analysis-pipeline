"""
Batch Contract Analyzer - Process all contracts in upload folder
"""

import os
import sys
import asyncio
import glob
from datetime import datetime

# Add src to path for imports
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from enhanced_contract_pipeline import EnhancedContractPipeline


async def process_all_contracts():
    """Process all contracts in upload folder"""
    
    upload_folder = "upload"
    
    if not os.path.exists(upload_folder):
        print(f"Upload folder '{upload_folder}' not found!")
        return
    
    # Get all contract files
    extensions = ["*.pdf", "*.docx", "*.txt"]
    contracts = []
    
    for ext in extensions:
        pattern = os.path.join(upload_folder, ext)
        contracts.extend(glob.glob(pattern))
    
    if not contracts:
        print("No contract files found in upload folder.")
        return
    
    print("Batch Contract Processing")
    print("=" * 50)
    print(f"Found {len(contracts)} contract files to process")
    print(f"Processing started at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 50)
    
    # Initialize pipeline
    pipeline = EnhancedContractPipeline()
    
    results = []
    
    for i, contract_path in enumerate(contracts, 1):
        print(f"\n[{i}/{len(contracts)}] Processing: {os.path.basename(contract_path)}")
        print("-" * 50)
        
        try:
            result = await pipeline.process_contract(contract_path)
            
            if result["status"] == "success":
                summary = result["summary"]
                print(f"[SUCCESS] Contract ID: {summary['contract_id']}")
                print(f"Type: {summary['contract_type']}")
                print(f"Parties: {summary['contract_party_1']} & {summary['contract_party_2']}")
                print(f"Confidence: {summary['confidence_score']:.2f}")
                print(f"Parameters: {summary['parameters_extracted']}/{summary['total_parameters']}")
                
                results.append({
                    "file": os.path.basename(contract_path),
                    "status": "success",
                    "contract_id": summary['contract_id'],
                    "confidence": summary['confidence_score'],
                    "parameters": summary['parameters_extracted']
                })
            else:
                print(f"[ERROR] Processing failed: {result.get('error', 'Unknown error')}")
                results.append({
                    "file": os.path.basename(contract_path),
                    "status": "failed",
                    "error": result.get('error', 'Unknown error')
                })
                
        except Exception as e:
            print(f"[ERROR] Unexpected error: {str(e)}")
            results.append({
                "file": os.path.basename(contract_path),
                "status": "failed",
                "error": str(e)
            })
    
    # Summary
    print("\n" + "=" * 50)
    print("BATCH PROCESSING SUMMARY")
    print("=" * 50)
    
    successful = [r for r in results if r["status"] == "success"]
    failed = [r for r in results if r["status"] == "failed"]
    
    print(f"Total files processed: {len(contracts)}")
    print(f"Successful: {len(successful)}")
    print(f"Failed: {len(failed)}")
    
    if successful:
        avg_confidence = sum(r["confidence"] for r in successful) / len(successful)
        avg_parameters = sum(r["parameters"] for r in successful) / len(successful)
        
        print(f"Average confidence: {avg_confidence:.2f}")
        print(f"Average parameters extracted: {avg_parameters:.1f}")
    
    if failed:
        print(f"\nFailed files:")
        for result in failed:
            print(f"  - {result['file']}: {result['error']}")
    
    print(f"\nProcessing completed at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")


async def main():
    """Main function"""
    await process_all_contracts()


if __name__ == "__main__":
    asyncio.run(main())
