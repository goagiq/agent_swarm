import re
from typing import Dict, Any, List, Optional
from decimal import Decimal
import logging
import sys
from pathlib import Path

# Add parent directory to path for dp_bench_integration import
sys.path.insert(0, str(Path(__file__).parent.parent))

from .base_agent import BaseAgent


class QualityAgent(BaseAgent):
    """Agent responsible for assessing OCR scan quality and comparing multiple OCR engines."""
    
    def __init__(self):
        super().__init__("QualityAgent")
        self.quality_thresholds = {
            'excellent': 0.9,
            'good': 0.7,
            'fair': 0.5,
            'poor': 0.3
        }
        
        # Initialize DP-Bench integration
        try:
            from dp_bench_integration import DPBenchIntegration
            self.dp_bench = DPBenchIntegration()
            self.dp_bench_available = self.dp_bench.is_available()
            if self.dp_bench_available:
                self.log_info("DP-Bench integration initialized successfully")
            else:
                self.log_warning("DP-Bench integration not available")
        except ImportError as e:
            self.log_warning(f"DP-Bench integration not available: {e}")
            self.dp_bench = None
            self.dp_bench_available = False
        
    async def process(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Assess the quality of OCR scan results and compare multiple engines."""
        try:
            # Check if we have parsing results to verify
            parsed_data = data.get('parsed_data', {})
            if parsed_data:
                self.log_info("Processing parsing verification assessment")
                return await self._process_parsing_verification(data)
            
            # Check if we have multi-OCR results
            all_results = data.get('all_results', {})
            comparison_metrics = data.get('comparison_metrics', {})
            
            if all_results and comparison_metrics:
                self.log_info("Processing multi-OCR quality assessment")
                return await self._process_multi_ocr_assessment(data)
            else:
                # Fallback to single OCR assessment
                self.log_info("Processing single OCR quality assessment")
                return await self._process_single_ocr_assessment(data)
            
        except Exception as e:
            self.log_error(f"Quality assessment failed: {str(e)}")
            return {
                'processing_status': 'failed',
                'error': str(e)
            }

    async def _process_multi_ocr_assessment(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Process quality assessment for multiple OCR engines."""
        all_results = data.get('all_results', {})
        comparison_metrics = data.get('comparison_metrics', {})
        selected_engine = data.get('ocr_engine', 'unknown')
        
        # Analyze each OCR engine result
        engine_analyses = {}
        for engine_name, result in all_results.items():
            if result.get('processing_status') == 'success':
                engine_analyses[engine_name] = self._analyze_single_engine_result(result)
            else:
                engine_analyses[engine_name] = {
                    'processing_status': 'failed',
                    'error': result.get('error', 'Unknown error'),
                    'quality_grade': 'F',
                    'overall_quality_score': 0.0
                }
        
        # Generate comparison analysis
        comparison_analysis = self._analyze_ocr_comparison(engine_analyses, comparison_metrics)
        
        # Get the selected engine's analysis
        selected_analysis = engine_analyses.get(selected_engine, {})
        
        # Generate comprehensive quality metrics
        quality_metrics = {
            'multi_ocr_analysis': {
                'engines_tested': list(all_results.keys()),
                'successful_engines': comparison_metrics.get('successful_engines', []),
                'failed_engines': comparison_metrics.get('failed_engines', []),
                'selected_engine': selected_engine,
                'engine_rankings': comparison_metrics.get('engine_rankings', []),
                'comparison_analysis': comparison_analysis
            },
            'selected_engine_analysis': selected_analysis,
            'engine_comparisons': engine_analyses,
            'overall_quality_score': selected_analysis.get('overall_quality_score', 0.0),
            'quality_grade': selected_analysis.get('quality_grade', 'F'),
            'recommendations': self._generate_multi_ocr_recommendations(
                engine_analyses, comparison_metrics, selected_engine
            )
        }
        
        # Integrate DP-Bench evaluation if available
        if self.dp_bench_available:
            dp_bench_results = await self._evaluate_with_dp_bench(data)
            quality_metrics = self._integrate_dp_bench_results(quality_metrics, dp_bench_results)
        
        result = {
            'original_data': data,
            'quality_metrics': quality_metrics,
            'processing_status': 'success'
        }
        
        self.log_info(f"Multi-OCR quality assessment completed. Selected engine: {selected_engine}")
        
        return result

    async def _process_parsing_verification(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Process quality assessment for parsing results verification."""
        parsed_data = data.get('parsed_data', {})
        original_data = data.get('original_data', {})
        extracted_text = original_data.get('extracted_text', '')
        
        # Verify parsing results
        verification_metrics = {
            'field_completeness': self._verify_field_completeness(parsed_data),
            'data_consistency': self._verify_data_consistency(parsed_data),
            'format_validation': self._verify_format_validation(parsed_data),
            'cross_reference_validation': self._verify_cross_reference_validation(parsed_data),
            'parsing_confidence': parsed_data.get('parsing_confidence', 0.0)
        }
        
        # Calculate overall verification score
        overall_verification_score = self._calculate_verification_score(verification_metrics)
        
        # Generate verification recommendations
        verification_recommendations = self._generate_verification_recommendations(
            verification_metrics, parsed_data, extracted_text
        )
        
        # Assess verification quality
        verification_quality = self._assess_verification_quality(overall_verification_score)
        
        quality_metrics = {
            'parsing_verification': {
                'verification_metrics': verification_metrics,
                'overall_verification_score': overall_verification_score,
                'verification_quality': verification_quality,
                'verification_recommendations': verification_recommendations,
                'parsed_fields': self._get_parsed_fields_summary(parsed_data)
            },
            'parsing_quality': parsed_data.get('parsing_quality', 'UNKNOWN'),
            'parsing_confidence': parsed_data.get('parsing_confidence', 0.0),
            'extraction_notes': data.get('extraction_notes', [])
        }
        
        # Integrate DP-Bench evaluation if available
        if self.dp_bench_available:
            dp_bench_results = await self._evaluate_with_dp_bench(data)
            quality_metrics['dp_bench_evaluation'] = dp_bench_results
            
            # Add DP-Bench recommendations to verification recommendations
            if dp_bench_results and dp_bench_results.get('dp_bench_available'):
                dp_bench_recommendations = self._generate_dp_bench_recommendations(dp_bench_results)
                if dp_bench_recommendations:
                    quality_metrics['parsing_verification']['verification_recommendations'].extend(dp_bench_recommendations)
        
        result = {
            'original_data': data,
            'quality_metrics': quality_metrics,
            'processing_status': 'success'
        }
        
        self.log_info(f"Parsing verification completed. Quality: {verification_quality}")
        
        return result

    async def _process_single_ocr_assessment(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Process quality assessment for single OCR result (legacy support)."""
        extracted_text = data.get('extracted_text', '')
        confidence_score = data.get('confidence_score', 0.0)
        page_count = data.get('page_count', 0)
        
        self.log_info("Starting single OCR quality assessment")
        
        # Handle case where no text was extracted
        if not extracted_text:
            self.log_warning("No extracted text found - providing quality assessment for empty result")
            return self._create_empty_quality_assessment(data)
        
        # Perform comprehensive quality analysis
        quality_metrics = {
            'confidence_analysis': self._analyze_confidence(confidence_score),
            'text_quality': self._analyze_text_quality(extracted_text),
            'content_analysis': self._analyze_content(extracted_text),
            'structural_analysis': self._analyze_structure(extracted_text),
            'receipt_specific_metrics': self._analyze_receipt_specific_metrics(extracted_text),
            'overall_quality_score': 0.0,
            'quality_grade': 'F',
            'recommendations': []
        }
        
        # Calculate overall quality score
        overall_quality_score = self._calculate_overall_quality(quality_metrics)
        quality_metrics['overall_quality_score'] = overall_quality_score
        
        # Assign quality grade
        quality_metrics['quality_grade'] = self._assign_quality_grade(overall_quality_score)
        
        # Generate recommendations
        quality_metrics['recommendations'] = self._generate_quality_recommendations(quality_metrics)
        
        # Integrate DP-Bench evaluation if available
        if self.dp_bench_available:
            dp_bench_results = await self._evaluate_with_dp_bench(data)
            quality_metrics = self._integrate_dp_bench_results(quality_metrics, dp_bench_results)
        
        result = {
            'original_data': data,
            'quality_metrics': quality_metrics,
            'processing_status': 'success'
        }
        
        self.log_info(f"Single OCR quality assessment completed. Grade: {quality_metrics['quality_grade']}")
        
        return result

    def _analyze_single_engine_result(self, result: Dict[str, Any]) -> Dict[str, Any]:
        """Analyze quality metrics for a single OCR engine result."""
        extracted_text = result.get('extracted_text', '')
        confidence_score = result.get('confidence_score', 0.0)
        page_count = result.get('page_count', 0)
        processing_time = result.get('processing_time', 0.0)
        
        # Perform comprehensive analysis
        analysis = {
            'confidence_analysis': self._analyze_confidence(confidence_score),
            'text_quality': self._analyze_text_quality(extracted_text),
            'content_analysis': self._analyze_content(extracted_text),
            'structural_analysis': self._analyze_structure(extracted_text),
            'receipt_specific_metrics': self._analyze_receipt_specific_metrics(extracted_text),
            'performance_metrics': {
                'processing_time': processing_time,
                'pages_per_second': page_count / processing_time if processing_time > 0 else 0,
                'text_length': len(extracted_text),
                'word_count': len(extracted_text.split()),
                'characters_per_second': len(extracted_text) / processing_time if processing_time > 0 else 0
            },
            'overall_quality_score': 0.0,
            'quality_grade': 'F'
        }
        
        # Calculate overall quality score
        overall_quality_score = self._calculate_overall_quality(analysis)
        analysis['overall_quality_score'] = overall_quality_score
        
        # Assign quality grade
        analysis['quality_grade'] = self._assign_quality_grade(overall_quality_score)
        
        return analysis

    def _analyze_ocr_comparison(self, engine_analyses: Dict[str, Any], comparison_metrics: Dict[str, Any]) -> Dict[str, Any]:
        """Analyze the comparison between different OCR engines."""
        comparison_analysis = {
            'performance_comparison': {},
            'quality_comparison': {},
            'efficiency_comparison': {},
            'best_performing_engine': None,
            'most_efficient_engine': None,
            'highest_quality_engine': None,
            'recommendations': []
        }
        
        # Analyze performance and quality for each engine
        engine_scores = {}
        efficiency_scores = {}
        quality_scores = {}
        
        for engine_name, analysis in engine_analyses.items():
            if analysis.get('processing_status') == 'failed':
                continue
                
            # Performance score (inverse of processing time)
            processing_time = analysis.get('performance_metrics', {}).get('processing_time', 1.0)
            performance_score = 1.0 / (1.0 + processing_time)  # Normalize
            engine_scores[engine_name] = performance_score
            efficiency_scores[engine_name] = performance_score
            
            # Quality score
            quality_score = analysis.get('overall_quality_score', 0.0)
            quality_scores[engine_name] = quality_score
            
            # Combined score (weighted average)
            combined_score = (quality_score * 0.7) + (performance_score * 0.3)
            engine_scores[engine_name] = combined_score
        
        # Find best performers
        if engine_scores:
            best_performing = max(engine_scores.items(), key=lambda x: x[1])
            comparison_analysis['best_performing_engine'] = best_performing[0]
        
        if efficiency_scores:
            most_efficient = max(efficiency_scores.items(), key=lambda x: x[1])
            comparison_analysis['most_efficient_engine'] = most_efficient[0]
        
        if quality_scores:
            highest_quality = max(quality_scores.items(), key=lambda x: x[1])
            comparison_analysis['highest_quality_engine'] = highest_quality[0]
        
        # Generate comparison recommendations
        comparison_analysis['recommendations'] = self._generate_comparison_recommendations(
            engine_analyses, comparison_metrics
        )
        
        # Store detailed comparisons
        comparison_analysis['performance_comparison'] = efficiency_scores
        comparison_analysis['quality_comparison'] = quality_scores
        comparison_analysis['efficiency_comparison'] = engine_scores
        
        return comparison_analysis

    def _generate_multi_ocr_recommendations(self, engine_analyses: Dict[str, Any], 
                                          comparison_metrics: Dict[str, Any], 
                                          selected_engine: str) -> List[str]:
        """Generate recommendations based on multi-OCR analysis."""
        recommendations = []
        
        # Check if selected engine is the best
        best_engine = comparison_metrics.get('best_engine')
        if best_engine and best_engine != selected_engine:
            recommendations.append(f"Consider using {best_engine} instead of {selected_engine} for better results")
        
        # Analyze engine performance
        successful_engines = comparison_metrics.get('successful_engines', [])
        failed_engines = comparison_metrics.get('failed_engines', [])
        
        if len(failed_engines) > 0:
            recommendations.append(f"Some OCR engines failed: {', '.join(failed_engines)}. Check system dependencies.")
        
        if len(successful_engines) < 2:
            recommendations.append("Only one OCR engine succeeded. Consider installing additional OCR libraries.")
        
        # Analyze quality differences
        quality_scores = {}
        for engine_name, analysis in engine_analyses.items():
            if analysis.get('processing_status') == 'success':
                quality_scores[engine_name] = analysis.get('overall_quality_score', 0.0)
        
        if quality_scores:
            max_quality = max(quality_scores.values())
            min_quality = min(quality_scores.values())
            quality_range = max_quality - min_quality
            
            if quality_range > 0.3:
                recommendations.append("Significant quality differences between OCR engines detected")
            
            if max_quality < 0.5:
                recommendations.append("All OCR engines produced low-quality results. Consider improving image quality.")
        
        # Performance recommendations
        processing_times = {}
        for engine_name, analysis in engine_analyses.items():
            if analysis.get('processing_status') == 'success':
                processing_times[engine_name] = analysis.get('performance_metrics', {}).get('processing_time', 0.0)
        
        if processing_times:
            fastest_engine = min(processing_times.items(), key=lambda x: x[1])[0]
            slowest_engine = max(processing_times.items(), key=lambda x: x[1])[0]
            
            if processing_times[fastest_engine] * 3 < processing_times[slowest_engine]:
                recommendations.append(f"{slowest_engine} is significantly slower than {fastest_engine}")
        
        return recommendations

    def _generate_comparison_recommendations(self, engine_analyses: Dict[str, Any], 
                                           comparison_metrics: Dict[str, Any]) -> List[str]:
        """Generate specific recommendations for OCR engine comparison."""
        recommendations = []
        
        # Check for failed engines
        failed_engines = comparison_metrics.get('failed_engines', [])
        if failed_engines:
            recommendations.append(f"Failed engines: {', '.join(failed_engines)}")
        
        # Check for quality consistency
        quality_scores = []
        for engine_name, analysis in engine_analyses.items():
            if analysis.get('processing_status') == 'success':
                quality_scores.append(analysis.get('overall_quality_score', 0.0))
        
        if quality_scores:
            quality_variance = max(quality_scores) - min(quality_scores)
            if quality_variance > 0.4:
                recommendations.append("High variance in OCR quality - consider using ensemble methods")
            elif quality_variance < 0.1:
                recommendations.append("Consistent OCR quality across engines - any engine should work well")
        
        return recommendations
    
    def _create_empty_quality_assessment(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Create quality assessment for cases where no text was extracted."""
        quality_metrics = {
            'confidence_analysis': {
                'raw_score': 0.0,
                'score_percentage': 0.0,
                'confidence_level': 'Very Poor',
                'is_acceptable': False,
                'needs_improvement': True,
                'critical_issues': True
            },
            'text_quality': {
                'text_length': 0,
                'word_count': 0,
                'character_density': 0.0,
                'readability_score': 0.0,
                'noise_level': 1.0,
                'issues': ['No text extracted from document']
            },
            'content_analysis': {
                'content_coverage': 0.0,
                'missing_elements': ['all content'],
                'has_amounts': False,
                'has_dates': False,
                'has_vendor_info': False,
                'has_items': False,
                'has_payment_method': False
            },
            'structural_analysis': {
                'line_count': 0,
                'average_line_length': 0.0,
                'structure_consistency': 0.0,
                'formatting_quality': 0.0,
                'issues': ['No text structure to analyze']
            },
            'receipt_specific_metrics': {
                'receipt_completeness': 0.0,
                'has_total_amount': False,
                'has_tax_amount': False,
                'has_receipt_number': False,
                'has_payment_method': False,
                'has_item_list': False,
                'missing_elements': ['total amount', 'tax amount', 'receipt number', 'payment method', 'item list']
            },
            'overall_quality_score': 0.0,
            'quality_grade': 'F',
            'recommendations': [
                'No text was extracted from the document',
                'Document may be empty, corrupted, or contain only images',
                'Consider rescanning with better image quality',
                'Check if document contains readable text',
                'Manual review required - no OCR data available'
            ]
        }
        
        result = {
            'original_data': data,
            'quality_metrics': quality_metrics,
            'processing_status': 'success'
        }
        
        self.log_info("Created quality assessment for empty result")
        return result
    
    def _analyze_confidence(self, confidence_score: float) -> Dict[str, Any]:
        """Analyze the confidence score from OCR."""
        confidence_analysis = {
            'raw_score': confidence_score,
            'score_percentage': confidence_score * 100,
            'confidence_level': self._get_confidence_level(confidence_score),
            'is_acceptable': confidence_score >= self.quality_thresholds['fair'],
            'needs_improvement': confidence_score < self.quality_thresholds['good'],
            'critical_issues': confidence_score < self.quality_thresholds['poor']
        }
        
        return confidence_analysis
    
    def _analyze_text_quality(self, text: str) -> Dict[str, Any]:
        """Analyze the quality of extracted text."""
        if not text:
            return {
                'text_length': 0,
                'word_count': 0,
                'character_density': 0.0,
                'readability_score': 0.0,
                'noise_level': 1.0,
                'issues': ['No text extracted']
            }
        
        # Basic text metrics
        text_length = len(text)
        words = text.split()
        word_count = len(words)
        character_density = text_length / max(word_count, 1)
        
        # Analyze for common OCR issues
        noise_indicators = self._detect_ocr_noise(text)
        readability_score = self._calculate_readability(text)
        
        text_quality = {
            'text_length': text_length,
            'word_count': word_count,
            'character_density': character_density,
            'readability_score': readability_score,
            'noise_level': noise_indicators['noise_level'],
            'noise_indicators': noise_indicators['indicators'],
            'issues': noise_indicators['issues']
        }
        
        return text_quality
    
    def _analyze_content(self, text: str) -> Dict[str, Any]:
        """Analyze the content for receipt-specific patterns."""
        content_analysis = {
            'has_amounts': False,
            'has_dates': False,
            'has_vendor_info': False,
            'has_items': False,
            'content_coverage': 0.0,
            'missing_elements': []
        }
        
        # Check for receipt-specific content
        amount_pattern = r'\$?\d+\.?\d*'
        date_pattern = r'\d{1,2}[/-]\d{1,2}[/-]\d{2,4}|\d{4}-\d{2}-\d{2}'
        vendor_pattern = r'[A-Z][A-Z\s&]+(?:STORE|SHOP|MARKET|SUPERMARKET|RETAIL)'
        
        amounts = re.findall(amount_pattern, text)
        dates = re.findall(date_pattern, text)
        vendors = re.findall(vendor_pattern, text, re.IGNORECASE)
        
        content_analysis['has_amounts'] = len(amounts) > 0
        content_analysis['has_dates'] = len(dates) > 0
        content_analysis['has_vendor_info'] = len(vendors) > 0
        content_analysis['has_items'] = self._detect_item_list(text)
        
        # Calculate content coverage
        coverage_score = 0
        if content_analysis['has_amounts']: coverage_score += 25
        if content_analysis['has_dates']: coverage_score += 25
        if content_analysis['has_vendor_info']: coverage_score += 25
        if content_analysis['has_items']: coverage_score += 25
        
        content_analysis['content_coverage'] = coverage_score
        
        # Identify missing elements
        missing = []
        if not content_analysis['has_amounts']: missing.append('amounts')
        if not content_analysis['has_dates']: missing.append('dates')
        if not content_analysis['has_vendor_info']: missing.append('vendor information')
        if not content_analysis['has_items']: missing.append('item details')
        
        content_analysis['missing_elements'] = missing
        
        return content_analysis
    
    def _analyze_structure(self, text: str) -> Dict[str, Any]:
        """Analyze the structural quality of the text."""
        lines = text.split('\n')
        non_empty_lines = [line.strip() for line in lines if line.strip()]
        
        structural_analysis = {
            'line_count': len(lines),
            'non_empty_lines': len(non_empty_lines),
            'average_line_length': sum(len(line) for line in non_empty_lines) / max(len(non_empty_lines), 1),
            'structure_consistency': self._assess_structure_consistency(non_empty_lines),
            'formatting_issues': self._detect_formatting_issues(text)
        }
        
        return structural_analysis
    
    def _analyze_receipt_specific_metrics(self, text: str) -> Dict[str, Any]:
        """Analyze receipt-specific quality metrics."""
        receipt_metrics = {
            'total_amount_detected': self._detect_total_amount(text),
            'tax_amount_detected': self._detect_tax_amount(text),
            'receipt_number_detected': self._detect_receipt_number(text),
            'payment_method_detected': self._detect_payment_method(text),
            'receipt_completeness': 0.0
        }
        
        # Calculate receipt completeness
        completeness_score = 0
        if receipt_metrics['total_amount_detected']: completeness_score += 20
        if receipt_metrics['tax_amount_detected']: completeness_score += 20
        if receipt_metrics['receipt_number_detected']: completeness_score += 20
        if receipt_metrics['payment_method_detected']: completeness_score += 20
        if self._detect_item_list(text): completeness_score += 20
        
        receipt_metrics['receipt_completeness'] = completeness_score
        
        return receipt_metrics
    
    def _calculate_overall_quality(self, metrics: Dict[str, Any]) -> float:
        """Calculate overall quality score from all metrics."""
        # Weight different components
        confidence_weight = 0.3
        text_quality_weight = 0.25
        content_weight = 0.25
        structure_weight = 0.1
        receipt_specific_weight = 0.1
        
        # Extract scores
        confidence_score = metrics['confidence_analysis']['raw_score']
        text_quality_score = 1.0 - metrics['text_quality']['noise_level']
        content_score = metrics['content_analysis']['content_coverage'] / 100.0
        structure_score = metrics['structural_analysis']['structure_consistency']
        receipt_score = metrics['receipt_specific_metrics']['receipt_completeness'] / 100.0
        
        # Calculate weighted average
        overall_score = (
            confidence_score * confidence_weight +
            text_quality_score * text_quality_weight +
            content_score * content_weight +
            structure_score * structure_weight +
            receipt_score * receipt_specific_weight
        )
        
        return min(max(overall_score, 0.0), 1.0)
    
    def _assign_quality_grade(self, score: float) -> str:
        """Assign a letter grade based on quality score."""
        if score >= self.quality_thresholds['excellent']:
            return 'A'
        elif score >= self.quality_thresholds['good']:
            return 'B'
        elif score >= self.quality_thresholds['fair']:
            return 'C'
        elif score >= self.quality_thresholds['poor']:
            return 'D'
        else:
            return 'F'
    
    def _generate_quality_recommendations(self, metrics: Dict[str, Any]) -> List[str]:
        """Generate recommendations for improving OCR quality."""
        recommendations = []
        
        # Confidence-based recommendations
        confidence_analysis = metrics['confidence_analysis']
        if confidence_analysis['critical_issues']:
            recommendations.append("OCR confidence is critically low - consider rescanning with better image quality")
        elif confidence_analysis['needs_improvement']:
            recommendations.append("OCR confidence needs improvement - try adjusting image preprocessing")
        
        # Text quality recommendations
        text_quality = metrics['text_quality']
        if text_quality['noise_level'] > 0.5:
            recommendations.append("High noise detected in text - consider image enhancement")
        if text_quality['readability_score'] < 0.5:
            recommendations.append("Text readability is poor - check image resolution and contrast")
        
        # Content-based recommendations
        content_analysis = metrics['content_analysis']
        missing_elements = content_analysis['missing_elements']
        if missing_elements:
            recommendations.append(f"Missing key receipt elements: {', '.join(missing_elements)}")
        
        # Receipt-specific recommendations
        receipt_metrics = metrics['receipt_specific_metrics']
        if receipt_metrics['receipt_completeness'] < 60:
            recommendations.append("Receipt completeness is low - manual review recommended")
        
        # General recommendations based on overall score
        overall_score = metrics['overall_quality_score']
        if overall_score < 0.5:
            recommendations.append("Overall quality is poor - consider manual data entry")
        elif overall_score < 0.7:
            recommendations.append("Quality is acceptable but could be improved with better scanning")
        
        return recommendations
    
    def _get_confidence_level(self, score: float) -> str:
        """Get confidence level description."""
        if score >= self.quality_thresholds['excellent']:
            return 'Excellent'
        elif score >= self.quality_thresholds['good']:
            return 'Good'
        elif score >= self.quality_thresholds['fair']:
            return 'Fair'
        elif score >= self.quality_thresholds['poor']:
            return 'Poor'
        else:
            return 'Very Poor'
    
    def _detect_ocr_noise(self, text: str) -> Dict[str, Any]:
        """Detect common OCR noise patterns."""
        indicators = []
        issues = []
        noise_level = 0.0
        
        # Check for random characters
        random_chars = len(re.findall(r'[^a-zA-Z0-9\s\.\,\$\-\/]', text))
        if random_chars > len(text) * 0.1:
            indicators.append('excessive_random_characters')
            issues.append('High number of random characters detected')
            noise_level += 0.3
        
        # Check for repeated characters
        repeated = len(re.findall(r'(.)\1{2,}', text))
        if repeated > 0:
            indicators.append('repeated_characters')
            issues.append('Repeated characters detected')
            noise_level += 0.2
        
        # Check for mixed case issues
        mixed_case = len(re.findall(r'[a-z][A-Z]|[A-Z][a-z]', text))
        if mixed_case > len(text) * 0.05:
            indicators.append('mixed_case_issues')
            issues.append('Inconsistent case usage')
            noise_level += 0.2
        
        # Check for spacing issues
        spacing_issues = len(re.findall(r'\s{3,}', text))
        if spacing_issues > 0:
            indicators.append('spacing_issues')
            issues.append('Irregular spacing detected')
            noise_level += 0.1
        
        # Check for number formatting issues
        number_issues = len(re.findall(r'\d+[a-zA-Z]|[a-zA-Z]\d+', text))
        if number_issues > 0:
            indicators.append('number_formatting_issues')
            issues.append('Number formatting issues detected')
            noise_level += 0.2
        
        return {
            'noise_level': min(noise_level, 1.0),
            'indicators': indicators,
            'issues': issues
        }
    
    def _calculate_readability(self, text: str) -> float:
        """Calculate a simple readability score."""
        if not text:
            return 0.0
        
        # Simple readability metrics
        sentences = len(re.split(r'[.!?]+', text))
        words = len(text.split())
        characters = len(text)
        
        if sentences == 0 or words == 0:
            return 0.0
        
        # Calculate average words per sentence and characters per word
        avg_words_per_sentence = words / sentences
        avg_chars_per_word = characters / words
        
        # Simple readability score (higher is better)
        readability = 1.0
        
        # Penalize very long or very short sentences
        if avg_words_per_sentence > 20 or avg_words_per_sentence < 3:
            readability -= 0.3
        
        # Penalize very long or very short words
        if avg_chars_per_word > 8 or avg_chars_per_word < 2:
            readability -= 0.3
        
        # Penalize excessive punctuation
        punctuation_ratio = len(re.findall(r'[^\w\s]', text)) / len(text)
        if punctuation_ratio > 0.2:
            readability -= 0.2
        
        return max(readability, 0.0)
    
    def _assess_structure_consistency(self, lines: List[str]) -> float:
        """Assess the consistency of text structure."""
        if not lines:
            return 0.0
        
        # Check for consistent line lengths
        line_lengths = [len(line) for line in lines]
        avg_length = sum(line_lengths) / len(line_lengths)
        
        # Calculate variance in line lengths
        variance = sum((length - avg_length) ** 2 for length in line_lengths) / len(line_lengths)
        consistency = 1.0 / (1.0 + variance / 100)  # Normalize variance
        
        return min(consistency, 1.0)
    
    def _detect_formatting_issues(self, text: str) -> List[str]:
        """Detect formatting issues in the text."""
        issues = []
        
        # Check for excessive whitespace
        if re.search(r'\s{4,}', text):
            issues.append('excessive_whitespace')
        
        # Check for inconsistent indentation
        lines = text.split('\n')
        indentations = [len(line) - len(line.lstrip()) for line in lines if line.strip()]
        if len(set(indentations)) > 3:
            issues.append('inconsistent_indentation')
        
        # Check for mixed line endings
        if '\r\n' in text and '\n' in text:
            issues.append('mixed_line_endings')
        
        return issues
    
    def _detect_item_list(self, text: str) -> bool:
        """Detect if text contains item list patterns."""
        # Look for common item list patterns
        item_patterns = [
            r'\d+\s+[A-Za-z].*\s+\$?\d+\.?\d*',  # Quantity + Item + Price
            r'[A-Za-z].*\s+\$?\d+\.?\d*',         # Item + Price
            r'\d+\s+@\s+\$?\d+\.?\d*',            # Quantity @ Price
        ]
        
        for pattern in item_patterns:
            if re.search(pattern, text):
                return True
        
        return False
    
    def _detect_total_amount(self, text: str) -> bool:
        """Detect if total amount is present."""
        total_patterns = [
            r'total.*\$?\d+\.?\d*',
            r'subtotal.*\$?\d+\.?\d*',
            r'amount.*\$?\d+\.?\d*',
            r'balance.*\$?\d+\.?\d*'
        ]
        
        for pattern in total_patterns:
            if re.search(pattern, text, re.IGNORECASE):
                return True
        
        return False
    
    def _detect_tax_amount(self, text: str) -> bool:
        """Detect if tax amount is present."""
        tax_patterns = [
            r'tax.*\$?\d+\.?\d*',
            r'vat.*\$?\d+\.?\d*',
            r'gst.*\$?\d+\.?\d*'
        ]
        
        for pattern in tax_patterns:
            if re.search(pattern, text, re.IGNORECASE):
                return True
        
        return False
    
    def _detect_receipt_number(self, text: str) -> bool:
        """Detect if receipt number is present."""
        receipt_patterns = [
            r'receipt.*#?\d+',
            r'invoice.*#?\d+',
            r'transaction.*#?\d+',
            r'order.*#?\d+'
        ]
        
        for pattern in receipt_patterns:
            if re.search(pattern, text, re.IGNORECASE):
                return True
        
        return False
    
    def _detect_payment_method(self, text: str) -> bool:
        """Detect if payment method is present."""
        payment_patterns = [
            r'cash',
            r'credit.*card',
            r'debit.*card',
            r'visa',
            r'mastercard',
            r'amex',
            r'check',
            r'paypal'
        ]
        
        for pattern in payment_patterns:
            if re.search(pattern, text, re.IGNORECASE):
                return True
        
        return False 

    # Parsing verification methods
    def _verify_field_completeness(self, parsed_data: Dict[str, Any]) -> Dict[str, Any]:
        """Verify completeness of parsed fields."""
        required_fields = [
            'invoice_number', 'country', 'subtotal_amount', 'vat_id_number',
            'vat_percentage', 'vat_amount', 'total_amount', 'address'
        ]
        
        extracted_fields = []
        missing_fields = []
        
        for field in required_fields:
            value = parsed_data.get(field)
            if value is not None and value != '':
                extracted_fields.append(field)
            else:
                missing_fields.append(field)
        
        completeness_score = len(extracted_fields) / len(required_fields)
        
        return {
            'completeness_score': completeness_score,
            'extracted_fields': extracted_fields,
            'missing_fields': missing_fields,
            'total_fields': len(required_fields),
            'extracted_count': len(extracted_fields)
        }
    
    def _verify_data_consistency(self, parsed_data: Dict[str, Any]) -> Dict[str, Any]:
        """Verify consistency of parsed data."""
        consistency_issues = []
        consistency_score = 1.0
        
        # Check for validation warnings from parsing agent
        if parsed_data.get('vat_validation_warning'):
            consistency_issues.append('vat_calculation_mismatch')
            consistency_score -= 0.2
        
        if parsed_data.get('total_validation_warning'):
            consistency_issues.append('total_calculation_mismatch')
            consistency_score -= 0.2
        
        # Check for logical inconsistencies
        vat_percent = parsed_data.get('vat_percentage')
        if vat_percent is not None and float(vat_percent) > 100:
            consistency_issues.append('invalid_vat_percentage')
            consistency_score -= 0.3
        
        total_amount = parsed_data.get('total_amount')
        if total_amount is not None and float(total_amount) <= 0:
            consistency_issues.append('invalid_total_amount')
            consistency_score -= 0.3
        
        return {
            'consistency_score': max(consistency_score, 0.0),
            'consistency_issues': consistency_issues,
            'is_consistent': len(consistency_issues) == 0
        }
    
    def _verify_format_validation(self, parsed_data: Dict[str, Any]) -> Dict[str, Any]:
        """Verify format validation of parsed data."""
        format_issues = []
        format_score = 1.0
        
        # Validate invoice number format
        invoice_number = parsed_data.get('invoice_number')
        if invoice_number and not re.match(r'^[A-Z0-9\-_/]{3,}$', invoice_number):
            format_issues.append('invalid_invoice_number_format')
            format_score -= 0.1
        
        # Validate VAT ID format
        vat_id = parsed_data.get('vat_id_number')
        if vat_id and not re.match(r'^[A-Z]{2}\d{9,15}$', vat_id):
            format_issues.append('invalid_vat_id_format')
            format_score -= 0.1
        
        # Validate VAT percentage format
        vat_percent = parsed_data.get('vat_percentage')
        if vat_percent and (not isinstance(vat_percent, (int, float, str)) or 
                           float(vat_percent) < 0 or float(vat_percent) > 100):
            format_issues.append('invalid_vat_percentage_format')
            format_score -= 0.1
        
        # Validate amount formats
        amounts = ['subtotal_amount', 'vat_amount', 'total_amount']
        for amount_field in amounts:
            amount = parsed_data.get(amount_field)
            if amount and (not isinstance(amount, (int, float, str)) or 
                          float(amount) < 0):
                format_issues.append(f'invalid_{amount_field}_format')
                format_score -= 0.1
        
        return {
            'format_score': max(format_score, 0.0),
            'format_issues': format_issues,
            'is_format_valid': len(format_issues) == 0
        }
    
    def _verify_cross_reference_validation(self, parsed_data: Dict[str, Any]) -> Dict[str, Any]:
        """Verify cross-reference validation of parsed data."""
        cross_ref_issues = []
        cross_ref_score = 1.0
        
        # Check if amounts are logically related
        subtotal = parsed_data.get('subtotal_amount')
        vat_amount = parsed_data.get('vat_amount')
        total = parsed_data.get('total_amount')
        
        if all([subtotal, vat_amount, total]):
            try:
                subtotal_val = float(str(subtotal))
                vat_val = float(str(vat_amount))
                total_val = float(str(total))
                
                # Check if total = subtotal + vat
                expected_total = subtotal_val + vat_val
                if abs(expected_total - total_val) > 0.01:
                    cross_ref_issues.append('amount_calculation_mismatch')
                    cross_ref_score -= 0.3
            except (ValueError, TypeError):
                cross_ref_issues.append('amount_conversion_error')
                cross_ref_score -= 0.2
        
        # Check VAT percentage calculation
        vat_percent = parsed_data.get('vat_percentage')
        if all([subtotal, vat_amount, vat_percent]):
            try:
                subtotal_val = float(str(subtotal))
                vat_val = float(str(vat_amount))
                vat_percent_val = float(str(vat_percent))
                
                expected_vat = subtotal_val * (vat_percent_val / 100)
                if abs(expected_vat - vat_val) > 0.01:
                    cross_ref_issues.append('vat_percentage_calculation_mismatch')
                    cross_ref_score -= 0.3
            except (ValueError, TypeError):
                cross_ref_issues.append('vat_calculation_error')
                cross_ref_score -= 0.2
        
        return {
            'cross_ref_score': max(cross_ref_score, 0.0),
            'cross_ref_issues': cross_ref_issues,
            'is_cross_ref_valid': len(cross_ref_issues) == 0
        }
    
    def _calculate_verification_score(self, verification_metrics: Dict[str, Any]) -> float:
        """Calculate overall verification score."""
        weights = {
            'field_completeness': 0.3,
            'data_consistency': 0.25,
            'format_validation': 0.25,
            'cross_reference_validation': 0.2
        }
        
        total_score = 0.0
        for metric, weight in weights.items():
            if metric in verification_metrics:
                metric_data = verification_metrics[metric]
                if 'completeness_score' in metric_data:
                    total_score += metric_data['completeness_score'] * weight
                elif 'consistency_score' in metric_data:
                    total_score += metric_data['consistency_score'] * weight
                elif 'format_score' in metric_data:
                    total_score += metric_data['format_score'] * weight
                elif 'cross_ref_score' in metric_data:
                    total_score += metric_data['cross_ref_score'] * weight
        
        return min(total_score, 1.0)
    
    def _generate_verification_recommendations(self, verification_metrics: Dict[str, Any], 
                                             parsed_data: Dict[str, Any], 
                                             extracted_text: str) -> List[str]:
        """Generate verification recommendations."""
        recommendations = []
        
        # Field completeness recommendations
        completeness = verification_metrics.get('field_completeness', {})
        missing_fields = completeness.get('missing_fields', [])
        if missing_fields:
            recommendations.append(f"Missing critical fields: {', '.join(missing_fields)}")
        
        # Data consistency recommendations
        consistency = verification_metrics.get('data_consistency', {})
        consistency_issues = consistency.get('consistency_issues', [])
        if consistency_issues:
            recommendations.append(f"Data consistency issues: {', '.join(consistency_issues)}")
        
        # Format validation recommendations
        format_validation = verification_metrics.get('format_validation', {})
        format_issues = format_validation.get('format_issues', [])
        if format_issues:
            recommendations.append(f"Format validation issues: {', '.join(format_issues)}")
        
        # Cross-reference validation recommendations
        cross_ref = verification_metrics.get('cross_reference_validation', {})
        cross_ref_issues = cross_ref.get('cross_ref_issues', [])
        if cross_ref_issues:
            recommendations.append(f"Cross-reference validation issues: {', '.join(cross_ref_issues)}")
        
        # General recommendations based on parsing confidence
        parsing_confidence = parsed_data.get('parsing_confidence', 0.0)
        if parsing_confidence < 0.5:
            recommendations.append("Low parsing confidence - manual review recommended")
        elif parsing_confidence < 0.7:
            recommendations.append("Medium parsing confidence - consider manual verification")
        
        return recommendations
    
    def _assess_verification_quality(self, verification_score: float) -> str:
        """Assess verification quality based on score."""
        if verification_score >= 0.9:
            return 'EXCELLENT'
        elif verification_score >= 0.8:
            return 'HIGH'
        elif verification_score >= 0.7:
            return 'GOOD'
        elif verification_score >= 0.6:
            return 'FAIR'
        elif verification_score >= 0.5:
            return 'POOR'
        else:
            return 'VERY_POOR'
    
    def _get_parsed_fields_summary(self, parsed_data: Dict[str, Any]) -> Dict[str, Any]:
        """Get summary of parsed fields."""
        fields = [
            'invoice_number', 'country', 'subtotal_amount', 'vat_id_number',
            'vat_percentage', 'vat_amount', 'total_amount', 'address'
        ]
        
        summary = {}
        for field in fields:
            value = parsed_data.get(field)
            summary[field] = {
                'extracted': value is not None and value != '',
                'value': value,
                'type': type(value).__name__ if value is not None else 'None'
            }
        
        return summary
    
    # DP-Bench Integration Methods
    
    async def _evaluate_with_dp_bench(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Evaluate OCR and parsing quality using DP-Bench metrics."""
        if not self.dp_bench_available:
            return {
                'dp_bench_available': False,
                'error': 'DP-Bench integration not available'
            }
        
        try:
            dp_bench_results = {
                'dp_bench_available': True,
                'ocr_evaluation': None,
                'parsing_evaluation': None,
                'overall_dp_bench_score': 0.0
            }
            
            # Evaluate OCR quality if we have extracted text
            extracted_text = data.get('extracted_text', '')
            if extracted_text:
                document_id = f"doc_{hash(extracted_text) % 10000}"
                ocr_eval = self.dp_bench.evaluate_ocr_quality(extracted_text, document_id)
                dp_bench_results['ocr_evaluation'] = ocr_eval
            
            # Evaluate parsing quality if we have parsed data
            parsed_data = data.get('parsed_data', {})
            if parsed_data and extracted_text:
                document_id = f"doc_{hash(str(parsed_data)) % 10000}"
                parsing_eval = self.dp_bench.evaluate_parsing_quality(
                    parsed_data, extracted_text, document_id
                )
                dp_bench_results['parsing_evaluation'] = parsing_eval
            
            # Calculate overall DP-Bench score
            scores = []
            if dp_bench_results['ocr_evaluation'] and dp_bench_results['ocr_evaluation'].get('available'):
                scores.append(dp_bench_results['ocr_evaluation'].get('overall_score', 0.0))
            
            if dp_bench_results['parsing_evaluation'] and dp_bench_results['parsing_evaluation'].get('available'):
                scores.append(dp_bench_results['parsing_evaluation'].get('overall_score', 0.0))
            
            if scores:
                dp_bench_results['overall_dp_bench_score'] = sum(scores) / len(scores)
            
            return dp_bench_results
            
        except Exception as e:
            self.log_error(f"DP-Bench evaluation failed: {e}")
            return {
                'dp_bench_available': False,
                'error': str(e)
            }
    
    def _integrate_dp_bench_results(self, quality_metrics: Dict[str, Any], 
                                   dp_bench_results: Dict[str, Any]) -> Dict[str, Any]:
        """Integrate DP-Bench results into quality metrics."""
        if not dp_bench_results.get('dp_bench_available'):
            return quality_metrics
        
        # Add DP-Bench results to quality metrics
        quality_metrics['dp_bench_evaluation'] = dp_bench_results
        
        # Adjust overall quality score based on DP-Bench results
        if dp_bench_results.get('overall_dp_bench_score'):
            dp_bench_score = dp_bench_results['overall_dp_bench_score']
            
            # Weight DP-Bench score (30% of overall quality)
            dp_bench_weight = 0.3
            existing_score = quality_metrics.get('overall_quality_score', 0.0)
            existing_weight = 1.0 - dp_bench_weight
            
            adjusted_score = (existing_score * existing_weight) + (dp_bench_score * dp_bench_weight)
            quality_metrics['overall_quality_score'] = adjusted_score
            
            # Reassign quality grade based on adjusted score
            quality_metrics['quality_grade'] = self._assign_quality_grade(adjusted_score)
            
            # Add DP-Bench specific recommendations
            dp_bench_recommendations = self._generate_dp_bench_recommendations(dp_bench_results)
            if dp_bench_recommendations:
                quality_metrics['recommendations'].extend(dp_bench_recommendations)
        
        return quality_metrics
    
    def _generate_dp_bench_recommendations(self, dp_bench_results: Dict[str, Any]) -> List[str]:
        """Generate recommendations based on DP-Bench evaluation results."""
        recommendations = []
        
        if not dp_bench_results.get('dp_bench_available'):
            return recommendations
        
        # OCR evaluation recommendations
        ocr_eval = dp_bench_results.get('ocr_evaluation', {})
        if ocr_eval and ocr_eval.get('available'):
            nid_score = ocr_eval.get('nid_score', 0.0)
            teds_score = ocr_eval.get('teds_score', 0.0)
            
            if nid_score < 0.7:
                recommendations.append(f"DP-Bench NID score ({nid_score:.3f}) indicates poor text extraction quality. Consider using a different OCR engine.")
            
            if teds_score < 0.6:
                recommendations.append(f"DP-Bench TEDS score ({teds_score:.3f}) indicates poor table structure recognition. Consider manual table extraction.")
        
        # Parsing evaluation recommendations
        parsing_eval = dp_bench_results.get('parsing_evaluation', {})
        if parsing_eval and parsing_eval.get('available'):
            parsing_metrics = parsing_eval.get('parsing_metrics', {})
            
            field_completeness = parsing_metrics.get('field_completeness', 0.0)
            if field_completeness < 0.8:
                missing_fields = parsing_metrics.get('missing_fields', [])
                recommendations.append(f"DP-Bench parsing completeness ({field_completeness:.1%}) is low. Missing fields: {', '.join(missing_fields)}")
            
            consistency_score = parsing_metrics.get('consistency_score', 1.0)
            if consistency_score < 0.9:
                consistency_issues = parsing_metrics.get('consistency_issues', [])
                recommendations.append(f"DP-Bench parsing consistency issues detected: {', '.join(consistency_issues[:3])}")
        
        # Overall DP-Bench score recommendations
        overall_score = dp_bench_results.get('overall_dp_bench_score', 0.0)
        if overall_score < 0.6:
            recommendations.append(f"Overall DP-Bench score ({overall_score:.3f}) indicates significant quality issues. Consider manual review.")
        elif overall_score > 0.9:
            recommendations.append(f"Excellent DP-Bench score ({overall_score:.3f}) - high confidence in OCR and parsing quality.")
        
        return recommendations 