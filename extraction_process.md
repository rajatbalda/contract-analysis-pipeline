# Contract Information Extraction Process

## 🔄 **How Information Extraction Works**

### **Two-Stage Process:**

```
📄 Contract File (DOCX/PDF) 
    ↓
┌─────────────────────────────────────────────────────────────────┐
│                    STAGE 1: STRUCTURED EXTRACTION              │
│  ┌─────────────────────────────────────────────────────────┐   │
│  │           StructuredContractExtractor                   │   │
│  │  • Uses REGEX patterns (NO AI)                         │   │
│  │  • Extracts text from DOCX/PDF files                   │   │
│  │  • Identifies sections, dates, amounts, parties        │   │
│  │  • Creates initial structured data dictionary          │   │
│  └─────────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────────┘
    ↓
┌─────────────────────────────────────────────────────────────────┐
│                    STAGE 2: AI ANALYSIS                        │
│  ┌─────────────────────────────────────────────────────────┐   │
│  │         ContractParameterAnalyzer (AI Agent)            │   │
│  │                                                         │   │
│  │  🤖 USES AZURE OPENAI GPT-4o-mini                      │   │
│  │  • Receives raw text + structured data                  │   │
│  │  • Analyzes with AI to extract 17 specific parameters  │   │
│  │  • Provides confidence scores for each parameter       │   │
│  │  • Handles complex reasoning and interpretation         │   │
│  └─────────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────────┘
    ↓
📊 Excel Database with 17 Parameters
```

## 📋 **When AI is Used vs. When It's Not**

### **STAGE 1: NO AI - Regex-Based Extraction**
**What it does:**
- Extracts raw text from DOCX/PDF files
- Uses regex patterns to find:
  - Dates (various formats)
  - Monetary amounts
  - Party names
  - Section headers
  - Basic contract structure

**Example regex patterns:**
```python
# German dates
r"(?:beginnend|ab dem|vom)[^.]*?(\d{1,2}\.\d{1,2}\.\d{2,4})"

# German prices
r"(?:preis|kosten|gebühr|honorar)[^.]*?(\d{1,3}(?:\.\d{3})*(?:,\d{2})?)\s*(?:€|euro|eur)"

# Party names
r"(?:zwischen|between)\s+([^,]+?)\s+(?:und|and)\s+([^,]+)"
```

**Output:** Basic structured data with raw findings

### **STAGE 2: AI-POWERED ANALYSIS**
**What AI does:**
- Takes the raw text + structured data
- Uses Azure OpenAI GPT-4o-mini
- Performs intelligent analysis to extract:
  - Contract type classification
  - Party identification and separation
  - Contract name and description
  - Contact person extraction
  - Service and pricing interpretation
  - Revenue estimation
  - Termination clause analysis
  - Liability interpretation

**AI Prompt Example:**
```
Analyze the following contract and extract the 17 key parameters...

CONTRACT TEXT:
[Full contract text]

EXTRACT THESE 17 PARAMETERS:
1. contract_party_1: First contracting party
2. contract_party_2: Second contracting party
3. contract_type: Type of contract
4. contract_name: Official name/title
5. short_description: Brief description
... (all 17 parameters)

RESPONSE FORMAT (JSON):
{
    "contract_party_1": "string",
    "contract_party_2": "string",
    ...
}
```

## 🎯 **Why This Two-Stage Approach?**

### **Stage 1 (Regex) Benefits:**
- ✅ **Fast**: No API calls needed
- ✅ **Reliable**: Consistent pattern matching
- ✅ **Cost-effective**: No AI costs for basic extraction
- ✅ **Language-agnostic**: Works with German/English patterns

### **Stage 2 (AI) Benefits:**
- ✅ **Intelligent**: Understands context and meaning
- ✅ **Flexible**: Handles various contract formats
- ✅ **Comprehensive**: Extracts complex relationships
- ✅ **Accurate**: High-quality parameter extraction

## 📊 **Current Results**

**From your German contract:**
- **Stage 1**: Found basic dates, amounts, parties
- **Stage 2 (AI)**: Extracted 12/17 parameters with 63% confidence
- **AI Successfully Identified**:
  - Contract type: Framework Contract
  - Parties: SGS Germany GmbH, Samsung Electronics GmbH
  - Dates: 2025-01-01 to 2028-01-01
  - Duration: 36 months (calculated)
  - Services: Detailed pricing structure
  - Termination: 3 months notice
  - Liabilities: Limited to intent/gross negligence

## 🔧 **Technical Details**

**AI Configuration:**
- **Model**: Azure OpenAI GPT-4o-mini
- **Temperature**: 0.1 (low for consistent results)
- **Max Tokens**: 2000
- **Processing Time**: ~5-6 seconds per contract
- **Cost**: Minimal (only for AI analysis stage)

**Fallback System:**
- If AI fails, system falls back to structured data
- Ensures processing continues even with API issues
- Maintains data integrity and reliability
