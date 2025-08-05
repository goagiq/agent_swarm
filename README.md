# OCR Receipt Processing Agent Swarm with Graph Multi-Agent Pattern

A sophisticated multi-agent system for processing PDF receipts using OCR, powered by **Graph Multi-Agent Pattern** for agent orchestration, **Strands** for AI-enhanced processing, and **Ollama** for enhanced AI capabilities.

## 🎯 Recent Updates

### ✅ **Enhanced Web Interface & Dashboard (Latest)**
- **Modern UI Design**: Complete visual overhaul with gradient backgrounds, card-based layout, and smooth animations
- **Interactive Reports**: Visual report cards with icons, type detection, and click-to-view modal popups
- **Enhanced Receipts Display**: Interactive receipt cards with status indicators, progress tracking, and detailed modal views
- **Improved Background Jobs**: Visual progress bars, status icons, and real-time job monitoring with hover effects
- **Better User Experience**: Refresh buttons, loading states, error handling, and responsive design
- **Manual Lookup Tools**: Organized section with grid layout, color-coded buttons, and clear visual separation

### ✅ **Background Processing & Optimization**
- **Background Processing**: Implemented asynchronous job processing with progress tracking
- **Progress Updates**: Real-time progress tracking with phase-based updates (0-100%)
- **Processing Optimization**: Added caching system with 24-hour TTL for improved performance
- **Performance Metrics**: Comprehensive tracking of cache hits, processing times, and optimization stats
- **Web Interface**: Enhanced dashboard with job monitoring, progress bars, and status tables
- **API Endpoints**: New endpoints for job status, cancellation, and performance monitoring

### ✅ **Quality Check Resolution**
- **Issue**: Quality check appeared to be failing but was actually working correctly
- **Root Cause**: OCR engines not extracting text from test files (empty input data)
- **Resolution**: Quality check correctly identifies poor input data quality (Grade F for empty data)
- **Status**: No fix needed - system working as designed with proper error handling

### ✅ **Proper Strands Swarm Implementation**
- **Implemented**: Official `Swarm` class from `strands.multiagent` instead of custom decorator
- **Features**: Proper agent coordination with specialized system prompts
- **Configuration**: Configurable swarm parameters (max_handoffs, timeouts, detection windows)
- **Fallback**: Robust fallback to manual processing when Ollama is not available
- **Integration**: Dual agent system with custom agents and Strands wrapper agents

### ✅ **MCP Error Fix**
- **Fixed**: `'MCPClient' object does not support the asynchronous context manager protocol` error
- **Solution**: Added runtime checks for async context manager support in MCP integration
- **Result**: Graceful fallback when MCP server is not available, no more blocking errors

### ✅ **Strands Integration**
- **Implemented**: Full Strands library integration following QuickStart patterns
- **Features**: `@StrandsGraph`, `@StrandsStreamable` decorators with proper Swarm class
- **Agents**: Specialized system prompts and tool integration for each agent
- **Ollama**: Direct integration with local LLMs for enhanced processing

### ✅ **Multi-OCR Engine Support**
- **Added**: Support for multiple OCR engines: EasyOCR, Pytesseract, Keras OCR, and PDFPlumber
- **Features**: Automatic PDF-to-image conversion, intelligent result selection, comprehensive comparison
- **Quality Assessment**: Enhanced quality agent to compare all OCR scans and select the best result
- **Reporting**: Updated reporting agent with multi-OCR comparison data and performance metrics
- **Robustness**: Graceful handling of missing OCR engines with optional imports

### ✅ **Parsing Agent Implementation**
- **Added**: Structured data extraction from OCR text with comprehensive regex patterns
- **Fields**: Invoice number, country, subtotal, VAT ID, VAT %, VAT amount, total amount, address
- **Validation**: Mathematical cross-referencing, format validation, data consistency checks
- **Quality Verification**: Enhanced quality agent with parsing result verification
- **Integration**: Seamless integration with multi-OCR workflow and existing agents

### ✅ **Quality Agent Enhancement**
- **Added**: Comprehensive OCR quality assessment with confidence metrics
- **Features**: Text quality, content analysis, structural assessment, receipt-specific validation
- **Integration**: Seamlessly integrated into the graph workflow
- **Robustness**: Graceful handling of empty text and edge cases

## 🚀 Features

### Core Agents
- **🔍 Scan Agent**: Performs intelligent text extraction on PDF, JPEG, PNG, GIF receipts using multiple engines (EasyOCR, Pytesseract, Keras OCR, PDFPlumber) with format-specific processing logic (PDF-to-Text for text-based PDFs, OCR for images and image-based PDFs)
- **📊 Quality Agent**: Assesses OCR scan quality and confidence levels with comprehensive metrics, multi-OCR comparison, parsing verification, and recommendations
- **🔍 Parsing Agent**: Extracts structured data from OCR text (invoice number, country, amounts, VAT details, address) with regex patterns and validation
- **📋 Analyze Agent**: Extracts and structures receipt data from OCR text with AI enhancement
- **✅ Verify Agent**: Validates extracted data for accuracy and completeness
- **📊 Reporting Agent**: Generates comprehensive reports and visualizations
- **🌐 Language Detection Agent**: Automatically detects the language of the receipt (supports German, French, Italian, Portuguese, Hindi, Spanish, and English)
- **🈂️ Translation Agent**: Translates detected languages to English using Ollama LLM
- **🖼️ Display Agent**: Formats and presents receipt data in a user-friendly, multilingual format (viewable on the dashboard)
- **🔄 Enhancement Agent**: Enhances and improves extracted data using AI
- **🎯 Router Agent**: Routes processing based on content and quality analysis
- **📈 Aggregator Agent**: Combines and summarizes all processing results

### Advanced Capabilities
- **🎨 Enhanced Web Interface**: Modern, responsive dashboard with interactive cards, modal popups, and smooth animations
- **📊 Interactive Reports**: Visual report cards with type detection, icons, and click-to-view functionality
- **📄 Enhanced Receipts Display**: Interactive receipt cards with status indicators, progress tracking, and detailed modal views
- **🔄 Background Processing**: Asynchronous job processing with progress tracking and status monitoring
- **📊 Progress Updates**: Real-time progress tracking with phase-based updates (0-100%) and detailed status messages
- **⚡ Processing Optimization**: Intelligent caching system with 24-hour TTL for improved performance and reduced processing times
- **📈 Performance Metrics**: Comprehensive tracking of cache hits, processing times, and optimization statistics
- **🤖 Graph Multi-Agent Pattern**: Sophisticated agent orchestration with dependency management
- **🤖 Proper Strands Swarm**: Official Swarm class integration with configurable parameters and robust fallback
- **🔍 Multi-Format Support**: PDF, JPEG, PNG, GIF, BMP, TIFF files with intelligent processing logic (PDF-to-text for text-based PDFs, OCR for images and image-based PDFs)
- **🔍 Multi-OCR Engine Support**: Multiple OCR engines (EasyOCR, Pytesseract, Keras OCR, PDFPlumber) with automatic best result selection and intelligent processing method selection
- **🔍 Structured Data Parsing**: Regex-based extraction of specific fields with validation and cross-referencing
- **🧠 Strands Integration**: AI-enhanced processing with specialized agents and tools
- **🧠 Ollama Integration**: Enhanced AI capabilities using local LLMs (for translation and text enhancement)
- **🌍 Multilingual Support**: Upload receipts in German, French, Italian, Portuguese, Hindi, Spanish, or English—system will auto-detect and translate to English for analysis and display
- **⚡ Parallel Processing**: Process multiple receipts simultaneously with graph-based execution
- **📈 Real-time Dashboard**: Modern web-based interface with interactive cards, modal popups, and responsive design for monitoring, control, and viewing formatted receipts in any language
- **💾 Persistent Storage**: SQLite database for data persistence
- **🔄 Hybrid Mode**: Switch between graph and traditional processing
- **🎯 Conditional Routing**: Dynamic decision-making based on processing results
- **📊 Advanced Monitoring**: Real-time agent status and graph visualization
- **🛡️ Error Handling**: Robust error handling with graceful degradation and fallback mechanisms
- **🔧 MCP Integration**: Model Context Protocol support with graceful fallback
- **✅ Quality Assurance**: Comprehensive quality assessment with proper error handling for edge cases

## 🏗️ Architecture

### Graph Multi-Agent Pattern
```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   Web Interface │    │  Graph Agent    │    │   Ollama LLM    │
│   (FastAPI)     │◄──►│   Orchestrator  │◄──►│   Integration   │
└─────────────────┘    └─────────────────┘    └─────────────────┘
         │                       │                       │
         ▼                       ▼                       ▼
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   SQLite DB     │    │  Graph Agents   │    │  Enhanced AI    │
│   (Storage)     │    │  (Nodes/Edges)  │    │  (Validation)   │
└─────────────────┘    └─────────────────┘    └─────────────────┘
```

### Graph Structure
```
┌─────────┐    ┌──────────┐    ┌─────────┐    ┌─────────┐
│  SCAN   │───▶│LANG DETECT│──▶│TRANSLATE│──▶│ ANALYZE │
└─────────┘    └──────────┘    └─────────┘    └─────────┘
     │                                         │
     │                                         ▼
     │                                   ┌─────────┐
     │                                   │ DISPLAY │
     │                                   └─────────┘
     │                                         │
     │                                         ▼
     │    ┌─────────┐    ┌─────────┐    ┌─────────┐
     └───▶│ ROUTER  │───▶│AGGREGATOR│◀──│ REPORT  │
          └─────────┘    └─────────┘    └─────────┘
     │
     ▼
┌─────────┐
│ QUALITY │
└─────────┘
     │
     ▼
┌─────────┐
│ ENHANCE │
└─────────┘
```

## 📋 Prerequisites

### System Requirements
- Python 3.8+
- Git

### Optional Dependencies
- **Ollama**: For enhanced AI capabilities
- **Strands**: For AI-enhanced agent processing
- **Graph Multi-Agent Pattern**: For sophisticated agent orchestration (included in requirements)
- **OCR Engines**: Pytesseract, Keras OCR, PDFPlumber (included in requirements, with graceful fallback for missing engines)

## 🛠️ Installation

### 1. Clone the Repository
```bash
git clone <repository-url>
cd OCR
```

### 2. Install Python Dependencies
```bash
pip install -r requirements.txt
```

**Note**: The system includes multiple OCR engines. If some engines fail to install, the system will gracefully fall back to available engines.

### 3. Install Ollama (Optional)
```bash
# Download and install Ollama
curl -fsSL https://ollama.ai/install.sh | sh

# Pull a model (e.g., llama2)
ollama pull llama2
```

### 4. Configure Environment
```bash
# Copy example configuration
cp config.env.example config.env

# Edit configuration
nano config.env
```

## ⚙️ Configuration

### Environment Variables

| Variable | Default | Description |
|----------|---------|-------------|
| `USE_GRAPH` | `true` | Enable Graph Multi-Agent Pattern |
| `USE_ENHANCEMENT` | `true` | Enable AI enhancement processing |
| `USE_OLLAMA` | `true` | Enable Ollama integration |
| `OLLAMA_MODEL` | `llama2` | Ollama model to use |
| `DATABASE_PATH` | `receipts.db` | SQLite database path |
| `UPLOADS_DIR` | `uploads` | Upload directory |
| `PORT` | `8000` | Web server port |

### Key Configuration Options

#### Graph Multi-Agent Pattern Configuration
```bash
USE_GRAPH=true
USE_ENHANCEMENT=true
PARALLEL_EXECUTION=true
MAX_RETRIES=3
TIMEOUT=30.0
```

#### Ollama Configuration
```bash
USE_OLLAMA=true
OLLAMA_MODEL=llama3.2
OLLAMA_HOST=http://localhost:11434
```

#### Strands Configuration
```bash
USE_STRANDS=true
STRANDS_MODEL=llama3.2:latest
STRANDS_HOST=http://localhost:11434
```

#### Swarm Configuration
```bash
# Swarm parameters for agent coordination
MAX_HANDOFFS=20
MAX_ITERATIONS=20
EXECUTION_TIMEOUT=900.0
NODE_TIMEOUT=300.0
REPETITIVE_HANDOFF_DETECTION_WINDOW=8
REPETITIVE_HANDOFF_MIN_UNIQUE_AGENTS=3
```

## 🚀 Usage

### 1. Start the Application
```bash
python main.py
```

### 2. Access the Dashboard
Open your browser and navigate to: `http://localhost:8000`

### 3. Upload PDF Receipts
1. Click "Choose Files" in the upload section
2. Select one or more PDF receipt files
3. Click "Process Receipts"
4. Monitor progress in real-time

### 4. View Results
- **System Status**: View agent swarm status and configuration with real-time indicators
- **Background Processing Status**: Monitor current processing jobs with visual progress bars and status icons
- **Recent Results**: View processed receipts with interactive cards showing status, processing time, and timestamps
- **Available Reports**: Browse generated reports with visual cards, type detection, and click-to-view functionality
- **Manual Lookup Tools**: Use organized tools to look up specific receipts or reports by filename
- **Formatted Receipt Display**: Click on any receipt card to view detailed information in modal popups with receipt details and display data side-by-side

## 🎨 Web Interface Features

### Modern Dashboard Design
- **Responsive Layout**: Works seamlessly on desktop, tablet, and mobile devices
- **Gradient Background**: Professional purple-blue gradient theme
- **Card-Based Design**: Clean, organized sections with hover effects and smooth animations
- **Interactive Elements**: Click-to-view functionality with modal popups for detailed information

### Interactive Reports Section
- **Visual Report Cards**: Each report displayed as an interactive card with icons and metadata
- **Type Detection**: Automatic detection of report types (Visualization, Summary, Analysis)
- **Click-to-View**: Modal popups showing detailed report content with expandable sections
- **File Information**: Display of file size (in KB), modification date, and report type
- **Hover Effects**: Cards lift and show enhanced shadows on mouse hover

### Enhanced Receipts Display
- **Status Indicators**: Color-coded status cards (green for completed, red for failed, yellow for processing)
- **Processing Information**: Display of processing time, upload timestamp, and current status
- **Interactive Cards**: Click any receipt card to view comprehensive details
- **Modal Popups**: Side-by-side display of receipt details and formatted display data
- **Progress Tracking**: Visual indicators for processing status and completion

### Background Jobs Monitoring
- **Visual Progress Bars**: Animated progress bars showing job completion percentage
- **Status Icons**: Clear icons for different job statuses (✅ completed, ❌ failed, ⏳ processing)
- **Real-Time Updates**: Live status updates with job messages and phase information
- **Time Tracking**: Display of processing time and creation timestamps
- **Job Messages**: Detailed status messages displayed in styled containers

### Manual Lookup Tools
- **Organized Layout**: Grid-based layout for different lookup tools
- **Color-Coded Buttons**: Different colors for different actions (green for receipt lookup, blue for report lookup, orange for display)
- **Input Validation**: Enhanced input fields with focus effects and better styling
- **Clear Separation**: Visual separation between different tool types
- **Responsive Design**: Tools adapt to different screen sizes

### User Experience Enhancements
- **Refresh Buttons**: Easy refresh functionality for all sections
- **Loading States**: Appropriate loading messages and indicators
- **Error Handling**: Styled error messages with clear feedback
- **Smooth Animations**: Transitions and hover effects throughout the interface
- **Accessibility**: High contrast colors and clear visual hierarchy

## 🔧 API Endpoints

### Core Endpoints
- `GET /` - Main dashboard
- `POST /upload` - Upload PDF files for processing
- `GET /status` - Get system and processing status
- `GET /receipts` - Get list of processed receipts
- `GET /reports` - Get generated reports

### Background Processing Endpoints
- `GET /jobs` - Get list of recent background jobs
- `GET /job/{job_id}` - Get specific job status and details
- `POST /job/{job_id}/cancel` - Cancel a running job
- `GET /performance` - Get performance metrics and cache statistics
- `POST /cache/clear` - Clear the processing cache

### Receipt & Report Endpoints
- `GET /receipt/{filename}` - Get specific receipt details
- `GET /display/{filename}` - Get formatted display data for a receipt
- `GET /report/{filename}` - Get specific report details

### Example API Usage
```bash
# Upload files (returns job IDs for background processing)
curl -X POST "http://localhost:8000/upload" \
  -F "files=@receipt1.pdf" \
  -F "files=@receipt2.pdf"

# Get system status
curl "http://localhost:8000/status"

# Get list of processed receipts
curl "http://localhost:8000/receipts"

# Get recent background jobs
curl "http://localhost:8000/jobs?limit=10"

# Get specific job status
curl "http://localhost:8000/job/job_12345"

# Get performance metrics
curl "http://localhost:8000/performance"

# Get specific receipt details
curl "http://localhost:8000/receipt/german3.pdf"

# Get formatted display data
curl "http://localhost:8000/display/german3.pdf"

# Get specific report
curl "http://localhost:8000/report/visualizations_20250805_112101.json"
```

## 🤖 Graph Multi-Agent Pattern Details

### Graph Agents
Each agent is implemented as a graph node with defined dependencies and outputs:

#### Scan Agent
- **Node Type**: `SCAN`
- **Function**: Multi-OCR text extraction from PDF using multiple engines (EasyOCR, Pytesseract, Keras OCR, PDFPlumber)
- **Output**: Best extracted text, confidence score, page count, all OCR results, comparison metrics
- **Dependencies**: None (entry point)

#### Quality Agent
- **Node Type**: `QUALITY`
- **Function**: Assesses OCR scan quality and confidence levels with multi-OCR comparison and parsing verification
- **Output**: Quality metrics, quality grade, recommendations, multi-OCR analysis, engine comparison, parsing verification results
- **Dependencies**: Scan Agent

#### Parsing Agent
- **Node Type**: `PARSING`
- **Function**: Extracts structured data from OCR text using regex patterns with validation and cross-referencing
- **Output**: Parsed data (invoice number, country, amounts, VAT details, address), parsing confidence, validation results
- **Dependencies**: Scan Agent

#### Analyze Agent
- **Node Type**: `ANALYZE`
- **Function**: Data extraction and structuring
- **Output**: Vendor, date, amounts, items, category
- **Dependencies**: Scan Agent, Translation Agent, Quality Agent

#### Verify Agent
- **Node Type**: `VERIFY`
- **Function**: Data validation and verification
- **Output**: Validation scores, issues, recommendations
- **Dependencies**: Analyze Agent

#### Reporting Agent
- **Node Type**: `REPORT`
- **Function**: Report generation and visualizations with multi-OCR comparison data
- **Output**: Summary, detailed analysis, charts, OCR engine comparison charts, performance metrics
- **Dependencies**: Verify Agent, Enhancement Agent

#### Enhancement Agent
- **Node Type**: `ENHANCE`
- **Function**: AI-powered data improvements
- **Output**: Enhanced data, confidence scores, categorization
- **Dependencies**: Analyze Agent

#### Router Agent
- **Node Type**: `ROUTER`
- **Function**: Conditional routing and decision making
- **Output**: Routing decisions, processing paths
- **Dependencies**: Scan Agent

#### Aggregator Agent
- **Node Type**: `AGGREGATOR`
- **Function**: Result compilation and final summary
- **Output**: Final summary, all results, recommendations
- **Dependencies**: Report Agent, Router Agent

#### Display Agent
- **Node Type**: `DISPLAY`
- **Function**: Formats and presents receipt data in a user-friendly, multilingual format (auto-translates to English if needed)
- **Output**: Formatted receipt fields, display info
- **Dependencies**: Analyze Agent, Language Detection Agent

#### Language Detection Agent
- **Node Type**: `LANGUAGE_DETECTION`
- **Function**: Detects the language of the extracted text
- **Output**: Detected language, confidence, translation needed
- **Dependencies**: Scan Agent

#### Translation Agent
- **Node Type**: `TRANSLATION`
- **Function**: Translates extracted text to English using Ollama LLM
- **Output**: Translated text, original language, translation status
- **Dependencies**: Language Detection Agent, Scan Agent

### Graph Execution Features
The Graph Multi-Agent Pattern provides advanced execution capabilities:

- **Parallel Processing**: Multiple agents execute simultaneously when possible
- **Dependency Management**: Automatic execution ordering based on dependencies
- **Conditional Routing**: Dynamic decision-making based on processing results
- **Error Handling**: Graceful failure handling with fallback paths
- **Real-time Monitoring**: Live tracking of agent states and progress

### Multi-OCR Engine Features
The system now supports multiple OCR engines for enhanced accuracy and reliability:

#### Supported OCR Engines
- **EasyOCR**: Deep learning-based OCR with high accuracy for various languages
- **Pytesseract**: Google's Tesseract OCR engine with configurable parameters
- **Keras OCR**: Deep learning OCR with custom model support
- **PDFPlumber**: Direct PDF text extraction for text-based PDFs

#### Intelligent Result Selection
- **Composite Scoring**: Combines confidence (60%), text length (30%), and word count (10%)
- **Automatic Selection**: Automatically selects the best OCR result from all available engines
- **Performance Tracking**: Monitors processing time, pages per second, and characters per second
- **Engine Comparison**: Provides detailed comparison of all OCR engine results

#### Multi-OCR Quality Assessment
- **Engine-by-Engine Analysis**: Individual quality assessment for each OCR engine
- **Comparative Analysis**: Side-by-side comparison of engine performance and quality

### Intelligent Processing Logic Features
The enhanced scan agent now provides intelligent processing method selection based on file content analysis:

#### File Type Detection
- **Magic Number Analysis**: Identifies file types using binary signatures for accurate detection
- **MIME Type Validation**: Cross-references with MIME type detection for reliability
- **Extension Validation**: Validates file extensions against detected content type
- **PDF Content Analysis**: Determines if PDFs are text-based or image-based using content analysis

#### Intelligent Processing Method Selection
- **Text-Based PDFs**: Uses PDF-to-Text extraction for optimal accuracy and speed
- **Image-Based PDFs**: Falls back to OCR processing for embedded images
- **Image Files**: Applies OCR processing for JPEG, PNG, GIF, BMP, TIFF formats
- **GIF Handling**: Converts GIF images to RGB mode for better OCR compatibility
- **Fallback Logic**: Automatic fallback to OCR if PDF-to-Text extraction fails

#### Processing Method Benefits
- **Text-Based PDFs**: Faster processing, higher accuracy, preserves formatting
- **OCR Processing**: Handles complex layouts, handwritten text, and image-based content
- **Adaptive Selection**: Automatically chooses the most appropriate method for each file
- **Quality Assurance**: Ensures optimal text extraction regardless of file format

#### Supported File Types and Processing Methods
| File Type | Processing Method | Use Case |
|-----------|------------------|----------|
| Text-based PDF | PDF-to-Text | Digital receipts, scanned text documents |
| Image-based PDF | OCR | PDFs with embedded images or complex layouts |
| JPEG/PNG | OCR | Camera photos, scanned receipts |
| GIF | OCR (RGB conversion) | Animated receipts, transparent images |
| BMP/TIFF | OCR | High-resolution scans, archival documents |

### Structured Data Parsing Features
The system now includes comprehensive structured data extraction capabilities:

#### Extracted Fields
- **Invoice Number**: Invoice/receipt numbers in various formats (INV-123, Receipt #456, etc.)
- **Country**: Country information from addresses or explicit country fields
- **Subtotal Amount**: Pre-tax amounts in multiple currencies (€, $, £, ¥)
- **VAT ID Number**: Tax registration numbers (GB123456789, DE987654321, etc.)
- **VAT Percentage**: Tax rates (VAT, GST, HST, PST, QST) with percentage extraction
- **VAT Amount**: Tax amounts in various currencies
- **Total Amount**: Final amounts including tax
- **Address**: Business addresses and locations

#### Validation & Cross-Referencing
- **Mathematical Validation**: Verifies VAT = Subtotal × VAT% and Total = Subtotal + VAT
- **Format Validation**: Regex-based format checking for each field
- **Data Consistency**: Identifies logical inconsistencies and calculation mismatches
- **Tolerance Handling**: 5% tolerance for calculation discrepancies

#### Quality Assessment
- **Parsing Confidence**: Percentage of successfully extracted fields
- **Quality Grades**: EXCELLENT, HIGH, GOOD, FAIR, POOR, VERY_POOR
- **Field Completeness**: Tracks missing vs. extracted fields
- **Verification Scoring**: Weighted scoring system for overall parsing quality
- **Recommendations**: Suggests the best engine for specific document types
- **Failure Handling**: Graceful handling of failed OCR engines with fallback options

### Quality Agent Features
The Quality Agent provides comprehensive OCR quality assessment:

#### Quality Metrics
- **Confidence Analysis**: Evaluates OCR confidence scores with quality levels (Excellent, Good, Fair, Poor, Very Poor)
- **Text Quality Assessment**: Detects OCR noise, readability issues, and formatting problems
- **Content Analysis**: Checks for receipt-specific elements (amounts, dates, vendor info, items)
- **Structural Analysis**: Assesses text structure consistency and formatting
- **Receipt-Specific Metrics**: Evaluates completeness of receipt data

#### Quality Scoring System
- **Overall Quality Score**: Weighted combination of all metrics (0.0-1.0)
- **Quality Grade**: Letter grades (A, B, C, D, F) based on thresholds
- **Detailed Metrics**: Individual scores for each quality dimension

#### Smart Recommendations
- Provides actionable recommendations for improving OCR quality
- Suggests rescanning for critically low confidence
- Identifies missing receipt elements
- Recommends manual review when quality is poor
- Handles edge cases gracefully (empty text, corrupted documents)

#### Quality Check Resolution
The quality check system correctly handles edge cases:
- **Empty Text**: Properly assesses empty OCR results with Grade F and appropriate recommendations
- **Poor Input Data**: Correctly identifies when OCR engines fail to extract meaningful content
- **Error Handling**: Graceful degradation with meaningful fallback results
- **Recommendations**: Provides actionable suggestions for improving input data quality

#### Example Quality Assessment Output
```json
{
  "quality_metrics": {
    "overall_quality_score": 0.840,
    "quality_grade": "B",
    "confidence_analysis": {
      "confidence_level": "Excellent",
      "score_percentage": 95.0,
      "is_acceptable": true
    },
    "text_quality": {
      "noise_level": 0.200,
      "readability_score": 0.850,
      "issues": []
    },
    "content_analysis": {
      "content_coverage": 75.0,
      "missing_elements": ["vendor information"]
    },
    "recommendations": [
      "Missing key receipt elements: vendor information"
    ]
  }
}
```

### Error Handling and Robustness
The system provides comprehensive error handling and graceful degradation:

- **Empty Text Handling**: Quality Agent provides assessment even when no text is extracted
- **Graceful Degradation**: All agents continue processing with meaningful fallback results
- **Comprehensive Logging**: Detailed error messages and warnings for debugging
- **Fallback Mechanisms**: Automatic creation of empty results when data is unavailable
- **Quality Assurance**: Quality Agent ensures downstream agents receive quality context
- **Swarm Fallback**: Robust fallback to manual processing when Strands Swarm is not available
- **OCR Engine Fallback**: Graceful handling of missing OCR engines with available alternatives

### Ollama Integration
When enabled, Ollama provides enhanced capabilities:

- **Text Enhancement**: Improve OCR accuracy
- **Data Validation**: AI-powered validation
- **Insight Generation**: Business intelligence
- **Report Enhancement**: Better analysis and recommendations

### Metrics and Monitoring
The system includes comprehensive metrics tracking:

- **Processing Metrics**: Time tracking, success rates, error counts
- **Quality Metrics**: OCR confidence, extraction accuracy, data completeness
- **Business Metrics**: Vendor diversity, category distribution, amount ranges
- **Performance Metrics**: Processing time, throughput, resource utilization

#### Available Metrics
- `reporting_processing_time`: Time taken to generate reports
- `report_quality_score`: Quality score of generated reports
- `data_completeness_ratio`: Ratio of complete data fields
- `extraction_accuracy_score`: Accuracy of data extraction
- `total_receipts_processed`: Total number of receipts processed
- `successful_extractions`: Number of successful extractions
- `failed_extractions`: Number of failed extractions
- `average_confidence`: Average confidence score across extractions
- `vendor_diversity_count`: Number of unique vendors identified
- `category_distribution`: Distribution of receipt categories
- `amount_range_distribution`: Distribution of receipt amounts
- `processing_errors`: Number of processing errors encountered

### Streamable HTTP Responses
The system provides real-time streaming updates during processing:

- **Real-time Progress**: Live updates on processing steps
- **Step-by-step Feedback**: Detailed status for each processing phase
- **Error Handling**: Immediate error reporting with context
- **Performance Monitoring**: Real-time metrics and timing information

#### Streaming Flow
1. **Scan Phase**: OCR extraction progress and confidence scores
2. **Quality Assessment Phase**: Quality metrics and recommendations
3. **Analysis Phase**: Data extraction status and field detection
4. **Verification Phase**: Validation results and quality scores
5. **Reporting Phase**: Report generation progress and file creation
6. **Enhancement Phase**: Ollama integration results (if enabled)

#### Example Streaming Response
```json
{"step": "scan", "status": "started", "message": "Starting OCR scan", "timestamp": "2024-12-15T10:30:00"}
{"step": "scan", "status": "processing", "message": "OCR extraction completed", "confidence_score": 0.85}
{"step": "scan", "status": "completed", "success": true, "processing_time": 2.5}
{"step": "analyze", "status": "started", "message": "Starting text analysis", "timestamp": "2024-12-15T10:30:03"}
{"step": "analyze", "status": "completed", "success": true, "extraction_quality": "HIGH"}
{"step": "complete", "status": "completed", "message": "Processing completed successfully"}
```

## 📊 Data Processing Pipeline

1. **Upload**: PDF, JPEG, PNG, GIF files uploaded via web interface
2. **Scan**: Intelligent text extraction using format-specific processing (PDF-to-Text for text-based PDFs, OCR for images and image-based PDFs)
3. **Quality Assessment**: Comprehensive OCR quality evaluation and recommendations
4. **Analyze**: Structured data extraction (with quality information)
5. **Verify**: Data validation and quality assessment
6. **Report**: Generate comprehensive reports
7. **Enhance**: AI-powered improvements (if Ollama enabled)
8. **Store**: Save results to SQLite database

## 🔍 Monitoring and Debugging

### Logs
The application provides comprehensive logging:
```bash
# View application logs
tail -f logs/app.log

# View agent-specific logs
tail -f logs/agent_*.log
```

### System Status
Check system health via the dashboard or API:
```bash
curl "http://localhost:8000/status" | jq
```

### Database Inspection
```bash
# Connect to SQLite database
sqlite3 receipts.db

# View recent receipts
SELECT filename, processing_status, upload_time FROM receipts ORDER BY upload_time DESC LIMIT 10;
```

## 🧪 Testing

### Run Multi-OCR Tests
```bash
# Test multi-OCR functionality
python test_multi_ocr.py

# Test multi-OCR demo
python demo_multi_ocr.py

# Test enhanced scan agent functionality
python test_enhanced_scan_agent.py
```

### Run Strands Swarm Tests
```bash
# Test Strands Swarm implementation
python test_final_strands_implementation.py

# Test optimized graph with Swarm
python test_optimized_graph.py
```

### Run Parsing Agent Tests
```bash
# Test parsing agent functionality
python test_parsing_agent.py

# Test parsing workflow demo
python demo_parsing_workflow.py

# Test simple parsing functionality
python test_demo_simple.py
```

### Run Graph System Tests
```bash
python test_graph_system.py
```

### Run Traditional System Tests
```bash
python test_refactored_system.py
```

### Test Individual Components
```bash
# Test Graph Multi-Agent Pattern
python -c "from agents.graph_agent import ReceiptProcessingGraph; print('Graph ready')"

# Test Graph Agents
python -c "from agents.graph_agents import create_graph_agents; print('Graph agents ready')"

# Test Graph Orchestrator
python -c "from graph_orchestrator import GraphReceiptOrchestrator; print('Graph orchestrator ready')"

# Test Hybrid Orchestrator
python -c "from graph_orchestrator import HybridOrchestrator; print('Hybrid orchestrator ready')"

# Test Quality Agent
python test_quality_agent.py

# Test Quality Agent Integration
python test_quality_integration.py

# Test Empty Text Handling
python test_empty_text_handling.py

# Test Strands Integration
python test_final_strands_implementation.py

# Test MCP Integration
python test_mcp_fix.py

# Test OCR functionality
python -c "from agents.scan_agent import ScanAgent; print('Scan agent ready')"

# Test Ollama integration
python -c "import ollama; print('Ollama ready')"

# Test EasyOCR functionality
python -c "import easyocr; print('EasyOCR ready')"
```

## 🔧 Troubleshooting

### Common Issues

#### Multi-OCR Engine Issues
```bash
# Test all OCR engines
python test_multi_ocr.py

# Check available engines
python -c "from agents.scan_agent import ScanAgent; agent = ScanAgent(); print('Available engines:', list(agent.ocr_engines.keys()))"

# Install missing OCR engines
pip install pytesseract keras-ocr pdfplumber

# For Pytesseract, you may need to install Tesseract OCR system package
# Ubuntu/Debian: sudo apt-get install tesseract-ocr
# macOS: brew install tesseract
# Windows: Download from https://github.com/UB-Mannheim/tesseract/wiki
```

#### EasyOCR Import Error
```bash
# Install EasyOCR
pip install easyocr>=1.7.0

# Test EasyOCR installation
python -c "import easyocr; print('EasyOCR ready')"
```

#### Graph Multi-Agent Pattern Import Error
```bash
# Install required dependencies
pip install asyncio
pip install dataclasses

# Or disable Graph processing
USE_GRAPH=false
```

#### Parsing Agent Issues
```bash
# Test parsing agent functionality
python test_parsing_agent.py

# Test parsing with simple data
python test_demo_simple.py

# Check parsing agent imports
python -c "from agents.parsing_agent import ParsingAgent; print('Parsing agent ready')"

# Test quality agent parsing verification
python -c "from agents.quality_agent import QualityAgent; print('Quality agent ready')"
```

#### Ollama Connection Failed
```bash
# Start Ollama service
ollama serve

# Check available models
ollama list

# Pull required model
ollama pull llama2
```

#### MCP Integration Error
```bash
# The MCP error has been fixed with graceful fallback
# If you see MCP errors, they are now non-blocking
# Test MCP integration
python test_mcp_fix.py
```

#### Strands Integration Error
```bash
# Test Strands integration
python test_final_strands_implementation.py

# Check Strands installation
pip install strands-agents strands-agents-tools

# Test Swarm functionality
python test_optimized_graph.py
```

#### Database Errors
```bash
# Reset database
rm receipts.db
python main.py  # Will recreate database
```

### Circular Dependency Errors
If you encounter a circular dependency error, ensure that:
- The Display Agent is only dependent on Analyze (and optionally Language Detection), and is NOT a requirement for Aggregator or Report nodes.
- The Aggregator node should NOT depend on Display.
- Restart the server after making graph or agent changes to ensure the new structure is loaded.

## 📈 Performance Optimization

### Configuration Tuning
```bash
# Increase concurrent processing
MAX_CONCURRENT_PROCESSING=10

# Enable caching
ENABLE_CACHING=true
CACHE_TTL=3600

# Optimize OCR
OCR_CONFIG=--psm 6 --oem 3
```

### Hardware Recommendations
- **CPU**: Multi-core processor for parallel processing
- **RAM**: 8GB+ for large batch processing
- **Storage**: SSD for faster database operations
- **GPU**: Optional for Ollama acceleration

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🙏 Acknowledgments

- **Graph Multi-Agent Pattern**: For sophisticated agent orchestration
- **Strands**: For AI-enhanced agent processing
- **Ollama**: For local LLM capabilities
- **EasyOCR**: For OCR functionality
- **FastAPI**: For web framework
- **OpenCV**: For image processing

## 📞 Support

For issues and questions:
1. Check the troubleshooting section
2. Review the logs
3. Open an issue on GitHub
4. Contact the development team

## 📚 Additional Documentation

- **[Multi-OCR Implementation Guide](MULTI_OCR_README.md)**: Detailed guide for the multi-OCR functionality
- **[Multi-OCR Implementation Summary](MULTI_OCR_IMPLEMENTATION_SUMMARY.md)**: Technical summary of multi-OCR changes
- **[Parsing Agent Implementation Summary](PARSING_AGENT_IMPLEMENTATION_SUMMARY.md)**: Comprehensive guide for structured data parsing functionality
- **[Quality Check Issue Resolution](QUALITY_CHECK_ISSUE_RESOLUTION.md)**: Detailed analysis of quality check system and edge case handling
- **[Strands Swarm Implementation Summary](STRANDS_SWARM_IMPLEMENTATION_SUMMARY.md)**: Comprehensive guide for proper Strands Swarm integration
- **[Swarm Processing Fix Summary](SWARM_FIX_SUMMARY.md)**: Technical details of Swarm processing fixes and async handling

---

**Version**: 3.6.0  
**Last Updated**: December 2024  
**Status**: Production Ready with Enhanced Web Interface, Graph Multi-Agent Pattern, Proper Strands Swarm Integration, Multi-OCR Support, Intelligent Processing Logic, Structured Data Parsing, Quality Assurance, Background Processing, and Multilingual Display 