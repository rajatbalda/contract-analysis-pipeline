"""
AI-powered contract parameter analyzer
"""

import logging
from typing import Dict, Any, List, Optional
from datetime import datetime

from ..utils.azure_client import AzureOpenAIClient
import logging


class ContractParameterAnalyzer:
    """
    AI agent for analyzing contracts and extracting specific parameters
    """
    
    def __init__(self):
        self.name = "contract_parameter_analyzer"
        self.description = "AI-powered contract parameter extraction and analysis"
        self.logger = logging.getLogger(self.__class__.__name__)
        self.azure_client = AzureOpenAIClient()
        
        # Define the 17 key parameters to extract
        self.target_parameters = [
            "contract_id",           # Auto-generated
            "file_name",            # From file path
            "file_path",            # Full file path
            "contract_party_1",     # First contracting party
            "contract_party_2",     # Second contracting party
            "contract_type",        # Type of contract
            "contract_name",        # Name/title of contract
            "short_description",    # Brief description
            "contract_number",      # Contract reference number
            "contact_person_1",     # Contact for party 1
            "contact_person_2",     # Contact for party 2
            "start_date",          # Contract start date
            "end_date",            # Contract end date
            "duration_months",     # Duration in months
            "services_and_prices", # Services and pricing details
            "potential_revenue",   # Estimated revenue
            "termination",         # Termination clauses
            "liabilities",         # Liability limitations
            "extract_date"         # Date of extraction
        ]
    
    async def initialize(self) -> None:
        """Initialize the parameter analyzer"""
        self.logger.info("Contract Parameter Analyzer setup completed")
    
    async def process(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Process contract data and extract parameters using AI
        
        Args:
            input_data: Input parameters containing structured contract data
            
        Returns:
            Extracted contract parameters
        """
        try:
            # Get structured contract data
            contract_data = input_data.get("context", {}).get("structured_data", {})
            raw_text = input_data.get("user_input", "")
            
            # Analyze contract using AI
            ai_analysis = await self._analyze_contract_with_ai(raw_text, contract_data)
            
            # Extract specific parameters
            parameters = await self._extract_parameters(ai_analysis, contract_data)
            
            # Create response
            response = {
                "contract_parameters": parameters,
                "ai_analysis": ai_analysis,
                "analysis_metadata": {
                    "analyzed_at": datetime.now().isoformat(),
                    "agent": self.name,
                    "parameters_extracted": len(parameters),
                    "confidence_score": self._calculate_confidence_score(parameters)
                }
            }
            
            return response
            
        except Exception as e:
            self.logger.error(f"Contract analysis failed: {str(e)}")
            return {
                "contract_parameters": {},
                "analysis_metadata": {
                    "error": str(e),
                    "confidence_score": 0.0
                }
            }
    
    async def _analyze_contract_with_ai(self, raw_text: str, structured_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Use Azure OpenAI to analyze the contract
        
        Args:
            raw_text: Raw contract text
            structured_data: Pre-extracted structured data
            
        Returns:
            AI analysis results
        """
        try:
            # Create analysis prompt
            prompt = self._create_analysis_prompt(raw_text, structured_data)
            
            # Call Azure OpenAI
            messages = [
                {"role": "system", "content": "You are a legal contract analysis expert. Analyze contracts and extract specific parameters accurately."},
                {"role": "user", "content": prompt}
            ]
            
            response = await self.azure_client.create_completion(
                messages=messages,
                temperature=0.1,  # Low temperature for consistent results
                max_tokens=2000
            )
            
            # Parse AI response
            ai_analysis = self._parse_ai_response(response["content"])
            
            return ai_analysis
            
        except Exception as e:
            self.logger.error(f"AI analysis failed: {str(e)}")
            return {"error": str(e), "fallback_analysis": True}
    
    def _create_analysis_prompt(self, raw_text: str, structured_data: Dict[str, Any]) -> str:
        """Create prompt for AI analysis"""
        
        # Truncate text if too long
        if len(raw_text) > 4000:
            raw_text = raw_text[:4000] + "..."
        
        prompt = f"""
Analyze the following contract and extract the 17 key parameters. Return your analysis in JSON format.

CONTRACT TEXT:
{raw_text}

STRUCTURED DATA (if available):
{structured_data}

EXTRACT THESE 17 PARAMETERS:
1. contract_party_1: First contracting party (company/organization name)
2. contract_party_2: Second contracting party (company/organization name)
3. contract_type: Type of contract (e.g., "Service Agreement", "Framework Contract", "Purchase Agreement")
4. contract_name: Official name/title of the contract
5. short_description: Brief description of what the contract covers (2-3 sentences)
6. contract_number: Contract reference number or ID mentioned in the document
7. contact_person_1: Contact person for the first party (name and title)
8. contact_person_2: Contact person for the second party (name and title)
9. start_date: Contract start/effective date (YYYY-MM-DD format)
10. end_date: Contract end/termination date (YYYY-MM-DD format)
11. duration_months: Duration of contract in months (calculate from start/end dates)
12. services_and_prices: Detailed services provided and pricing structure
13. potential_revenue: Estimated total revenue/value of the contract
14. termination: Termination conditions, notice periods, and procedures
15. liabilities: Liability limitations, caps, and insurance requirements

RESPONSE FORMAT (JSON):
{{
    "contract_party_1": "string",
    "contract_party_2": "string", 
    "contract_type": "string",
    "contract_name": "string",
    "short_description": "string",
    "contract_number": "string",
    "contact_person_1": "string",
    "contact_person_2": "string",
    "start_date": "YYYY-MM-DD",
    "end_date": "YYYY-MM-DD",
    "duration_months": number,
    "services_and_prices": "string",
    "potential_revenue": "string",
    "termination": "string",
    "liabilities": "string",
    "confidence_scores": {{
        "contract_party_1": 0.9,
        "contract_party_2": 0.9,
        "contract_type": 0.8,
        "contract_name": 0.7,
        "short_description": 0.8,
        "contract_number": 0.6,
        "contact_person_1": 0.5,
        "contact_person_2": 0.5,
        "start_date": 0.9,
        "end_date": 0.8,
        "duration_months": 0.9,
        "services_and_prices": 0.7,
        "potential_revenue": 0.6,
        "termination": 0.8,
        "liabilities": 0.7
    }}
}}

If information is not available, use null or empty string. Be precise and factual.
For duration_months, calculate from start_date to end_date.
For potential_revenue, extract any monetary values mentioned in the contract.
"""
        return prompt
    
    def _parse_ai_response(self, ai_response: str) -> Dict[str, Any]:
        """Parse AI response and extract JSON"""
        try:
            import json
            
            # Try to find JSON in the response
            json_start = ai_response.find('{')
            json_end = ai_response.rfind('}') + 1
            
            if json_start != -1 and json_end > json_start:
                json_str = ai_response[json_start:json_end]
                return json.loads(json_str)
            else:
                # Fallback: return raw response
                return {"raw_response": ai_response, "parsing_error": True}
                
        except Exception as e:
            self.logger.error(f"Failed to parse AI response: {str(e)}")
            return {"raw_response": ai_response, "parsing_error": True, "error": str(e)}
    
    async def _extract_parameters(self, ai_analysis: Dict[str, Any], structured_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Extract and validate parameters from AI analysis and structured data
        
        Args:
            ai_analysis: AI analysis results
            structured_data: Pre-extracted structured data
            
        Returns:
            Validated contract parameters
        """
        parameters = {}
        
        for param in self.target_parameters:
            # Try AI analysis first, then fallback to structured data
            if param in ai_analysis and ai_analysis[param] is not None:
                parameters[param] = ai_analysis[param]
            else:
                # Fallback to structured data extraction
                parameters[param] = self._extract_from_structured_data(param, structured_data)
        
        return parameters
    
    def _extract_from_structured_data(self, parameter: str, structured_data: Dict[str, Any]) -> Any:
        """Extract parameter from structured data as fallback"""
        
        key_info = structured_data.get("key_information", {})
        
        if parameter == "contract_party_1":
            parties = key_info.get("parties", [])
            return parties[0] if len(parties) > 0 else ""
        elif parameter == "contract_party_2":
            parties = key_info.get("parties", [])
            return parties[1] if len(parties) > 1 else ""
        elif parameter == "contract_type":
            return "Unknown Contract Type"
        elif parameter == "contract_name":
            return structured_data.get("title", "Unknown Contract")
        elif parameter == "short_description":
            return "Contract details extracted from document"
        elif parameter == "contract_number":
            return key_info.get("contract_number", "")
        elif parameter == "contact_person_1":
            return key_info.get("contact_person_1", "")
        elif parameter == "contact_person_2":
            return key_info.get("contact_person_2", "")
        elif parameter == "start_date":
            dates = key_info.get("dates", [])
            if dates:
                return dates[0].get("date", "")
            return ""
        elif parameter == "end_date":
            dates = key_info.get("dates", [])
            if len(dates) > 1:
                return dates[1].get("date", "")
            return ""
        elif parameter == "duration_months":
            # Calculate from start/end dates if available
            start_date = self._extract_from_structured_data("start_date", structured_data)
            end_date = self._extract_from_structured_data("end_date", structured_data)
            if start_date and end_date:
                try:
                    from datetime import datetime
                    start = datetime.strptime(start_date, "%Y-%m-%d")
                    end = datetime.strptime(end_date, "%Y-%m-%d")
                    months = (end.year - start.year) * 12 + (end.month - start.month)
                    return months
                except:
                    return 0
            return 0
        elif parameter == "services_and_prices":
            return str(key_info.get("services", {}))
        elif parameter == "potential_revenue":
            amounts = key_info.get("amounts", [])
            if amounts:
                return f"{amounts[0].get('amount', 0)} {amounts[0].get('currency', 'EUR')}"
            return ""
        elif parameter == "termination":
            return str(key_info.get("termination_clauses", {}))
        elif parameter == "liabilities":
            return str(key_info.get("liability_limits", {}))
        
        return None
    
    def _calculate_confidence_score(self, parameters: Dict[str, Any]) -> float:
        """Calculate overall confidence score for extracted parameters"""
        non_null_params = sum(1 for value in parameters.values() if value is not None and value != "")
        total_params = len(parameters)
        
        if total_params == 0:
            return 0.0
        
        return non_null_params / total_params
