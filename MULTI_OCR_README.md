# Multi-OCR Receipt Processing System

This enhanced OCR system now supports multiple OCR engines to provide the best possible text extraction results. The system automatically compares results from different engines and selects the one with the highest confidence and quality.

## 🚀 Features

### Supported OCR Engines

1. **PDFPlumber** - Direct PDF text extraction (no OCR needed for text-based PDFs)
2. **EasyOCR** - Deep learning-based OCR with high accuracy
3. **Pytesseract** - Google's Tesseract OCR engine
4. **Keras OCR** - Deep learning OCR with custom models

### Key Capabilities

- **Automatic Engine Selection**: Compares all available engines and selects the best result
- **Comprehensive Quality Assessment**: Analyzes confidence, text quality, and performance metrics
- **Detailed Comparison Reports**: Shows performance differences between engines
- **Fallback Support**: Gracefully handles engine failures
- **Performance Optimization**: Balances accuracy vs. speed

## 📦 Installation

### Prerequisites

1. **Python 3.8+**
2. **Tesseract OCR** (for Pytesseract):
   ```bash
   # Ubuntu/Debian
   sudo apt-get install tesseract-ocr
   
   # macOS
   brew install tesseract
   
   # Windows
   # Download from: https://github.com/UB-Mannheim/tesseract/wiki
   ```

### Python Dependencies

Install the required Python packages:

```bash
pip install -r requirements.txt
```

### Additional System Dependencies

For **pdf2image** (used to convert PDFs to images):
```bash
# Ubuntu/Debian
sudo apt-get install poppler-utils

# macOS
brew install poppler

# Windows
# Download poppler from: http://blog.alivate.com.au/poppler-windows/
```

## 🔧 Configuration

### Environment Variables

Create a `.env` file with the following settings:

```env
# OCR Configuration
OCR_ENGINES=easyocr,pytesseract,keras_ocr,pdfplumber
OCR_CONFIDENCE_THRESHOLD=0.7
OCR_MAX_PROCESSING_TIME=30

# Quality Assessment
QUALITY_EXCELLENT_THRESHOLD=0.9
QUALITY_GOOD_THRESHOLD=0.7
QUALITY_FAIR_THRESHOLD=0.5
QUALITY_POOR_THRESHOLD=0.3

# Reporting
REPORTS_DIR=reports
SAVE_DETAILED_COMPARISONS=true
```

## 🎯 Usage

### Basic Usage

```python
import asyncio
from agents.scan_agent import ScanAgent
from agents.quality_agent import QualityAgent

async def process_receipt(pdf_path):
    # Initialize agents
    scan_agent = ScanAgent()
    quality_agent = QualityAgent()
    
    # Process with multiple OCR engines
    scan_result = await scan_agent.process({'pdf_path': pdf_path})
    
    # Assess quality and compare engines
    quality_result = await quality_agent.process(scan_result)
    
    return scan_result, quality_result

# Run the processing
scan_result, quality_result = asyncio.run(process_receipt('receipt.pdf'))
```

### Advanced Usage with Custom Configuration

```python
from agents.scan_agent import ScanAgent

# Initialize with custom settings
scan_agent = ScanAgent()

# Process with specific engines only
scan_data = {
    'pdf_path': 'receipt.pdf',
    'preferred_engines': ['easyocr', 'pytesseract'],  # Only use these engines
    'min_confidence': 0.8,  # Minimum confidence threshold
    'max_processing_time': 15  # Maximum processing time in seconds
}

result = await scan_agent.process(scan_data)
```

## 📊 Understanding Results

### Scan Agent Output

```python
{
    'processing_status': 'success',
    'extracted_text': '...',
    'confidence_score': 0.85,
    'page_count': 1,
    'processing_time': 5.2,
    'ocr_engine': 'easyocr',  # Selected engine
    'all_results': {  # Results from all engines
        'easyocr': {...},
        'pytesseract': {...},
        'keras_ocr': {...},
        'pdfplumber': {...}
    },
    'comparison_metrics': {  # Comparison data
        'engines_tested': ['easyocr', 'pytesseract', 'keras_ocr', 'pdfplumber'],
        'successful_engines': ['easyocr', 'pytesseract', 'pdfplumber'],
        'failed_engines': ['keras_ocr'],
        'engine_rankings': ['easyocr', 'pdfplumber', 'pytesseract'],
        'best_engine': 'easyocr',
        'confidence_comparison': {
            'easyocr': 0.85,
            'pytesseract': 0.72,
            'pdfplumber': 0.78
        }
    }
}
```

### Quality Agent Output

```python
{
    'quality_metrics': {
        'multi_ocr_analysis': {
            'selected_engine': 'easyocr',
            'best_engine': 'easyocr',
            'highest_quality_engine': 'easyocr',
            'most_efficient_engine': 'pdfplumber',
            'comparison_analysis': {
                'performance_comparison': {...},
                'quality_comparison': {...},
                'efficiency_comparison': {...}
            }
        },
        'recommendations': [
            'EasyOCR provided the best results for this document',
            'Consider using PDFPlumber for faster processing of text-based PDFs',
            'All engines produced consistent results'
        ]
    }
}
```

## 🧪 Testing

### Run the Test Suite

```bash
python test_multi_ocr.py
```

This will:
1. Test OCR engine availability
2. Process a sample PDF with all engines
3. Compare results and show detailed metrics
4. Generate quality assessment and reports

### Test Individual Engines

```python
from agents.scan_agent import ScanAgent

scan_agent = ScanAgent()

# Test specific engine
result = await scan_agent._extract_with_pdfplumber('test.pdf')
print(f"PDFPlumber result: {result}")

# Test image-based OCR
from pdf2image import convert_from_path
images = convert_from_path('test.pdf')
result = await scan_agent._extract_with_image_ocr(images, 'easyocr', scan_agent.ocr_engines['easyocr'])
print(f"EasyOCR result: {result}")
```

## 📈 Performance Comparison

### Typical Performance Metrics

| Engine | Accuracy | Speed | Memory Usage | Best For |
|--------|----------|-------|--------------|----------|
| PDFPlumber | High* | Very Fast | Low | Text-based PDFs |
| EasyOCR | Very High | Medium | High | Complex layouts |
| Pytesseract | High | Fast | Medium | Standard documents |
| Keras OCR | High | Slow | High | Custom models |

*PDFPlumber accuracy is 100% for text-based PDFs, but 0% for image-based PDFs

### Engine Selection Criteria

The system selects the best engine based on:

1. **Confidence Score** (60% weight)
2. **Text Length** (30% weight) - Prefers longer, more complete extractions
3. **Word Count** (10% weight) - Prefers more structured text

## 🔍 Troubleshooting

### Common Issues

1. **Tesseract not found**:
   ```bash
   # Install Tesseract
   sudo apt-get install tesseract-ocr
   
   # Or specify path in code
   import pytesseract
   pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'
   ```

2. **Poppler not found** (for pdf2image):
   ```bash
   # Ubuntu/Debian
   sudo apt-get install poppler-utils
   
   # macOS
   brew install poppler
   ```

3. **CUDA/GPU issues with EasyOCR**:
   ```python
   # Force CPU usage
   reader = easyocr.Reader(['en'], gpu=False)
   ```

4. **Memory issues with Keras OCR**:
   ```python
   # Reduce batch size or use CPU
   pipeline = keras_ocr.pipeline.Pipeline()
   ```

### Engine-Specific Issues

- **EasyOCR**: May fail on very large images - consider resizing
- **Pytesseract**: May have issues with complex layouts
- **Keras OCR**: Requires significant memory and may be slow
- **PDFPlumber**: Only works with text-based PDFs, not scanned images

## 🎛️ Customization

### Adding New OCR Engines

```python
class CustomScanAgent(ScanAgent):
    def _initialize_ocr_engines(self):
        super()._initialize_ocr_engines()
        
        # Add custom engine
        try:
            self.ocr_engines['custom_engine'] = self._init_custom_engine()
        except Exception as e:
            self.log_warning(f"Failed to initialize custom engine: {str(e)}")
            self.ocr_engines['custom_engine'] = None
    
    def _extract_with_custom_engine(self, images, engine):
        # Implement custom OCR logic
        pass
```

### Custom Quality Metrics

```python
class CustomQualityAgent(QualityAgent):
    def _calculate_overall_quality(self, metrics):
        # Override with custom scoring
        base_score = super()._calculate_overall_quality(metrics)
        
        # Add custom factors
        custom_score = self._calculate_custom_metrics(metrics)
        
        return (base_score * 0.8) + (custom_score * 0.2)
```

## 📝 API Reference

### ScanAgent Methods

- `process(data)`: Main processing method
- `_process_with_all_engines(pdf_path)`: Process with all engines
- `_select_best_result(ocr_results)`: Select best result
- `_extract_with_pdfplumber(pdf_path)`: Extract with PDFPlumber
- `_extract_with_image_ocr(images, engine_name, engine)`: Extract with image-based OCR
- `_generate_comparison_metrics(ocr_results)`: Generate comparison data

### QualityAgent Methods

- `process(data)`: Main quality assessment method
- `_process_multi_ocr_assessment(data)`: Multi-OCR quality assessment
- `_analyze_ocr_comparison(engine_analyses, comparison_metrics)`: Compare engines
- `_generate_multi_ocr_recommendations(...)`: Generate recommendations

## 🤝 Contributing

To add support for new OCR engines:

1. Implement the engine initialization in `_initialize_ocr_engines()`
2. Add extraction method (e.g., `_extract_with_new_engine()`)
3. Update the `_extract_with_image_ocr()` method to handle the new engine
4. Add appropriate error handling and logging
5. Update tests and documentation

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details. 