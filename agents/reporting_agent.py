import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from datetime import datetime, timedelta
from typing import Dict, Any, List, Optional
import json
import os
from decimal import Decimal

# Import Strands metrics
try:
    from strands_agents.metrics import Metric, MetricType, MetricValue
except ImportError:
    print("Warning: Strands metrics not available")
    Metric = None
    MetricType = None
    MetricValue = None

from .base_agent import BaseAgent


class ReportingAgent(BaseAgent):
    """Agent responsible for generating comprehensive reports and visualizations."""

    def __init__(self):
        super().__init__("ReportingAgent")
        self.reports_dir = "reports"
        self.ensure_reports_directory()
        
        # Initialize metrics if available
        self.metrics = {}
        if Metric is not None:
            self._initialize_metrics()

    def _initialize_metrics(self):
        """Initialize Strands metrics for tracking."""
        self.metrics = {
            'processing_time': Metric(
                name="reporting_processing_time",
                type=MetricType.HISTOGRAM,
                description="Time taken to generate reports"
            ),
            'report_quality': Metric(
                name="report_quality_score",
                type=MetricType.GAUGE,
                description="Quality score of generated reports"
            ),
            'data_completeness': Metric(
                name="data_completeness_ratio",
                type=MetricType.GAUGE,
                description="Ratio of complete data fields"
            ),
            'extraction_accuracy': Metric(
                name="extraction_accuracy_score",
                type=MetricType.GAUGE,
                description="Accuracy of data extraction"
            ),
            'total_receipts_processed': Metric(
                name="total_receipts_processed",
                type=MetricType.COUNTER,
                description="Total number of receipts processed"
            ),
            'successful_extractions': Metric(
                name="successful_extractions",
                type=MetricType.COUNTER,
                description="Number of successful extractions"
            ),
            'failed_extractions': Metric(
                name="failed_extractions",
                type=MetricType.COUNTER,
                description="Number of failed extractions"
            ),
            'average_confidence': Metric(
                name="average_confidence_score",
                type=MetricType.GAUGE,
                description="Average confidence score across all extractions"
            ),
            'vendor_diversity': Metric(
                name="vendor_diversity_count",
                type=MetricType.GAUGE,
                description="Number of unique vendors identified"
            ),
            'category_distribution': Metric(
                name="category_distribution",
                type=MetricType.HISTOGRAM,
                description="Distribution of receipt categories"
            ),
            'amount_ranges': Metric(
                name="amount_range_distribution",
                type=MetricType.HISTOGRAM,
                description="Distribution of receipt amounts"
            ),
            'processing_errors': Metric(
                name="processing_errors",
                type=MetricType.COUNTER,
                description="Number of processing errors encountered"
            )
        }

    def _record_metric(self, metric_name: str, value: float, labels: Optional[Dict[str, str]] = None):
        """Record a metric value."""
        if metric_name in self.metrics and MetricValue is not None:
            try:
                metric_value = MetricValue(
                    metric=self.metrics[metric_name],
                    value=value,
                    labels=labels or {}
                )
                # In a real implementation, you would send this to your metrics system
                self.log_info(f"Recorded metric {metric_name}: {value}")
            except Exception as e:
                self.log_error(f"Failed to record metric {metric_name}: {str(e)}")

    def ensure_reports_directory(self):
        """Ensure the reports directory exists."""
        if not os.path.exists(self.reports_dir):
            os.makedirs(self.reports_dir)
            self.log_info(f"Created reports directory: {self.reports_dir}")

    async def process(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Generate comprehensive reports and visualizations for receipt data."""
        start_time = datetime.now()
        
        try:
            self.log_info("Starting report generation")
            
            # Extract data from processing results
            scan_result = data.get('scan_result', {})
            analyze_result = data.get('analyze_result', {})
            verify_result = data.get('verify_result', {})
            
            # Record basic metrics
            self._record_metric('total_receipts_processed', 1.0)
            
            if scan_result.get('success'):
                self._record_metric('successful_extractions', 1.0)
                confidence = scan_result.get('confidence_score', 0.0)
                self._record_metric('average_confidence', confidence)
            else:
                self._record_metric('failed_extractions', 1.0)
                self._record_metric('processing_errors', 1.0)
            
            # Generate reports
            reports = await self._generate_reports(data)
            
            # Generate visualizations
            visualizations = await self._generate_visualizations(data)
            
            # Calculate quality metrics
            quality_score = self._calculate_quality_score(data)
            self._record_metric('report_quality', quality_score)
            
            # Calculate completeness metrics
            completeness_ratio = self._calculate_completeness_ratio(data)
            self._record_metric('data_completeness', completeness_ratio)
            
            # Calculate accuracy metrics
            accuracy_score = self._calculate_accuracy_score(data)
            self._record_metric('extraction_accuracy', accuracy_score)
            
            # Record vendor and category metrics
            if analyze_result.get('success'):
                extracted_data = analyze_result.get('extracted_data', {})
                vendor_name = extracted_data.get('vendor_name', 'Unknown')
                category = extracted_data.get('category', 'OTHER')
                
                self._record_metric('vendor_diversity', 1.0, {'vendor': vendor_name})
                self._record_metric('category_distribution', 1.0, {'category': category})
                
                # Record amount metrics
                total_amount_raw = extracted_data.get('total_amount', 0)
                if total_amount_raw is not None:
                    total_amount = float(total_amount_raw)
                    if total_amount > 0:
                        self._record_metric('amount_ranges', total_amount)
            
            # Save reports to files
            report_files = await self._save_reports(reports, visualizations)
            
            processing_time = (datetime.now() - start_time).total_seconds()
            self._record_metric('processing_time', processing_time)
            
            self.log_info(f"Report generation completed in {processing_time:.2f} seconds")
            
            return {
                'processing_status': 'success',
                'reports': reports,
                'report_files': report_files,
                'metrics': {
                    'quality_score': quality_score,
                    'completeness_ratio': completeness_ratio,
                    'accuracy_score': accuracy_score,
                    'processing_time': processing_time
                },
                'processing_time': processing_time
            }
            
        except Exception as e:
            self.log_error(f"Report generation failed: {str(e)}")
            self._record_metric('processing_errors', 1.0)
            
            return {
                'processing_status': 'failed',
                'error': str(e),
                'processing_time': (datetime.now() - start_time).total_seconds()
            }

    def _calculate_quality_score(self, data: Dict[str, Any]) -> float:
        """Calculate overall quality score based on various factors."""
        score = 0.0
        factors = 0
        
        # Scan quality
        scan_result = data.get('scan_result', {})
        if scan_result.get('success'):
            confidence = scan_result.get('confidence_score', 0.0)
            score += confidence
            factors += 1
        
        # Analysis quality
        analyze_result = data.get('analyze_result', {})
        if analyze_result.get('success'):
            extraction_quality = analyze_result.get('extraction_quality', 'LOW')
            quality_scores = {'HIGH': 1.0, 'MEDIUM': 0.7, 'LOW': 0.4}
            score += quality_scores.get(extraction_quality, 0.4)
            factors += 1
        
        # Verification quality
        verify_result = data.get('verify_result', {})
        if verify_result.get('success'):
            overall_score = verify_result.get('verification_results', {}).get('overall_score', 0.0)
            score += overall_score
            factors += 1
        
        return score / factors if factors > 0 else 0.0

    def _calculate_completeness_ratio(self, data: Dict[str, Any]) -> float:
        """Calculate data completeness ratio."""
        analyze_result = data.get('analyze_result', {})
        if not analyze_result.get('success'):
            return 0.0
        
        extracted_data = analyze_result.get('extracted_data', {})
        required_fields = ['vendor_name', 'date', 'total_amount', 'items']
        present_fields = sum(1 for field in required_fields if extracted_data.get(field))
        
        return present_fields / len(required_fields)

    def _calculate_accuracy_score(self, data: Dict[str, Any]) -> float:
        """Calculate extraction accuracy score."""
        verify_result = data.get('verify_result', {})
        if not verify_result.get('success'):
            return 0.0
        
        verification_results = verify_result.get('verification_results', {})
        return verification_results.get('overall_score', 0.0)

    async def _generate_reports(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Generate various types of reports."""
        reports = {}
        
        # Summary report
        reports['summary'] = self._generate_summary_report(data)
        
        # Detailed analysis report
        reports['detailed_analysis'] = self._generate_detailed_analysis(data)
        
        # Recommendations report
        reports['recommendations'] = self._generate_recommendations(data)
        
        # Quality assessment report
        reports['quality_assessment'] = self._generate_quality_assessment(data)
        
        return reports

    def _generate_summary_report(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Generate a summary report."""
        scan_result = data.get('scan_result', {})
        analyze_result = data.get('analyze_result', {})
        verify_result = data.get('verify_result', {})
        
        summary = {
            'processing_status': 'completed',
            'timestamp': datetime.now().isoformat(),
            'overview': {
                'total_receipts': 1,
                'successful_extractions': 1 if scan_result.get('success') else 0,
                'failed_extractions': 0 if scan_result.get('success') else 1,
                'average_confidence': scan_result.get('confidence_score', 0.0)
            }
        }
        
        if analyze_result.get('success'):
            extracted_data = analyze_result.get('extracted_data', {})
            summary['extracted_data'] = {
                'vendor': extracted_data.get('vendor_name', 'Unknown'),
                'date': extracted_data.get('date', 'Unknown'),
                'total_amount': extracted_data.get('total_amount', '0.00'),
                'category': extracted_data.get('category', 'OTHER')
            }
        
        if verify_result.get('success'):
            verification_results = verify_result.get('verification_results', {})
            summary['verification'] = {
                'overall_score': verification_results.get('overall_score', 0.0),
                'issues_found': len(verification_results.get('issues', [])),
                'recommendations': len(verification_results.get('recommendations', []))
            }
        
        return summary

    def _generate_detailed_analysis(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Generate detailed analysis report."""
        analyze_result = data.get('analyze_result', {})
        scan_result = data.get('scan_result', {})
        
        if not analyze_result.get('success'):
            return {'error': 'No analysis data available'}
        
        extracted_data = analyze_result.get('extracted_data', {})
        
        detailed_analysis = {
            'vendor_analysis': {
                'name': extracted_data.get('vendor_name', 'Unknown'),
                'confidence': extracted_data.get('vendor_confidence', 0.0)
            },
            'date_analysis': {
                'date': extracted_data.get('date', 'Unknown'),
                'parsed_date': extracted_data.get('parsed_date'),
                'confidence': extracted_data.get('date_confidence', 0.0)
            },
            'amount_analysis': {
                'total_amount': extracted_data.get('total_amount', '0.00'),
                'subtotal': extracted_data.get('subtotal', '0.00'),
                'tax_amount': extracted_data.get('tax_amount', '0.00'),
                'currency': extracted_data.get('currency', 'USD')
            },
            'items_analysis': {
                'total_items': len(extracted_data.get('items', [])),
                'items': extracted_data.get('items', [])
            },
            'category_analysis': {
                'category': extracted_data.get('category', 'OTHER'),
                'confidence': extracted_data.get('category_confidence', 0.0)
            }
        }
        
        # Add OCR engine analysis if available
        if scan_result.get('success'):
            ocr_engine = scan_result.get('ocr_engine', 'unknown')
            all_results = scan_result.get('all_results', {})
            comparison_metrics = scan_result.get('comparison_metrics', {})
            
            detailed_analysis['ocr_analysis'] = {
                'selected_engine': ocr_engine,
                'engines_tested': comparison_metrics.get('engines_tested', []),
                'successful_engines': comparison_metrics.get('successful_engines', []),
                'failed_engines': comparison_metrics.get('failed_engines', []),
                'engine_rankings': comparison_metrics.get('engine_rankings', []),
                'confidence_comparison': comparison_metrics.get('confidence_comparison', {}),
                'processing_time_comparison': comparison_metrics.get('processing_time_comparison', {}),
                'text_length_comparison': comparison_metrics.get('text_length_comparison', {}),
                'best_engine': comparison_metrics.get('best_engine', ocr_engine)
            }
            
            # Add detailed engine results
            if all_results:
                detailed_analysis['ocr_engine_details'] = {}
                for engine_name, result in all_results.items():
                    if result.get('processing_status') == 'success':
                        detailed_analysis['ocr_engine_details'][engine_name] = {
                            'confidence_score': result.get('confidence_score', 0.0),
                            'processing_time': result.get('processing_time', 0.0),
                            'text_length': result.get('text_length', 0),
                            'word_count': result.get('word_count', 0),
                            'page_count': result.get('page_count', 0)
                        }
                    else:
                        detailed_analysis['ocr_engine_details'][engine_name] = {
                            'error': result.get('error', 'Unknown error'),
                            'processing_status': 'failed'
                        }
        
        return detailed_analysis

    def _generate_recommendations(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Generate recommendations based on analysis."""
        verify_result = data.get('verify_result', {})
        scan_result = data.get('scan_result', {})
        recommendations = {
            'general_recommendations': [
                'Ensure receipts are scanned at high resolution for better OCR accuracy',
                'Verify extracted amounts match the original receipt',
                'Check vendor names for consistency across receipts'
            ],
            'quality_improvements': [],
            'data_validation': [],
            'ocr_engine_recommendations': []
        }
        
        # Add OCR engine recommendations
        if scan_result.get('success'):
            ocr_engine = scan_result.get('ocr_engine', 'unknown')
            comparison_metrics = scan_result.get('comparison_metrics', {})
            best_engine = comparison_metrics.get('best_engine', ocr_engine)
            
            if best_engine != ocr_engine:
                recommendations['ocr_engine_recommendations'].append(
                    f"Consider using {best_engine} instead of {ocr_engine} for better results"
                )
            
            failed_engines = comparison_metrics.get('failed_engines', [])
            if failed_engines:
                recommendations['ocr_engine_recommendations'].append(
                    f"Failed OCR engines: {', '.join(failed_engines)}. Check system dependencies."
                )
            
            successful_engines = comparison_metrics.get('successful_engines', [])
            if len(successful_engines) < 2:
                recommendations['ocr_engine_recommendations'].append(
                    "Only one OCR engine succeeded. Consider installing additional OCR libraries."
                )
            
            # Performance recommendations
            processing_times = comparison_metrics.get('processing_time_comparison', {})
            if processing_times:
                fastest_engine = min(processing_times.items(), key=lambda x: x[1])[0]
                slowest_engine = max(processing_times.items(), key=lambda x: x[1])[0]
                
                if processing_times[fastest_engine] * 3 < processing_times[slowest_engine]:
                    recommendations['ocr_engine_recommendations'].append(
                        f"{slowest_engine} is significantly slower than {fastest_engine}"
                    )
        
        if verify_result.get('success'):
            verification_results = verify_result.get('verification_results', {})
            issues = verification_results.get('issues', [])
            
            for issue in issues:
                if 'quality' in issue.lower():
                    recommendations['quality_improvements'].append(issue)
                else:
                    recommendations['data_validation'].append(issue)
        
        return recommendations

    def _generate_quality_assessment(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Generate quality assessment report."""
        scan_result = data.get('scan_result', {})
        analyze_result = data.get('analyze_result', {})
        verify_result = data.get('verify_result', {})
        
        quality_assessment = {
            'ocr_quality': {
                'confidence_score': scan_result.get('confidence_score', 0.0),
                'page_count': scan_result.get('page_count', 0),
                'status': 'good' if scan_result.get('confidence_score', 0.0) > 0.7 else 'needs_improvement'
            },
            'extraction_quality': {
                'quality_level': analyze_result.get('extraction_quality', 'LOW'),
                'completeness': self._calculate_completeness_ratio(data),
                'status': 'good' if analyze_result.get('extraction_quality') == 'HIGH' else 'needs_improvement'
            },
            'verification_quality': {
                'overall_score': verify_result.get('verification_results', {}).get('overall_score', 0.0),
                'issues_count': len(verify_result.get('verification_results', {}).get('issues', [])),
                'status': 'good' if verify_result.get('verification_results', {}).get('overall_score', 0.0) > 0.8 else 'needs_improvement'
            }
        }
        
        # Add multi-OCR quality assessment
        if scan_result.get('success'):
            comparison_metrics = scan_result.get('comparison_metrics', {})
            all_results = scan_result.get('all_results', {})
            
            quality_assessment['multi_ocr_quality'] = {
                'engines_tested': len(comparison_metrics.get('engines_tested', [])),
                'successful_engines': len(comparison_metrics.get('successful_engines', [])),
                'failed_engines': len(comparison_metrics.get('failed_engines', [])),
                'selected_engine': scan_result.get('ocr_engine', 'unknown'),
                'best_engine': comparison_metrics.get('best_engine', 'unknown'),
                'engine_rankings': comparison_metrics.get('engine_rankings', []),
                'confidence_variance': self._calculate_confidence_variance(all_results),
                'performance_variance': self._calculate_performance_variance(all_results)
            }
        
        return quality_assessment

    def _calculate_confidence_variance(self, all_results: Dict[str, Any]) -> float:
        """Calculate variance in confidence scores across OCR engines."""
        confidence_scores = []
        for result in all_results.values():
            if result.get('processing_status') == 'success':
                confidence_scores.append(result.get('confidence_score', 0.0))
        
        if len(confidence_scores) < 2:
            return 0.0
        
        mean_confidence = sum(confidence_scores) / len(confidence_scores)
        variance = sum((score - mean_confidence) ** 2 for score in confidence_scores) / len(confidence_scores)
        return variance

    def _calculate_performance_variance(self, all_results: Dict[str, Any]) -> float:
        """Calculate variance in processing times across OCR engines."""
        processing_times = []
        for result in all_results.values():
            if result.get('processing_status') == 'success':
                processing_times.append(result.get('processing_time', 0.0))
        
        if len(processing_times) < 2:
            return 0.0
        
        mean_time = sum(processing_times) / len(processing_times)
        variance = sum((time - mean_time) ** 2 for time in processing_times) / len(processing_times)
        return variance

    async def _generate_visualizations(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Generate visualizations for the data."""
        visualizations = {}
        
        try:
            # Generate confidence distribution chart
            scan_result = data.get('scan_result', {})
            if scan_result.get('success'):
                confidence = scan_result.get('confidence_score', 0.0)
                visualizations['confidence_chart'] = self._create_confidence_chart(confidence)
                
                # Generate multi-OCR comparison charts
                all_results = scan_result.get('all_results', {})
                if all_results:
                    visualizations['ocr_comparison_chart'] = self._create_ocr_comparison_chart(all_results)
                    visualizations['ocr_performance_chart'] = self._create_ocr_performance_chart(all_results)
            
            # Generate amount analysis chart
            analyze_result = data.get('analyze_result', {})
            if analyze_result.get('success'):
                extracted_data = analyze_result.get('extracted_data', {})
                visualizations['amount_breakdown'] = self._create_amount_breakdown(extracted_data)
            
            # Generate quality metrics chart
            visualizations['quality_metrics'] = self._create_quality_metrics_chart(data)
            
        except Exception as e:
            self.log_error(f"Visualization generation failed: {str(e)}")
            visualizations['error'] = str(e)
        
        return visualizations

    def _create_confidence_chart(self, confidence: float) -> Dict[str, Any]:
        """Create confidence score visualization."""
        fig = go.Figure()
        
        fig.add_trace(go.Indicator(
            mode="gauge+number+delta",
            value=confidence * 100,
            domain={'x': [0, 1], 'y': [0, 1]},
            title={'text': "OCR Confidence Score"},
            delta={'reference': 80},
            gauge={
                'axis': {'range': [None, 100]},
                'bar': {'color': "darkblue"},
                'steps': [
                    {'range': [0, 50], 'color': "lightgray"},
                    {'range': [50, 80], 'color': "yellow"},
                    {'range': [80, 100], 'color': "green"}
                ],
                'threshold': {
                    'line': {'color': "red", 'width': 4},
                    'thickness': 0.75,
                    'value': 90
                }
            }
        ))
        
        fig.update_layout(height=300)
        
        return {
            'type': 'gauge',
            'data': fig.to_dict(),
            'title': 'OCR Confidence Score'
        }

    def _create_amount_breakdown(self, extracted_data: Dict[str, Any]) -> Dict[str, Any]:
        """Create amount breakdown visualization."""
        total_raw = extracted_data.get('total_amount', 0)
        subtotal_raw = extracted_data.get('subtotal', 0)
        tax_raw = extracted_data.get('tax_amount', 0)
        
        total = float(total_raw) if total_raw is not None else 0.0
        subtotal = float(subtotal_raw) if subtotal_raw is not None else 0.0
        tax = float(tax_raw) if tax_raw is not None else 0.0
        
        fig = go.Figure(data=[
            go.Bar(
                x=['Subtotal', 'Tax', 'Total'],
                y=[subtotal, tax, total],
                text=[f'${subtotal:.2f}', f'${tax:.2f}', f'${total:.2f}'],
                textposition='auto',
            )
        ])
        
        fig.update_layout(
            title='Amount Breakdown',
            xaxis_title='Amount Type',
            yaxis_title='Amount ($)',
            height=400
        )
        
        return {
            'type': 'bar',
            'data': fig.to_dict(),
            'title': 'Amount Breakdown'
        }

    def _create_quality_metrics_chart(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Create quality metrics visualization."""
        quality_score = self._calculate_quality_score(data)
        completeness_ratio = self._calculate_completeness_ratio(data)
        accuracy_score = self._calculate_accuracy_score(data)
        
        fig = go.Figure()
        
        fig.add_trace(go.Bar(
            x=['Quality Score', 'Completeness', 'Accuracy'],
            y=[quality_score, completeness_ratio, accuracy_score],
            text=[f'{quality_score:.2f}', f'{completeness_ratio:.2f}', f'{accuracy_score:.2f}'],
            textposition='auto',
        ))
        
        fig.update_layout(
            title='Quality Metrics',
            xaxis_title='Metric Type',
            yaxis_title='Score',
            yaxis=dict(range=[0, 1]),
            height=400
        )
        
        return {
            'type': 'bar',
            'data': fig.to_dict(),
            'title': 'Quality Metrics'
        }

    def _create_ocr_comparison_chart(self, all_results: Dict[str, Any]) -> Dict[str, Any]:
        """Create OCR engine comparison visualization."""
        engines = []
        confidence_scores = []
        text_lengths = []
        
        for engine_name, result in all_results.items():
            if result.get('processing_status') == 'success':
                engines.append(engine_name)
                confidence_scores.append(result.get('confidence_score', 0.0) * 100)
                text_lengths.append(result.get('text_length', 0))
        
        if not engines:
            return {'error': 'No successful OCR results to compare'}
        
        fig = make_subplots(
            rows=2, cols=1,
            subplot_titles=('OCR Confidence Scores', 'Text Length Comparison'),
            vertical_spacing=0.1
        )
        
        # Confidence scores
        fig.add_trace(
            go.Bar(x=engines, y=confidence_scores, name='Confidence (%)', marker_color='lightblue'),
            row=1, col=1
        )
        
        # Text lengths
        fig.add_trace(
            go.Bar(x=engines, y=text_lengths, name='Text Length', marker_color='lightgreen'),
            row=2, col=1
        )
        
        fig.update_layout(
            title='OCR Engine Comparison',
            height=600,
            showlegend=False
        )
        
        return {
            'type': 'comparison',
            'data': fig.to_dict(),
            'title': 'OCR Engine Comparison'
        }

    def _create_ocr_performance_chart(self, all_results: Dict[str, Any]) -> Dict[str, Any]:
        """Create OCR performance comparison visualization."""
        engines = []
        processing_times = []
        pages_per_second = []
        
        for engine_name, result in all_results.items():
            if result.get('processing_status') == 'success':
                engines.append(engine_name)
                processing_time = result.get('processing_time', 0.0)
                page_count = result.get('page_count', 1)
                
                processing_times.append(processing_time)
                pages_per_second.append(page_count / processing_time if processing_time > 0 else 0)
        
        if not engines:
            return {'error': 'No successful OCR results to compare'}
        
        fig = make_subplots(
            rows=2, cols=1,
            subplot_titles=('Processing Time (seconds)', 'Pages per Second'),
            vertical_spacing=0.1
        )
        
        # Processing times (lower is better)
        fig.add_trace(
            go.Bar(x=engines, y=processing_times, name='Processing Time', marker_color='lightcoral'),
            row=1, col=1
        )
        
        # Pages per second (higher is better)
        fig.add_trace(
            go.Bar(x=engines, y=pages_per_second, name='Pages/Second', marker_color='lightyellow'),
            row=2, col=1
        )
        
        fig.update_layout(
            title='OCR Performance Comparison',
            height=600,
            showlegend=False
        )
        
        return {
            'type': 'performance',
            'data': fig.to_dict(),
            'title': 'OCR Performance Comparison'
        }

    async def _save_reports(self, reports: Dict[str, Any], visualizations: Dict[str, Any]) -> Dict[str, str]:
        """Save reports to files."""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        report_files = {}
        
        try:
            # Save summary report
            summary_file = os.path.join(self.reports_dir, f"summary_{timestamp}.json")
            with open(summary_file, 'w') as f:
                json.dump(reports['summary'], f, indent=2, default=str)
            report_files['summary'] = summary_file
            
            # Save detailed analysis
            detailed_file = os.path.join(self.reports_dir, f"detailed_analysis_{timestamp}.json")
            with open(detailed_file, 'w') as f:
                json.dump(reports['detailed_analysis'], f, indent=2, default=str)
            report_files['detailed_analysis'] = detailed_file
            
            # Save recommendations
            recommendations_file = os.path.join(self.reports_dir, f"recommendations_{timestamp}.json")
            with open(recommendations_file, 'w') as f:
                json.dump(reports['recommendations'], f, indent=2, default=str)
            report_files['recommendations'] = recommendations_file
            
            # Save quality assessment
            quality_file = os.path.join(self.reports_dir, f"quality_assessment_{timestamp}.json")
            with open(quality_file, 'w') as f:
                json.dump(reports['quality_assessment'], f, indent=2, default=str)
            report_files['quality_assessment'] = quality_file
            
            # Save visualizations
            viz_file = os.path.join(self.reports_dir, f"visualizations_{timestamp}.json")
            with open(viz_file, 'w') as f:
                json.dump(visualizations, f, indent=2, default=str)
            report_files['visualizations'] = viz_file
            
            self.log_info(f"Reports saved to {self.reports_dir}")
            
        except Exception as e:
            self.log_error(f"Failed to save reports: {str(e)}")
        
        return report_files 