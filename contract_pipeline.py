"""
Complete contract processing pipeline
"""

import os
import sys
import asyncio
import logging
from datetime import datetime
from typing import Dict, Any, List, Optional
from dotenv import load_dotenv

# Add src to path for imports
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from src.utils.structured_extractor import StructuredContractExtractor
from src.agents.contract_parameter_analyzer import ContractParameterAnalyzer
from src.utils.contract_database import ContractDatabase
# Removed unused import


def setup_logging():
    """Setup logging configuration"""
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.StreamHandler(),
            logging.FileHandler('contract_pipeline.log')
        ]
    )


def load_environment():
    """Load environment variables"""
    load_dotenv()
    
    # Check required environment variables
    required_vars = [
        "AZURE_OPENAI_API_KEY",
        "AZURE_OPENAI_ENDPOINT",
        "AZURE_OPENAI_MODEL"
    ]
    
    missing_vars = [var for var in required_vars if not os.getenv(var)]
    if missing_vars:
        print(f"Warning: Missing environment variables: {missing_vars}")
        print("AI analysis will not work without Azure OpenAI credentials.")
        print("Please create a .env file with your Azure OpenAI credentials for full functionality.")


class ContractPipeline:
    """
    Complete contract processing pipeline
    """
    
    def __init__(self, database_path: str = "contract_database.xlsx"):
        self.extractor = StructuredContractExtractor()
        self.analyzer = ContractParameterAnalyzer()
        self.database = ContractDatabase(database_path)
        self.logger = logging.getLogger("contract_pipeline")
    
    async def process_contract(self, file_path: str) -> Dict[str, Any]:
        """
        Process a contract through the complete pipeline
        
        Args:
            file_path: Path to contract file (DOCX, PDF, TXT)
            
        Returns:
            Complete processing results
        """
        try:
            self.logger.info(f"Starting contract processing: {file_path}")
            
            # Step 1: Structured extraction
            self.logger.info("Step 1: Extracting structured data...")
            structured_data = self.extractor.extract_from_file(file_path)
            
            # Step 2: AI analysis
            self.logger.info("Step 2: AI parameter analysis...")
            ai_analysis = await self._analyze_with_ai(structured_data)
            
            # Step 3: Database storage
            self.logger.info("Step 3: Storing in database...")
            contract_id = self._store_in_database(ai_analysis, structured_data)
            
            # Step 4: Generate summary
            summary = self._generate_summary(ai_analysis, contract_id)
            
            result = {
                "status": "success",
                "contract_id": contract_id,
                "structured_data": structured_data,
                "ai_analysis": ai_analysis,
                "summary": summary,
                "processing_timestamp": datetime.now().isoformat()
            }
            
            self.logger.info(f"Contract processing completed: {contract_id}")
            return result
            
        except Exception as e:
            self.logger.error(f"Contract processing failed: {str(e)}")
            return {
                "status": "failed",
                "error": str(e),
                "processing_timestamp": datetime.now().isoformat()
            }
    
    async def _analyze_with_ai(self, structured_data: Dict[str, Any]) -> Dict[str, Any]:
        """Analyze contract with AI agent"""
        try:
            # Initialize analyzer
            await self.analyzer.initialize()
            
            # Prepare input
            input_params = {
                "user_input": structured_data.get("raw_text", ""),
                "context": {"structured_data": structured_data}
            }
            
            # Analyze with AI
            analysis_result = await self.analyzer.process(input_params)
            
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
                "contract_type": "Unknown",
                "contracting_parties": key_info.get("parties", []),
                "effective_date": self._extract_first_date(key_info.get("dates", [])),
                "termination_date": "",
                "contract_value": self._extract_largest_amount(key_info.get("amounts", [])),
                "payment_terms": str(key_info.get("payment_terms", {})),
                "key_obligations": {},
                "termination_clauses": str(key_info.get("termination_clauses", {})),
                "liability_limits": str(key_info.get("liability_limits", {})),
                "governing_law": key_info.get("governing_law", "")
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
    
    def _extract_largest_amount(self, amounts: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Extract largest amount from amounts list"""
        if amounts:
            largest = max(amounts, key=lambda x: x.get("amount", 0))
            return {
                "amount": largest.get("amount", 0),
                "currency": "EUR"
            }
        return {"amount": 0, "currency": "EUR"}
    
    def _store_in_database(self, ai_analysis: Dict[str, Any], structured_data: Dict[str, Any]) -> str:
        """Store contract data in database"""
        try:
            # Combine AI analysis with structured data
            combined_data = {
                "metadata": structured_data.get("metadata", {}),
                "contract_parameters": ai_analysis.get("contract_parameters", {}),
                "analysis_metadata": ai_analysis.get("analysis_metadata", {})
            }
            
            # Add to database
            contract_id = self.database.add_contract(combined_data)
            return contract_id
            
        except Exception as e:
            self.logger.error(f"Database storage failed: {str(e)}")
            raise
    
    def _generate_summary(self, ai_analysis: Dict[str, Any], contract_id: str) -> Dict[str, Any]:
        """Generate processing summary"""
        parameters = ai_analysis.get("contract_parameters", {})
        metadata = ai_analysis.get("analysis_metadata", {})
        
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
            "total_parameters": len(parameters)
        }
    
    def get_contract_summary(self, contract_id: str) -> Optional[Dict[str, Any]]:
        """Get contract summary from database"""
        return self.database.get_contract(contract_id)
    
    def search_contracts(self, search_criteria: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Search contracts in database"""
        return self.database.search_contracts(search_criteria)
    
    def get_database_stats(self) -> Dict[str, Any]:
        """Get database statistics"""
        return self.database.get_database_stats()


async def main():
    """Main function"""
    # Setup
    setup_logging()
    load_environment()
    
    print("Contract Processing Pipeline")
    print("=" * 50)
    print("This pipeline will:")
    print("1. Extract structured data from contract files")
    print("2. Analyze with AI to extract 17 key parameters")
    print("3. Store results in Excel database")
    print("=" * 50)
    
    # Check if file is provided as argument
    if len(sys.argv) > 1:
        file_path = sys.argv[1]
        
        if not os.path.exists(file_path):
            print(f"Error: File not found: {file_path}")
            return
        
        # Initialize pipeline
        pipeline = ContractPipeline()
        
        # Process contract
        print(f"\nProcessing contract: {file_path}")
        result = await pipeline.process_contract(file_path)
        
        # Display results
        if result["status"] == "success":
            print(f"\n[SUCCESS] Contract processed successfully!")
            print(f"Contract ID: {result['contract_id']}")
            
            summary = result["summary"]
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
            print(f"- Confidence Score: {summary['confidence_score']:.2f}")
            print(f"- Parameters Extracted: {summary['parameters_extracted']}/{summary['total_parameters']}")
            
            print(f"\n[INFO] Contract stored in database: contract_database.xlsx")
            
        else:
            print(f"\n[ERROR] Contract processing failed!")
            print(f"Error: {result.get('error', 'Unknown error')}")
    
    else:
        print("\nUsage: python contract_pipeline.py <contract_file>")
        print("\nExample: python contract_pipeline.py upload/Rahmenvertrag_SGS_Samsung.docx")
        print("\nOr run in batch mode:")
        print("python contract_pipeline.py --batch upload/")


if __name__ == "__main__":
    asyncio.run(main())
