"""
Base data models for the agent framework
"""

from typing import Dict, List, Any, Optional, Union
from datetime import datetime, date
from enum import Enum
from pydantic import BaseModel, Field
import uuid


class BaseModelConfig(BaseModel):
    """Base model with common configuration"""
    class Config:
        use_enum_values = True
        validate_assignment = True
        extra = "forbid"


class InputParameters(BaseModel):
    """Input parameters for agent processing"""
    user_input: str = Field(..., description="The user's input message")
    context: Optional[Dict[str, Any]] = Field(default=None, description="Additional context")
    parameters: Optional[Dict[str, Any]] = Field(default=None, description="Processing parameters")


class StepByStep(BaseModel):
    """Step-by-step calculation or analysis"""
    steps: List[str] = Field(..., description="List of calculation steps")
    intermediate_results: List[float] = Field(default=[], description="Intermediate calculation results")
    explanations: List[str] = Field(default=[], description="Explanations for each step")


class FinalResult(BaseModel):
    """Final result of processing"""
    value: Union[float, str, Dict[str, Any]] = Field(..., description="Final calculated value or result")
    unit: Optional[str] = Field(default=None, description="Unit of measurement")
    confidence: float = Field(default=1.0, ge=0.0, le=1.0, description="Confidence score")
    metadata: Optional[Dict[str, Any]] = Field(default=None, description="Additional metadata")


class FinancialResponse(BaseModel):
    """Standardized financial calculation response"""
    input_parameters: InputParameters
    formula: str = Field(..., description="Formula or method used")
    step_by_step_calculation: StepByStep
    final_result: FinalResult
    timestamp: datetime = Field(default_factory=datetime.now)
    agent_name: str = Field(..., description="Name of the agent that processed the request")


class AgentMessage(BaseModel):
    """Message format for agent communication"""
    sender: str = Field(..., description="Sending agent name")
    recipient: str = Field(..., description="Receiving agent name")
    message_type: str = Field(..., description="Type of message")
    payload: Dict[str, Any] = Field(..., description="Message payload")
    timestamp: datetime = Field(default_factory=datetime.now)
    correlation_id: str = Field(default_factory=lambda: str(uuid.uuid4()))


class WorkflowStep(BaseModel):
    """Individual step in a workflow"""
    name: str = Field(..., description="Step name")
    agent: str = Field(..., description="Agent responsible for this step")
    input: Union[str, List[str]] = Field(..., description="Input data source")
    output: str = Field(..., description="Output data destination")
    dependencies: List[str] = Field(default=[], description="Dependencies on other steps")
    timeout: Optional[int] = Field(default=None, description="Timeout in seconds")


class ReportType(str, Enum):
    """Types of reports that can be generated"""
    EXECUTIVE = "executive"
    OPERATIONAL = "operational"
    COMPLIANCE = "compliance"
    FINANCIAL = "financial"


class Timeframe(BaseModel):
    """Timeframe specification for reports"""
    start_date: date = Field(..., description="Start date")
    end_date: date = Field(..., description="End date")
    granularity: str = Field(default="monthly", description="Time granularity")


class Customization(BaseModel):
    """Report customization options"""
    branding: Optional[str] = Field(default=None, description="Branding information")
    language: str = Field(default="en", description="Report language")
    detail_level: str = Field(default="summary", description="Level of detail")


class ReportParameters(BaseModel):
    """Parameters for report generation"""
    report_type: ReportType = Field(..., description="Type of report to generate")
    timeframe: Timeframe = Field(..., description="Time period for the report")
    stakeholders: List[str] = Field(default=[], description="Target stakeholders")
    metrics: List[str] = Field(default=[], description="Metrics to include")
    format: str = Field(default="json", description="Output format")
    customization: Customization = Field(default_factory=Customization, description="Customization options")
