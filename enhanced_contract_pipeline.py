"""
Enhanced Contract Processing Pipeline with Robust Text Extraction
"""

import os
import sys
import asyncio
import logging
from datetime import datetime
from typing import Dict, Any, List, Optional

# Add src to path for imports
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from src.utils.robust_text_extractor import RobustTextExtractor
from src.agents.contract_parameter_analyzer import ContractParameterAnalyzer
from src.utils.contract_database import ContractDatabase
from src.utils.structured_extractor import StructuredContractExtractor


def setup_logging():
    """Setup logging configuration"""
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler('enhanced_pipeline.log'),
            logging.StreamHandler()
        ]
    )


def load_environment():
    """Load environment variables"""
    from dotenv import load_dotenv
    load_dotenv()
    
    required_vars = [
        "AZURE_OPENAI_API_KEY",
        "AZURE_OPENAI_ENDPOINT",
        "AZURE_OPENAI_MODEL"
    ]
    
    missing_vars = [var for var in required_vars if not os.getenv(var)]
    if missing_vars:
        print(f"Warning: Missing environment variables: {missing_vars}")
        print("AI analysis will not work without Azure OpenAI credentials.")


class EnhancedContractPipeline:
    """
    Enhanced contract processing pipeline with robust text extraction
    """
    
    def __init__(self, database_path: str = "enhanced_contract_database.xlsx"):
        self.text_extractor = RobustTextExtractor()
        self.structured_extractor = StructuredContractExtractor()
        self.ai_analyzer = ContractParameterAnalyzer()
        self.database = ContractDatabase(database_path)
        self.logger = logging.getLogger("enhanced_pipeline")
    
    async def process_contract(self, file_path: str) -> Dict[str, Any]:
        """
        Process a contract through the enhanced pipeline
        
        Args:
            file_path: Path to contract file (DOCX, PDF, TXT)
            
        Returns:
            Complete processing results
        """
        try:
            self.logger.info(f"Starting enhanced contract processing: {file_path}")
            
            # Step 1: Robust text extraction
            self.logger.info("Step 1: Robust text extraction...")
            extraction_result = self.text_extractor.extract_text(file_path)
            
            # Clean the extracted text
            clean_text = self.text_extractor.clean_extracted_text(extraction_result["text"])
            
            # Step 2: Structured extraction (using cleaned text)
            self.logger.info("Step 2: Structured data extraction...")
            structured_data = self._extract_structured_data(clean_text, file_path)
            
            # Step 3: AI analysis
            self.logger.info("Step 3: AI parameter analysis...")
            ai_analysis = await self._analyze_with_ai(structured_data)
            
            # Step 4: Database storage
            self.logger.info("Step 4: Storing in database...")
            contract_id = self._store_in_database(ai_analysis, structured_data, extraction_result)
            
            # Step 5: Generate summary
            summary = self._generate_summary(ai_analysis, contract_id, extraction_result)
            
            result = {
                "status": "success",
                "contract_id": contract_id,
                "extraction_result": extraction_result,
                "structured_data": structured_data,
                "ai_analysis": ai_analysis,
                "summary": summary,
                "processing_timestamp": datetime.now().isoformat()
            }
            
            self.logger.info(f"Enhanced contract processing completed: {contract_id}")
            return result
            
        except Exception as e:
            self.logger.error(f"Enhanced contract processing failed: {str(e)}")
            return {
                "status": "failed",
                "error": str(e),
                "processing_timestamp": datetime.now().isoformat()
            }
    
    def _extract_structured_data(self, clean_text: str, file_path: str) -> Dict[str, Any]:
        """Extract structured data using the cleaned text"""
        # Create a temporary structured extractor with the clean text
        extractor = StructuredContractExtractor()
        extractor.raw_text = clean_text
        extractor.metadata = extractor._extract_metadata(file_path)
        
        # Extract sections and key information
        sections = extractor._extract_sections()
        key_info = extractor._extract_key_information()
        
        return {
            "metadata": extractor.metadata,
            "raw_text": clean_text,
            "sections": sections,
            "key_information": key_info,
            "extraction_timestamp": datetime.now().isoformat(),
            "text_length": len(clean_text),
            "word_count": len(clean_text.split())
        }
    
    async def _analyze_with_ai(self, structured_data: Dict[str, Any]) -> Dict[str, Any]:
        """Analyze contract with AI agent"""
        try:
            # Initialize analyzer
            await self.ai_analyzer.initialize()
            
            # Prepare input
            input_params = {
                "user_input": structured_data.get("raw_text", ""),
                "context": {"structured_data": structured_data}
            }
            
            # Analyze with AI
            analysis_result = await self.ai_analyzer.process(input_params)
            
            return analysis_result
            
        except Exception as e:
            self.logger.error(f"AI analysis failed: {str(e)}")
            # Return fallback analysis using structured data only
            return self._fallback_analysis(structured_data)
    
    def _fallback_analysis(self, structured_data: Dict[str, Any]) -> Dict[str, Any]:
        """Fallback analysis using only structured data"""
        key_info = structured_data.get("key_information", {})
        
        return {
            "contract_parameters": {
                "contract_party_1": key_info.get("parties", [""])[0] if key_info.get("parties") else "",
                "contract_party_2": key_info.get("parties", ["", ""])[1] if len(key_info.get("parties", [])) > 1 else "",
                "contract_type": "Unknown Contract Type",
                "contract_name": structured_data.get("metadata", {}).get("file_name", "Unknown Contract"),
                "short_description": "Contract details extracted from document",
                "contract_number": key_info.get("contract_number", ""),
                "contact_person_1": "",
                "contact_person_2": "",
                "start_date": self._extract_first_date(key_info.get("dates", [])),
                "end_date": self._extract_second_date(key_info.get("dates", [])),
                "duration_months": 0,
                "services_and_prices": str(key_info.get("services", {})),
                "potential_revenue": self._extract_largest_amount(key_info.get("amounts", [])),
                "termination": str(key_info.get("termination_clauses", {})),
                "liabilities": str(key_info.get("liability_limits", {}))
            },
            "analysis_metadata": {
                "analyzed_at": datetime.now().isoformat(),
                "agent": "fallback_analyzer",
                "confidence_score": 0.3,
                "fallback_mode": True
            }
        }
    
    def _extract_first_date(self, dates: List[Dict[str, str]]) -> str:
        """Extract first date from dates list"""
        if dates:
            return dates[0].get("date", "")
        return ""
    
    def _extract_second_date(self, dates: List[Dict[str, str]]) -> str:
        """Extract second date from dates list"""
        if len(dates) > 1:
            return dates[1].get("date", "")
        return ""
    
    def _extract_largest_amount(self, amounts: List[Dict[str, Any]]) -> str:
        """Extract largest amount from amounts list"""
        if amounts:
            largest = max(amounts, key=lambda x: x.get("amount", 0))
            return f"{largest.get('amount', 0)} {largest.get('currency', 'EUR')}"
        return ""
    
    def _store_in_database(self, ai_analysis: Dict[str, Any], structured_data: Dict[str, Any], extraction_result: Dict[str, Any]) -> str:
        """Store contract data in database"""
        try:
            # Combine AI analysis with structured data and extraction metadata
            combined_data = {
                "metadata": {
                    **structured_data.get("metadata", {}),
                    "extraction_method": extraction_result.get("metadata", {}).get("extraction_method", "unknown"),
                    "text_quality_score": extraction_result.get("metadata", {}).get("quality_score", 0.0)
                },
                "contract_parameters": ai_analysis.get("contract_parameters", {}),
                "analysis_metadata": ai_analysis.get("analysis_metadata", {})
            }
            
            # Add to database
            contract_id = self.database.add_contract(combined_data)
            return contract_id
            
        except Exception as e:
            self.logger.error(f"Database storage failed: {str(e)}")
            raise
    
    def _generate_summary(self, ai_analysis: Dict[str, Any], contract_id: str, extraction_result: Dict[str, Any]) -> Dict[str, Any]:
        """Generate processing summary with extraction quality info"""
        parameters = ai_analysis.get("contract_parameters", {})
        metadata = ai_analysis.get("analysis_metadata", {})
        extraction_metadata = extraction_result.get("metadata", {})
        
        return {
            "contract_id": contract_id,
            "contract_party_1": parameters.get("contract_party_1", ""),
            "contract_party_2": parameters.get("contract_party_2", ""),
            "contract_type": parameters.get("contract_type", "Unknown"),
            "contract_name": parameters.get("contract_name", ""),
            "short_description": parameters.get("short_description", ""),
            "contract_number": parameters.get("contract_number", ""),
            "contact_person_1": parameters.get("contact_person_1", ""),
            "contact_person_2": parameters.get("contact_person_2", ""),
            "start_date": parameters.get("start_date", ""),
            "end_date": parameters.get("end_date", ""),
            "duration_months": parameters.get("duration_months", 0),
            "services_and_prices": parameters.get("services_and_prices", ""),
            "potential_revenue": parameters.get("potential_revenue", ""),
            "termination": parameters.get("termination", ""),
            "liabilities": parameters.get("liabilities", ""),
            "confidence_score": metadata.get("confidence_score", 0.0),
            "parameters_extracted": len([p for p in parameters.values() if p is not None and p != ""]),
            "total_parameters": len(parameters),
            "extraction_method": extraction_metadata.get("extraction_method", "unknown"),
            "text_quality_score": extraction_metadata.get("quality_score", 0.0),
            "processing_status": "completed"
        }


async def main():
    """Main function"""
    setup_logging()
    load_environment()
    
    print("Enhanced Contract Processing Pipeline")
    print("=" * 60)
    print("This enhanced pipeline will:")
    print("1. Extract text using multiple engines (PyMuPDF, pdfplumber, OCR)")
    print("2. Clean and normalize the extracted text")
    print("3. Extract structured data with improved patterns")
    print("4. Analyze with AI to extract 17 key parameters")
    print("5. Store results in enhanced Excel database")
    print("=" * 60)
    
    # Check if file is provided as argument
    if len(sys.argv) > 1:
        file_path = sys.argv[1]
        
        if not os.path.exists(file_path):
            print(f"Error: File not found: {file_path}")
            return
        
        # Initialize enhanced pipeline
        pipeline = EnhancedContractPipeline()
        
        # Process contract
        print(f"\nProcessing contract: {file_path}")
        result = await pipeline.process_contract(file_path)
        
        # Display results
        if result["status"] == "success":
            print(f"\n[SUCCESS] Enhanced contract processing completed!")
            print(f"Contract ID: {result['contract_id']}")
            
            summary = result["summary"]
            extraction_result = result["extraction_result"]
            
            print(f"\nExtraction Quality:")
            print(f"- Method: {summary['extraction_method']}")
            print(f"- Quality Score: {summary['text_quality_score']:.2f}")
            print(f"- Text Length: {extraction_result['metadata']['text_length']} characters")
            print(f"- Word Count: {extraction_result['metadata']['word_count']} words")
            
            print(f"\nContract Summary:")
            print(f"- Contract ID: {summary['contract_id']}")
            print(f"- Contract Type: {summary['contract_type']}")
            print(f"- Contract Name: {summary['contract_name']}")
            print(f"- Party 1: {summary['contract_party_1']}")
            print(f"- Party 2: {summary['contract_party_2']}")
            print(f"- Start Date: {summary['start_date']}")
            print(f"- End Date: {summary['end_date']}")
            print(f"- Duration: {summary['duration_months']} months")
            print(f"- Contract Number: {summary['contract_number']}")
            print(f"- Potential Revenue: {summary['potential_revenue']}")
            print(f"- AI Confidence Score: {summary['confidence_score']:.2f}")
            print(f"- Parameters Extracted: {summary['parameters_extracted']}/{summary['total_parameters']}")
            
            print(f"\n[INFO] Contract stored in enhanced database: enhanced_contract_database.xlsx")
            
        else:
            print(f"\n[ERROR] Enhanced contract processing failed!")
            print(f"Error: {result.get('error', 'Unknown error')}")
    
    else:
        print("Usage: python enhanced_contract_pipeline.py <path_to_contract_file>")
        print("Example: python enhanced_contract_pipeline.py upload/Rahmenvertrag_SGS_Samsung.pdf")


if __name__ == "__main__":
    asyncio.run(main())
