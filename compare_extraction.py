"""
Compare current vs enhanced text extraction
"""

import os
import sys
import asyncio
from datetime import datetime

# Add src to path for imports
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from src.utils.ingestion import read_text_from_file  # Current method
from src.utils.robust_text_extractor import RobustTextExtractor  # Enhanced method


def compare_extraction(file_path: str):
    """Compare current vs enhanced text extraction"""
    
    print("Text Extraction Comparison")
    print("=" * 60)
    print(f"File: {file_path}")
    print("=" * 60)
    
    # Current method
    print("\n1. CURRENT METHOD (Basic):")
    print("-" * 40)
    try:
        current_text = read_text_from_file(file_path)
        print(f"[SUCCESS] {len(current_text)} characters, {len(current_text.split())} words")
        print(f"First 200 characters: {current_text[:200]}...")
    except Exception as e:
        print(f"[ERROR] Failed: {str(e)}")
        current_text = ""
    
    # Enhanced method
    print("\n2. ENHANCED METHOD (Multi-Engine):")
    print("-" * 40)
    try:
        extractor = RobustTextExtractor()
        enhanced_result = extractor.extract_text(file_path)
        enhanced_text = enhanced_result["text"]
        metadata = enhanced_result["metadata"]
        
        print(f"[SUCCESS] {len(enhanced_text)} characters, {len(enhanced_text.split())} words")
        print(f"Extraction Method: {metadata.get('extraction_method', 'unknown')}")
        print(f"Quality Score: {metadata.get('quality_score', 0.0):.2f}")
        print(f"First 200 characters: {enhanced_text[:200]}...")
        
        # Show which engines were tried
        if "all_methods_tried" in metadata:
            print(f"Methods Tried: {', '.join(metadata['all_methods_tried'])}")
            
    except Exception as e:
        print(f"[ERROR] Failed: {str(e)}")
        enhanced_text = ""
    
    # Comparison
    print("\n3. COMPARISON:")
    print("-" * 40)
    
    if current_text and enhanced_text:
        current_words = len(current_text.split())
        enhanced_words = len(enhanced_text.split())
        
        print(f"Text Length: Current {len(current_text)} vs Enhanced {len(enhanced_text)} chars")
        print(f"Word Count: Current {current_words} vs Enhanced {enhanced_words} words")
        
        if enhanced_words > current_words:
            improvement = ((enhanced_words - current_words) / current_words) * 100
            print(f"[IMPROVEMENT] {improvement:.1f}% more words extracted")
        elif enhanced_words < current_words:
            reduction = ((current_words - enhanced_words) / current_words) * 100
            print(f"[REDUCTION] {reduction:.1f}% fewer words (but potentially cleaner)")
        else:
            print("[SIMILAR] Similar word count")
        
        # Check for common contract terms
        contract_terms = ["vertrag", "contract", "parties", "zwischen", "preis", "price", "kosten", "cost"]
        
        current_terms = sum(1 for term in contract_terms if term.lower() in current_text.lower())
        enhanced_terms = sum(1 for term in contract_terms if term.lower() in enhanced_text.lower())
        
        print(f"Contract Terms Found: Current {current_terms}/8 vs Enhanced {enhanced_terms}/8")
        
        if enhanced_terms > current_terms:
            print("[BETTER] Enhanced method found more contract terms")
        elif enhanced_terms == current_terms:
            print("[EQUAL] Both methods found same number of contract terms")
        else:
            print("[WARNING] Current method found more contract terms")
    
    print("\n4. RECOMMENDATION:")
    print("-" * 40)
    
    if enhanced_text and len(enhanced_text) > len(current_text) * 1.1:
        print("[RECOMMEND] Enhanced method significantly better - use enhanced pipeline")
    elif enhanced_text and len(enhanced_text) > len(current_text):
        print("[RECOMMEND] Enhanced method slightly better - use enhanced pipeline")
    elif enhanced_text and len(enhanced_text) == len(current_text):
        print("[EQUAL] Both methods similar - enhanced method provides quality metrics")
    else:
        print("[WARNING] Current method performed better - investigate enhanced method")


def main():
    """Main function"""
    if len(sys.argv) > 1:
        file_path = sys.argv[1]
        
        if not os.path.exists(file_path):
            print(f"Error: File not found: {file_path}")
            return
        
        compare_extraction(file_path)
    
    else:
        print("Usage: python compare_extraction.py <path_to_contract_file>")
        print("Example: python compare_extraction.py upload/Rahmenvertrag_SGS_Samsung.pdf")


if __name__ == "__main__":
    main()
