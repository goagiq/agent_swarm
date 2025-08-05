# DP-Bench Integration with Quality Agent

## Overview

This document describes the integration of DP-Bench (Document Parsing Benchmark) evaluation metrics into the Quality Agent for enhanced OCR and parsing quality assessment.

## What is DP-Bench?

DP-Bench is a comprehensive benchmark dataset and evaluation framework for document parsing, developed by Upstage. It provides standardized metrics to assess the performance of document parsing systems, including:

- **NID (Normalized Indel Distance)**: Evaluates text extraction quality and document element serialization
- **TEDS (Tree Edit Distance-based Similarity)**: Measures table structure and content recognition accuracy
- **TEDS-S (Tree Edit Distance-based Similarity-Struct)**: Focuses on table structural similarity only

## Integration Features

### 1. DP-Bench Integration Module (`dp_bench_integration.py`)

The integration module provides:
- Automatic loading of DP-Bench reference dataset
- OCR quality evaluation using NID, TEDS, and TEDS-S metrics
- Parsing quality evaluation with field completeness and consistency checks
- Structured data conversion for benchmark comparison

### 2. Enhanced Quality Agent

The Quality Agent now includes:
- **DP-Bench OCR Evaluation**: Assesses OCR text extraction quality
- **DP-Bench Parsing Evaluation**: Evaluates structured data extraction quality
- **Integrated Scoring**: Combines traditional metrics with DP-Bench scores
- **Enhanced Recommendations**: Provides DP-Bench-specific quality recommendations

## Installation

### Prerequisites

1. **Git LFS**: Required for handling large files in DP-Bench
   ```bash
   # Install Git LFS (if not already installed)
   git lfs install
   ```

2. **Clone DP-Bench Repository**:
   ```bash
   git clone https://huggingface.co/datasets/upstage/dp-bench.git
   ```

3. **Install Dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

### DP-Bench Dependencies

The following packages are automatically installed:
- `rapidfuzz==3.6.1`: For fuzzy string matching
- `distance==0.1.3`: For edit distance calculations
- `apted==1.0.3`: For tree edit distance algorithms
- `lxml>=5.1.0`: For XML/HTML processing

## Usage

### Basic DP-Bench Integration

```python
from agents.quality_agent import QualityAgent

# Initialize Quality Agent (automatically loads DP-Bench if available)
quality_agent = QualityAgent()

# Check if DP-Bench is available
if quality_agent.dp_bench_available:
    print("DP-Bench integration is active")
else:
    print("DP-Bench integration not available")
```

### OCR Quality Evaluation

```python
# Sample OCR data
test_data = {
    'extracted_text': 'Your OCR extracted text here...',
    'confidence_score': 0.85,
    'page_count': 1,
    'processing_time': 2.5,
    'ocr_engine': 'pdfplumber'
}

# Run quality assessment with DP-Bench evaluation
result = await quality_agent.process(test_data)

# Access DP-Bench results
if result['processing_status'] == 'success':
    quality_metrics = result['quality_metrics']
    dp_bench_eval = quality_metrics.get('dp_bench_evaluation')
    
    if dp_bench_eval and dp_bench_eval.get('dp_bench_available'):
        print(f"Overall DP-Bench Score: {dp_bench_eval['overall_dp_bench_score']:.3f}")
        
        ocr_eval = dp_bench_eval.get('ocr_evaluation')
        if ocr_eval and ocr_eval.get('available'):
            print(f"NID Score: {ocr_eval['nid_score']:.3f}")
            print(f"TEDS Score: {ocr_eval['teds_score']:.3f}")
            print(f"TEDS-S Score: {ocr_eval['teds_s_score']:.3f}")
```

### Parsing Quality Evaluation

```python
from agents.parsing_agent import ParsingAgent

# First, parse the text
parsing_agent = ParsingAgent()
parse_result = await parsing_agent.process({'extracted_text': 'Your text...'})

if parse_result['processing_status'] == 'success':
    # Test quality assessment with parsing verification
    test_data = {
        'extracted_text': 'Your OCR text...',
        'parsed_data': parse_result['parsed_data'],
        'confidence_score': 0.85,
        'page_count': 1,
        'processing_time': 2.5,
        'ocr_engine': 'pdfplumber'
    }
    
    # Run quality assessment
    result = await quality_agent.process(test_data)
    
    if result['processing_status'] == 'success':
        quality_metrics = result['quality_metrics']
        dp_bench_eval = quality_metrics.get('dp_bench_evaluation')
        
        if dp_bench_eval and dp_bench_eval.get('dp_bench_available'):
            parsing_eval = dp_bench_eval.get('parsing_evaluation')
            if parsing_eval and parsing_eval.get('available'):
                parsing_metrics = parsing_eval.get('parsing_metrics', {})
                print(f"Field Completeness: {parsing_metrics['field_completeness']:.1%}")
                print(f"Consistency Score: {parsing_metrics['consistency_score']:.3f}")
                print(f"Text Coverage: {parsing_metrics['text_coverage']:.1%}")
```

## DP-Bench Metrics Explained

### NID (Normalized Indel Distance)
- **Purpose**: Evaluates text extraction quality and document element serialization
- **Range**: 0.0 to 1.0 (higher is better)
- **Interpretation**:
  - 0.9+ : Excellent text extraction
  - 0.7-0.9 : Good text extraction
  - 0.5-0.7 : Fair text extraction
  - <0.5 : Poor text extraction

### TEDS (Tree Edit Distance-based Similarity)
- **Purpose**: Measures table structure and content recognition accuracy
- **Range**: 0.0 to 1.0 (higher is better)
- **Interpretation**:
  - 0.9+ : Excellent table recognition
  - 0.7-0.9 : Good table recognition
  - 0.5-0.7 : Fair table recognition
  - <0.5 : Poor table recognition

### TEDS-S (Tree Edit Distance-based Similarity-Struct)
- **Purpose**: Focuses on table structural similarity only
- **Range**: 0.0 to 1.0 (higher is better)
- **Interpretation**: Similar to TEDS but ignores content, focusing on structure

### Parsing-Specific Metrics

#### Field Completeness
- **Purpose**: Measures how many required fields were successfully extracted
- **Range**: 0.0 to 1.0 (higher is better)
- **Required Fields**: invoice_number, country, subtotal_amount, vat_id_number, vat_percentage, vat_amount, total_amount, address

#### Consistency Score
- **Purpose**: Evaluates logical consistency of extracted data
- **Range**: 0.0 to 1.0 (higher is better)
- **Checks**: VAT calculations, amount consistency, format validation

#### Text Coverage
- **Purpose**: Measures how much of the original text was successfully structured
- **Range**: 0.0 to 1.0 (higher is better)

## Quality Assessment Integration

### Scoring Weight

DP-Bench scores are integrated into the overall quality assessment with a weight of **30%**:

```
Adjusted Score = (Traditional Score × 0.7) + (DP-Bench Score × 0.3)
```

### Quality Grades

The system uses DP-Bench scores to adjust quality grades:

- **A (90-100%)**: Excellent quality with high DP-Bench scores
- **B (80-89%)**: Good quality with good DP-Bench scores
- **C (70-79%)**: Fair quality with acceptable DP-Bench scores
- **D (60-69%)**: Poor quality with low DP-Bench scores
- **F (<60%)**: Very poor quality with very low DP-Bench scores

## Recommendations

The system generates DP-Bench-specific recommendations:

### OCR Recommendations
- **Low NID Score**: Suggests using a different OCR engine
- **Low TEDS Score**: Recommends manual table extraction
- **Overall Low Score**: Suggests manual review

### Parsing Recommendations
- **Low Field Completeness**: Lists missing fields
- **Consistency Issues**: Identifies calculation errors
- **Low Coverage**: Suggests parsing improvements

## Testing

Run the DP-Bench integration test suite:

```bash
python test_dp_bench_integration.py
```

This test suite includes:
1. **OCR Evaluation Test**: Tests DP-Bench OCR quality assessment
2. **Parsing Evaluation Test**: Tests DP-Bench parsing quality assessment
3. **Multi-OCR Test**: Tests DP-Bench with multiple OCR engines

## Troubleshooting

### Common Issues

1. **DP-Bench Not Available**
   - Ensure Git LFS is installed
   - Verify dp-bench repository is cloned
   - Check all dependencies are installed

2. **Import Errors**
   - Verify dp-bench directory structure
   - Check Python path includes dp-bench/src
   - Ensure all required packages are installed

3. **Low DP-Bench Scores**
   - Review OCR text quality
   - Check document structure
   - Verify parsing accuracy

### Error Messages

- `"DP-Bench not found"`: Repository not cloned
- `"Reference data not loaded"`: Dataset files missing
- `"Evaluation failed"`: Check input data format

## Performance Considerations

- **Memory Usage**: DP-Bench reference dataset is ~35MB
- **Processing Time**: Evaluation adds ~1-2 seconds per document
- **Scalability**: Suitable for batch processing with proper resource management

## Future Enhancements

1. **Custom Reference Datasets**: Support for domain-specific benchmarks
2. **Advanced Metrics**: Additional evaluation metrics
3. **Real-time Evaluation**: Streaming evaluation for large documents
4. **Benchmark Comparison**: Compare against industry standards

## References

- [DP-Bench Repository](https://huggingface.co/datasets/upstage/dp-bench)
- [DP-Bench Paper](https://arxiv.org/abs/1911.10683)
- [TEDS Metric](https://ieeexplore.ieee.org/document/1227792)

## Support

For issues related to DP-Bench integration:
1. Check the troubleshooting section
2. Verify all dependencies are correctly installed
3. Review the test suite for examples
4. Check the DP-Bench repository documentation 