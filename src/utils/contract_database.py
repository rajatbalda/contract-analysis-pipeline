"""
Excel database for storing contract parameters
"""

import os
import pandas as pd
from typing import Dict, Any, List, Optional
from datetime import datetime
import logging


class ContractDatabase:
    """
    Excel-based database for storing contract parameters
    """
    
    def __init__(self, database_path: str = "contract_database.xlsx"):
        self.database_path = database_path
        self.logger = logging.getLogger("contract_database")
        self.contracts_sheet = "Contracts"
        self.parameters_sheet = "Parameters"
        
        # Initialize database if it doesn't exist
        self._initialize_database()
    
    def _initialize_database(self) -> None:
        """Initialize Excel database with required sheets"""
        if not os.path.exists(self.database_path):
            # Create new database
            with pd.ExcelWriter(self.database_path, engine='openpyxl') as writer:
                # Contracts sheet with new 17 parameters
                contracts_df = pd.DataFrame(columns=[
                    'contract_id', 'file_name', 'file_path', 'contract_party_1', 'contract_party_2',
                    'contract_type', 'contract_name', 'short_description', 'contract_number',
                    'contact_person_1', 'contact_person_2', 'start_date', 'end_date',
                    'duration_months', 'services_and_prices', 'potential_revenue',
                    'termination', 'liabilities', 'extract_date', 'ai_confidence_score',
                    'status', 'notes'
                ])
                contracts_df.to_excel(writer, sheet_name=self.contracts_sheet, index=False)
                
                # Parameters sheet for detailed parameter tracking
                parameters_df = pd.DataFrame(columns=[
                    'contract_id', 'parameter_name', 'parameter_value',
                    'confidence_score', 'extraction_method', 'extraction_date',
                    'validation_status', 'notes'
                ])
                parameters_df.to_excel(writer, sheet_name=self.parameters_sheet, index=False)
            
            self.logger.info(f"Created new contract database: {self.database_path}")
    
    def add_contract(self, contract_data: Dict[str, Any]) -> str:
        """
        Add a new contract to the database
        
        Args:
            contract_data: Contract data including parameters and metadata
            
        Returns:
            Contract ID
        """
        try:
            # Generate contract ID
            contract_id = self._generate_contract_id(contract_data)
            
            # Prepare contract record with new 17 parameters
            contract_record = {
                'contract_id': contract_id,
                'file_name': contract_data.get('metadata', {}).get('file_name', ''),
                'file_path': contract_data.get('metadata', {}).get('file_path', ''),
                'contract_party_1': contract_data.get('contract_parameters', {}).get('contract_party_1', ''),
                'contract_party_2': contract_data.get('contract_parameters', {}).get('contract_party_2', ''),
                'contract_type': contract_data.get('contract_parameters', {}).get('contract_type', ''),
                'contract_name': contract_data.get('contract_parameters', {}).get('contract_name', ''),
                'short_description': contract_data.get('contract_parameters', {}).get('short_description', ''),
                'contract_number': contract_data.get('contract_parameters', {}).get('contract_number', ''),
                'contact_person_1': contract_data.get('contract_parameters', {}).get('contact_person_1', ''),
                'contact_person_2': contract_data.get('contract_parameters', {}).get('contact_person_2', ''),
                'start_date': contract_data.get('contract_parameters', {}).get('start_date', ''),
                'end_date': contract_data.get('contract_parameters', {}).get('end_date', ''),
                'duration_months': contract_data.get('contract_parameters', {}).get('duration_months', 0),
                'services_and_prices': str(contract_data.get('contract_parameters', {}).get('services_and_prices', '')),
                'potential_revenue': str(contract_data.get('contract_parameters', {}).get('potential_revenue', '')),
                'termination': str(contract_data.get('contract_parameters', {}).get('termination', '')),
                'liabilities': str(contract_data.get('contract_parameters', {}).get('liabilities', '')),
                'extract_date': datetime.now().isoformat(),
                'ai_confidence_score': contract_data.get('analysis_metadata', {}).get('confidence_score', 0.0),
                'status': 'active',
                'notes': ''
            }
            
            # Add to contracts sheet
            self._add_to_contracts_sheet(contract_record)
            
            # Add detailed parameters
            self._add_parameters(contract_id, contract_data)
            
            self.logger.info(f"Added contract to database: {contract_id}")
            return contract_id
            
        except Exception as e:
            self.logger.error(f"Failed to add contract to database: {str(e)}")
            raise
    
    def _generate_contract_id(self, contract_data: Dict[str, Any]) -> str:
        """Generate unique contract ID"""
        file_name = contract_data.get('metadata', {}).get('file_name', 'unknown')
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        # Clean file name for ID
        clean_name = ''.join(c for c in file_name if c.isalnum() or c in ('_', '-'))[:20]
        
        return f"CONTRACT_{clean_name}_{timestamp}"
    
    # Removed old helper methods - no longer needed with new parameter structure
    
    def _add_to_contracts_sheet(self, contract_record: Dict[str, Any]) -> None:
        """Add contract record to contracts sheet"""
        # Read existing data
        contracts_df = pd.read_excel(self.database_path, sheet_name=self.contracts_sheet)
        
        # Add new record
        new_row = pd.DataFrame([contract_record])
        contracts_df = pd.concat([contracts_df, new_row], ignore_index=True)
        
        # Write back to Excel
        with pd.ExcelWriter(self.database_path, engine='openpyxl', mode='a', if_sheet_exists='replace') as writer:
            contracts_df.to_excel(writer, sheet_name=self.contracts_sheet, index=False)
    
    def _add_parameters(self, contract_id: str, contract_data: Dict[str, Any]) -> None:
        """Add detailed parameters to parameters sheet"""
        parameters = contract_data.get('contract_parameters', {})
        confidence_scores = contract_data.get('ai_analysis', {}).get('confidence_scores', {})
        
        parameter_records = []
        
        for param_name, param_value in parameters.items():
            record = {
                'contract_id': contract_id,
                'parameter_name': param_name,
                'parameter_value': str(param_value) if param_value is not None else '',
                'confidence_score': confidence_scores.get(param_name, 0.0),
                'extraction_method': 'ai_analysis',
                'extraction_date': datetime.now().isoformat(),
                'validation_status': 'pending',
                'notes': ''
            }
            parameter_records.append(record)
        
        # Read existing parameters
        parameters_df = pd.read_excel(self.database_path, sheet_name=self.parameters_sheet)
        
        # Add new parameters
        new_parameters_df = pd.DataFrame(parameter_records)
        parameters_df = pd.concat([parameters_df, new_parameters_df], ignore_index=True)
        
        # Write back to Excel
        with pd.ExcelWriter(self.database_path, engine='openpyxl', mode='a', if_sheet_exists='replace') as writer:
            parameters_df.to_excel(writer, sheet_name=self.parameters_sheet, index=False)
    
    def get_contract(self, contract_id: str) -> Optional[Dict[str, Any]]:
        """Get contract by ID"""
        try:
            contracts_df = pd.read_excel(self.database_path, sheet_name=self.contracts_sheet)
            contract_row = contracts_df[contracts_df['contract_id'] == contract_id]
            
            if not contract_row.empty:
                return contract_row.iloc[0].to_dict()
            return None
            
        except Exception as e:
            self.logger.error(f"Failed to get contract {contract_id}: {str(e)}")
            return None
    
    def get_all_contracts(self) -> List[Dict[str, Any]]:
        """Get all contracts"""
        try:
            contracts_df = pd.read_excel(self.database_path, sheet_name=self.contracts_sheet)
            return contracts_df.to_dict('records')
        except Exception as e:
            self.logger.error(f"Failed to get all contracts: {str(e)}")
            return []
    
    def search_contracts(self, search_criteria: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Search contracts by criteria"""
        try:
            contracts_df = pd.read_excel(self.database_path, sheet_name=self.contracts_sheet)
            
            # Apply search filters
            for key, value in search_criteria.items():
                if key in contracts_df.columns and value:
                    contracts_df = contracts_df[contracts_df[key].astype(str).str.contains(str(value), case=False, na=False)]
            
            return contracts_df.to_dict('records')
            
        except Exception as e:
            self.logger.error(f"Failed to search contracts: {str(e)}")
            return []
    
    def update_contract_status(self, contract_id: str, status: str, notes: str = "") -> bool:
        """Update contract status"""
        try:
            contracts_df = pd.read_excel(self.database_path, sheet_name=self.contracts_sheet)
            
            # Update status
            mask = contracts_df['contract_id'] == contract_id
            contracts_df.loc[mask, 'status'] = status
            if notes:
                contracts_df.loc[mask, 'notes'] = notes
            
            # Write back to Excel
            with pd.ExcelWriter(self.database_path, engine='openpyxl', mode='a', if_sheet_exists='replace') as writer:
                contracts_df.to_excel(writer, sheet_name=self.contracts_sheet, index=False)
            
            return True
            
        except Exception as e:
            self.logger.error(f"Failed to update contract status: {str(e)}")
            return False
    
    def get_database_stats(self) -> Dict[str, Any]:
        """Get database statistics"""
        try:
            contracts_df = pd.read_excel(self.database_path, sheet_name=self.contracts_sheet)
            parameters_df = pd.read_excel(self.database_path, sheet_name=self.parameters_sheet)
            
            return {
                'total_contracts': len(contracts_df),
                'total_parameters': len(parameters_df),
                'contract_types': contracts_df['contract_type'].value_counts().to_dict(),
                'status_distribution': contracts_df['status'].value_counts().to_dict(),
                'average_confidence': contracts_df['ai_confidence_score'].mean() if 'ai_confidence_score' in contracts_df.columns else 0.0,
                'database_size_mb': os.path.getsize(self.database_path) / (1024 * 1024)
            }
            
        except Exception as e:
            self.logger.error(f"Failed to get database stats: {str(e)}")
            return {}
