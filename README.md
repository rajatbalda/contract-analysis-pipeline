# Contract Analysis Pipeline

A focused, AI-powered contract analysis system that extracts 17 key parameters from DOCX and PDF contracts.

## 🚀 **Quick Start Guide**

### 0. Prerequisites & Requirements

Before you start, make sure you have the following installed and configured:

#### **Required Software:**
- **Python 3.8+** - Download from [python.org](https://www.python.org/downloads/)
- **Git** and 
- **PowerShell**

#### **Required APIs & Services:**
- **Azure OpenAI Service** - You need an active Azure subscription with OpenAI access
  - Create an Azure account at [azure.microsoft.com](https://azure.microsoft.com/)
  - Deploy an OpenAI resource in Azure Portal
  - Get your API key and endpoint from the Azure OpenAI service

#### **What You'll Need from Azure OpenAI:**
1. **API Key** - Your authentication key
2. **Endpoint URL** - Your Azure OpenAI service endpoint
3. **Model Name** - Usually `gpt-4o-mini` (recommended for cost-effectiveness)
4. **API Version** - `2024-02-15-preview` (current version)

#### **Required Python Packages:**
All packages are listed in `requirements.txt` and will be installed automatically:


### 1. Download & Setup
```bash
# Clone the repository
git clone https://github.com/yourusername/contract-analyzer.git
cd contract-analyzer

# Install Python dependencies
pip install -r requirements.txt
```

### 2. Configure Azure OpenAI
```bash
# Copy the environment template
copy env.example and save it as .env file

# Edit .env file with your Azure OpenAI credentials
# You need to get these from your Azure OpenAI service:
AZURE_OPENAI_API_KEY=your_actual_api_key_here
AZURE_OPENAI_ENDPOINT=https://your-resource.openai.azure.com/
AZURE_OPENAI_API_VERSION=2024-02-15-preview
AZURE_OPENAI_MODEL=gpt-4o-mini
```

### 3. Run Your First Analysis
```bash

**📁 Important:** Always save your contract files in the `upload/` folder before analyzing them.

# Open PowerShell and navigate to the project folder
cd "C:\path\to\your\contract-analyzer"

# analyze the example contract
python enhanced_contract_pipeline.py "upload\Beispielvertrag.pdf"

# analyze any other contract file (save it in the upload folder first)
python enhanced_contract_pipeline.py "upload\your_contract.docx"
```

### 4. View Results
```bash
# View the database
python view_database.py view

# Export to CSV
python export_database.py
```

## 🎯 **What This System Does**

1. **Extracts text** from DOCX and PDF contract files
2. **Analyzes with AI** using Azure OpenAI to extract 17 specific parameters
3. **Stores results** in an Excel database for easy management
4. **Exports data** to CSV for analysis and reporting

Solution Architecture

```
┌─────────────────┐    ┌──────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   Contract      │    │   Python ETL     │    │   Excel         │    │   Business      │
│   Files          ──▶    Pipeline         ──▶    Database       ──▶    Intelligence   
│                 │    │                  │    │                 │    │                 │
│ • DOCX/PDF      │    │ • Azure OpenAI   │    │ • 17 Parameters │    │ • CSV Export    │
│ • German/EN     │    │ • Text Extract   │    │ • Audit Trail   │    │ • Analysis      │
│ • Multi-format  │    │ • AI Analysis    │    │ • Structured    │    │ • Reporting     │
└─────────────────┘    └──────────────────┘    └─────────────────┘    └─────────────────┘
                                │                        │
                                ▼                        ▼
                       ┌──────────────────┐    ┌─────────────────────┐
                       │   Text Storage   │    │   Parameter         │
                       │   (Extracted)    │    │   Tracking          │
                       │                  │    │                     │
                       │ • Raw text       │    │ • Confidence scores │
                       │ • Structured     │    │ • Extraction logs   │
                       │ • Cleaned        │    │ • Error handling    │
                       └──────────────────┘    └─────────────────────┘
```

## 📋 **The 17 Parameters Extracted**

1. **Contract ID** - Auto-generated unique identifier
2. **File Name** - Original filename
3. **File Path** - Full file path
4. **Contract Party 1** - First contracting party
5. **Contract Party 2** - Second contracting party
6. **Contract Type** - Type of contract (e.g., Framework Contract)
7. **Contract Name** - Official contract name/title
8. **Short Description** - Brief description of contract purpose
9. **Contract Number** - Contract reference number
10. **Contact Person 1** - Contact for first party
11. **Contact Person 2** - Contact for second party
12. **Start Date** - Contract start date
13. **End Date** - Contract end date
14. **Duration in Months** - Calculated contract duration
15. **Services and Prices** - Detailed services and pricing
16. **Potential Revenue** - Estimated contract value
17. **Termination** - Termination clauses and notice periods
18. **Liabilities** - Liability limitations and caps
19. **Extract Date** - Date of analysis

## 🚀 **Quick Start**

### 1. Setup
```bash
# Install dependencies
pip install -r requirements.txt

# Set up Azure OpenAI credentials in .env file
AZURE_OPENAI_API_KEY=your_key_here
AZURE_OPENAI_ENDPOINT=your_endpoint_here
AZURE_OPENAI_API_VERSION=2024-02-15-preview
AZURE_OPENAI_MODEL=gpt-4o-mini
```

### 2. Process a Contract
```bash
# Process any contract file
python contract_pipeline.py "path/to/your/contract.docx"
python contract_pipeline.py "path/to/your/contract.pdf"
```

### 3. View Results
```bash
# View database contents
python view_database.py view

# Export to CSV
python export_database.py
```

## 📁 **File Structure**

```
Contract Analyzer/
├── contract_pipeline.py          # Main pipeline script
├── view_database.py              # Database viewer
├── export_database.py            # CSV export utility
├── requirements.txt              # Python dependencies
├── contract_database.xlsx        # Excel database
├── upload/                       # Place contracts here
│   ├── contract1.docx
│   └── contract2.pdf
└── src/
    ├── agents/
    │   └── contract_parameter_analyzer.py  # AI analysis agent
    ├── utils/
    │   ├── azure_client.py                 # Azure OpenAI client
    │   ├── contract_database.py            # Excel database manager
    │   ├── ingestion.py                    # DOCX/PDF text extraction
    │   └── structured_extractor.py         # Initial data extraction
    └── models/
        └── base_models.py                  # Basic data models
```

## 🔧 **How It Works**

1. **Text Extraction**: Reads text from DOCX/PDF files
2. **Structured Extraction**: Uses regex patterns to identify key sections
3. **AI Analysis**: Azure OpenAI analyzes the contract and extracts 17 parameters
4. **Database Storage**: Results stored in Excel with full audit trail
5. **Export**: Data can be exported to CSV for analysis

## 🤖 **AI Analysis Agent Process**

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                        AI CONTRACT ANALYSIS AGENT                           │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                             │
│   INPUT: Contract Text + Structured Data                                    │
│     ├─ Raw contract text (DOCX/PDF extracted)                               │
│     └─ Pre-extracted structured data (regex patterns)                       │
│                                                                             │
│   AI PROCESSING (Azure OpenAI GPT-4o-mini):                                 │
│     ├─ System Prompt: "Legal contract analysis expert"                      │
│     ├─ Temperature: 0.1 (low for consistency)                               │
│     ├─ Max Tokens: 2000                                                     │
│     └─ JSON Response Format Required                                        │
│                                                                             │
│   PARAMETER EXTRACTION (17 Key Parameters):                                 │
│     ├─ Contract Parties (2)                                                 │
│     ├─ Contract Details (Type, Name, Number, Description)                   │
│     ├─ Contact Persons (2)                                                  │
│     ├─ Dates (Start, End, Duration)                                         │
│     ├─ Financial (Services, Prices, Revenue)                                │
│     ├─ Legal (Termination, Liabilities)                                     │
│     └─ Metadata (Extract Date, Confidence Scores)                           │
│                                                                             │
│   VALIDATION & FALLBACK:                                                    │
│     ├─ Primary: AI-extracted values                                         │
│     ├─ Fallback: Structured data extraction                                 │
│     ├─ Confidence scoring per parameter                                     │
│     └─ Error handling with graceful degradation                             │
│                                                                             │
│   OUTPUT: Structured JSON with 17 parameters + confidence scores            │
│                                                                             │
└─────────────────────────────────────────────────────────────────────────────┘
```

## 📊 **Example Output**

```
Contract Summary:
- Contract ID: CONTRACT_Rahmenvertrag_SGS_Sa_20251016_123548
- Contract Type: Framework Contract
- Contract Name: Rahmenvertrag
- Party 1: SGS Germany GmbH
- Party 2: Samsung Electronics GmbH
- Start Date: 2025-01-01
- End Date: 2028-01-01
- Duration: 36 months
- Potential Revenue: Variable based on individual orders
- Confidence Score: 0.63
- Parameters Extracted: 12/19
```

## 🛠️ **Requirements**

- Python 3.8+
- Azure OpenAI API access
- Required packages listed in `requirements.txt`

## 📈 **Performance**

- **Processing Time**: ~5-6 seconds per contract
- **Success Rate**: High accuracy with AI analysis
- **File Support**: DOCX, PDF, TXT
- **Languages**: Works with German and English contracts

## 🔍 **Database Management**

The system creates an Excel database (`contract_database.xlsx`) with:
- **Contracts Sheet**: All contract data with 17 parameters
- **Parameters Sheet**: Detailed parameter tracking with confidence scores

Use `view_database.py` to browse contracts and `export_database.py` to create CSV exports for analysis.

## 🔒 **Security & Privacy**

### ✅ **Safe to Upload Publicly**
- No hardcoded API keys or secrets in the code
- All credentials are stored in `.env` file (excluded from git)
- Only placeholder values in example files

### ⚠️ **Important Security Notes**
- **Never commit your `.env` file** - it contains your Azure OpenAI API key
- **Keep your API keys secure** - they provide access to your Azure OpenAI service
- **Monitor your API usage** - Azure OpenAI charges per token usage
- **Review extracted data** - contracts may contain sensitive information

### 🛡️ **Best Practices**
- Use environment variables for all sensitive data
- Regularly rotate your API keys
- Monitor your Azure OpenAI usage and costs
- Consider data privacy regulations (GDPR, etc.) when processing contracts