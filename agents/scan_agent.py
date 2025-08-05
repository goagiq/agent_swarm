import easyocr
from pdf2image import convert_from_path
import cv2
import numpy as np
from PIL import Image
import os
from typing import Dict, Any, List, Tuple
import time
import pytesseract
import io
import base64
import magic
import mimetypes

# Try to import keras_ocr
try:
    import keras_ocr
    KERAS_OCR_AVAILABLE = True
except ImportError:
    KERAS_OCR_AVAILABLE = False
    print("Warning: keras_ocr not available. Install with: pip install keras-ocr")

# Try to import pdfplumber for PDFToText functionality
try:
    import pdfplumber
    PDFPLUMBER_AVAILABLE = True
except ImportError:
    PDFPLUMBER_AVAILABLE = False
    print("Warning: pdfplumber not available. Install with: pip install pdfplumber")

from .base_agent import BaseAgent


class ScanAgent(BaseAgent):
    """
    Agent responsible for scanning receipts using appropriate methods based on file type.
    
    Supports multiple file formats:
    - PDF files: Uses PDF-to-text for text-based PDFs, OCR for image-based PDFs
    - Image files: JPEG, PNG, GIF, BMP, TIFF - all processed with OCR
    
    Processing Logic:
    - PDF files: Analyzes content to determine if text-based or image-based
    - Text-based PDFs: Uses PDF-to-text extraction (faster, more accurate)
    - Image-based PDFs: Uses OCR engines (slower but handles scanned documents)
    - Image files: Always uses OCR engines
    """

    def __init__(self):
        super().__init__("ScanAgent")
        
        # Initialize OCR engines
        self.ocr_engines = {}
        self._initialize_ocr_engines()
        
        # Define supported file types
        self.supported_file_types = {
            'pdf': ['application/pdf'],
            'image': ['image/jpeg', 'image/png', 'image/gif', 'image/bmp', 'image/tiff']
        }
        
        self.supported_extensions = {
            'pdf': ['.pdf'],
            'image': ['.jpg', '.jpeg', '.png', '.gif', '.bmp', '.tiff', '.tif']
        }
        
        self.log_info("ScanAgent initialized with multiple OCR engines")
    
    def get_supported_file_types(self) -> Dict[str, List[str]]:
        """Get list of supported file types and extensions."""
        return {
            'file_types': self.supported_file_types,
            'extensions': self.supported_extensions,
            'description': {
                'pdf': 'PDF files (text-based or image-based)',
                'image': 'Image files (JPEG, PNG, GIF, BMP, TIFF)'
            }
        }

    def _initialize_ocr_engines(self):
        """Initialize all available OCR engines."""
        try:
            # EasyOCR
            self.ocr_engines['easyocr'] = easyocr.Reader(['en'], gpu=False)
            self.log_info("EasyOCR initialized successfully")
        except Exception as e:
            self.log_warning(f"Failed to initialize EasyOCR: {str(e)}")
            self.ocr_engines['easyocr'] = None

        try:
            # Keras OCR
            if KERAS_OCR_AVAILABLE:
                self.ocr_engines['keras_ocr'] = keras_ocr.pipeline.Pipeline()
                self.log_info("Keras OCR initialized successfully")
            else:
                self.ocr_engines['keras_ocr'] = None
                self.log_info("Keras OCR not available")
        except Exception as e:
            self.log_warning(f"Failed to initialize Keras OCR: {str(e)}")
            self.ocr_engines['keras_ocr'] = None

        # Pytesseract doesn't need initialization
        self.ocr_engines['pytesseract'] = 'available'
        self.log_info("Pytesseract available")

        # PDFPlumber for direct PDF text extraction
        if PDFPLUMBER_AVAILABLE:
            self.ocr_engines['pdfplumber'] = 'available'
            self.log_info("PDFPlumber available for direct text extraction")
        else:
            self.ocr_engines['pdfplumber'] = None

    def _detect_file_type(self, file_path: str) -> Dict[str, Any]:
        """
        Detect the actual file type using magic numbers and content analysis.
        Returns dict with file_type, mime_type, and confidence.
        """
        try:
            # Use python-magic to detect file type from content
            mime_type = magic.from_file(file_path, mime=True)
            
            # Additional analysis for better detection
            with open(file_path, 'rb') as f:
                header = f.read(1024)  # Read first 1KB for analysis
            
            # Check for PDF magic number
            if header.startswith(b'%PDF'):
                # Additional check to determine if PDF contains images or is text-based
                pdf_type = self._analyze_pdf_content(file_path)
                return {
                    'file_type': 'pdf',
                    'pdf_type': pdf_type,  # 'text_based' or 'image_based'
                    'mime_type': 'application/pdf',
                    'confidence': 'high',
                    'detection_method': 'magic_number',
                    'processing_method': 'pdf_to_text' if pdf_type == 'text_based' else 'ocr'
                }
            
            # Check for image magic numbers
            image_signatures = {
                b'\xff\xd8\xff': 'jpeg',
                b'\x89PNG\r\n\x1a\n': 'png',
                b'GIF87a': 'gif',
                b'GIF89a': 'gif',
                b'BM': 'bmp',
                b'II*\x00': 'tiff',
                b'MM\x00*': 'tiff'
            }
            
            for signature, img_type in image_signatures.items():
                if header.startswith(signature):
                    return {
                        'file_type': 'image',
                        'image_type': img_type,
                        'mime_type': f'image/{img_type}',
                        'confidence': 'high',
                        'detection_method': 'magic_number',
                        'processing_method': 'ocr'
                    }
            
            # Fallback to MIME type detection
            if mime_type.startswith('application/pdf'):
                pdf_type = self._analyze_pdf_content(file_path)
                return {
                    'file_type': 'pdf',
                    'pdf_type': pdf_type,
                    'mime_type': mime_type,
                    'confidence': 'medium',
                    'detection_method': 'mime_type',
                    'processing_method': 'pdf_to_text' if pdf_type == 'text_based' else 'ocr'
                }
            elif mime_type.startswith('image/'):
                return {
                    'file_type': 'image',
                    'image_type': mime_type.split('/')[-1],
                    'mime_type': mime_type,
                    'confidence': 'medium',
                    'detection_method': 'mime_type',
                    'processing_method': 'ocr'
                }
            else:
                # Try to open as image to see if it's a valid image file
                try:
                    with Image.open(file_path) as img:
                        return {
                            'file_type': 'image',
                            'image_type': img.format.lower(),
                            'mime_type': f'image/{img.format.lower()}',
                            'confidence': 'medium',
                            'detection_method': 'pil_validation',
                            'processing_method': 'ocr'
                        }
                except:
                    pass
                
                return {
                    'file_type': 'unknown',
                    'mime_type': mime_type,
                    'confidence': 'low',
                    'detection_method': 'mime_type',
                    'processing_method': 'unknown'
                }
                
        except Exception as e:
            self.log_error(f"Error detecting file type: {str(e)}")
            return {
                'file_type': 'unknown',
                'mime_type': 'unknown',
                'confidence': 'low',
                'detection_method': 'error',
                'processing_method': 'unknown',
                'error': str(e)
            }

    def _analyze_pdf_content(self, pdf_path: str) -> str:
        """
        Analyze PDF content to determine if it's text-based or image-based.
        Returns 'text_based' or 'image_based'.
        """
        if not PDFPLUMBER_AVAILABLE:
            # If pdfplumber is not available, assume image-based for safety
            return 'image_based'
        
        try:
            with pdfplumber.open(pdf_path) as pdf:
                total_text_length = 0
                total_pages = len(pdf.pages)
                
                for page in pdf.pages:
                    text = page.extract_text()
                    if text:
                        total_text_length += len(text.strip())
                
                # Calculate average text length per page
                avg_text_length = total_text_length / total_pages if total_pages > 0 else 0
                
                # If average text length is significant, consider it text-based
                # Threshold: 50 characters per page
                if avg_text_length > 50:
                    return 'text_based'
                else:
                    return 'image_based'
                    
        except Exception as e:
            self.log_warning(f"Error analyzing PDF content: {str(e)}")
            # Default to image-based for safety
            return 'image_based'

    async def process(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Process receipt using appropriate method based on detected file type."""
        try:
            # Support multiple input parameter names
            file_path = data.get('pdf_path') or data.get('file_path') or data.get('image_path')
            if not file_path or not os.path.exists(file_path):
                return {
                    'processing_status': 'failed',
                    'error': f'File not found: {file_path}'
                }

            self.log_info(f"Processing file: {file_path}")
            start_time = time.time()

            # Detect file type
            file_info = self._detect_file_type(file_path)
            self.log_info(f"Detected file type: {file_info}")

            # Validate supported file types
            supported_types = ['pdf', 'image']
            if file_info['file_type'] not in supported_types:
                return {
                    'processing_status': 'failed',
                    'error': f'Unsupported file type: {file_info["file_type"]}. Supported types: {", ".join(supported_types)}',
                    'file_info': file_info
                }

            # Process based on file type and processing method
            if file_info['file_type'] == 'pdf':
                result = await self._process_pdf_file(file_path, file_info)
            elif file_info['file_type'] == 'image':
                result = await self._process_image_file(file_path, file_info)
            else:
                return {
                    'processing_status': 'failed',
                    'error': f'Unsupported file type: {file_info["file_type"]}',
                    'file_info': file_info
                }
            
            processing_time = time.time() - start_time
            result['processing_time'] = processing_time
            result['file_info'] = file_info

            self.log_info(f"Processing completed in {processing_time:.2f}s")

            return result

        except Exception as e:
            self.log_error(f"Processing failed: {str(e)}")
            return {
                'processing_status': 'failed',
                'error': str(e)
            }

    async def _process_pdf_file(self, pdf_path: str, file_info: Dict[str, Any]) -> Dict[str, Any]:
        """Process PDF file using intelligent method selection."""
        pdf_type = file_info.get('pdf_type', 'image_based')
        processing_method = file_info.get('processing_method', 'ocr')
        
        self.log_info(f"Processing PDF file: {pdf_type}, method: {processing_method}")
        
        if processing_method == 'pdf_to_text' and pdf_type == 'text_based':
            # Use PDF-to-text for text-based PDFs
            self.log_info("Using PDF-to-text extraction for text-based PDF")
            pdf_text_result = self._extract_with_pdfplumber(pdf_path)
            
            if (pdf_text_result['processing_status'] == 'success' and 
                len(pdf_text_result.get('extracted_text', '').strip()) > 0):
                
                self.log_info("PDF-to-text extraction successful")
                return {
                    'processing_status': 'success',
                    'extraction_method': 'pdf_to_text',
                    'pdf_type': pdf_type,
                    'extracted_text': pdf_text_result['extracted_text'],
                    'confidence_score': pdf_text_result['confidence_score'],
                    'page_count': pdf_text_result['page_count'],
                    'text_length': pdf_text_result['text_length'],
                    'word_count': pdf_text_result['word_count'],
                    'ocr_engine': 'pdfplumber'
                }
            else:
                self.log_info("PDF-to-text failed, falling back to OCR")
                return await self._process_pdf_with_ocr(pdf_path)
        else:
            # Use OCR for image-based PDFs or when processing_method is 'ocr'
            self.log_info("Using OCR for image-based PDF")
            return await self._process_pdf_with_ocr(pdf_path)

    async def _process_pdf_with_ocr(self, pdf_path: str) -> Dict[str, Any]:
        """Process PDF file using OCR (fallback method)."""
        self.log_info("Processing PDF with OCR engines")
        
        # Get all OCR results
        ocr_results = await self._process_with_all_engines(pdf_path)
        
        # Select the best result
        best_result = self._select_best_result(ocr_results)
        
        # Add comparison metrics
        comparison_metrics = self._generate_comparison_metrics(ocr_results)
        best_result['comparison_metrics'] = comparison_metrics
        best_result['all_results'] = ocr_results
        best_result['extraction_method'] = 'ocr'

        return best_result

    async def _process_image_file(self, image_path: str, file_info: Dict[str, Any]) -> Dict[str, Any]:
        """Process image file using OCR engines."""
        image_type = file_info.get('image_type', 'unknown')
        self.log_info(f"Processing image file ({image_type}) with OCR engines")
        
        # Validate image type
        supported_image_types = ['jpeg', 'jpg', 'png', 'gif', 'bmp', 'tiff', 'tif']
        if image_type.lower() not in supported_image_types:
            self.log_warning(f"Unsupported image type: {image_type}, attempting to process anyway")
        
        # Load image
        try:
            image = Image.open(image_path)
            
            # Convert GIF to RGB if needed (GIFs can have transparency)
            if image_type.lower() == 'gif':
                if image.mode in ('RGBA', 'LA', 'P'):
                    # Convert to RGB for better OCR compatibility
                    background = Image.new('RGB', image.size, (255, 255, 255))
                    if image.mode == 'P':
                        image = image.convert('RGBA')
                    background.paste(image, mask=image.split()[-1] if image.mode in ('RGBA', 'LA') else None)
                    image = background
                    self.log_info("Converted GIF to RGB for better OCR compatibility")
            
            image_np = np.array(image)
        except Exception as e:
            return {
                'processing_status': 'failed',
                'error': f'Failed to load image: {str(e)}'
            }

        # Process with all OCR engines
        ocr_results = {}
        
        for engine_name, engine in self.ocr_engines.items():
            if engine is None or engine_name == 'pdfplumber':
                continue
                
            try:
                self.log_info(f"Processing image with {engine_name}")
                engine_start_time = time.time()
                
                if engine_name == 'easyocr':
                    result = self._ocr_with_easyocr(image_np, engine)
                elif engine_name == 'pytesseract':
                    result = self._ocr_with_pytesseract(image_np)
                elif engine_name == 'keras_ocr':
                    result = self._ocr_with_keras_ocr(image_np, engine)
                else:
                    continue
                
                engine_time = time.time() - engine_start_time
                result['processing_time'] = engine_time
                result['ocr_engine'] = engine_name
                
                ocr_results[engine_name] = result
                self.log_info(f"{engine_name} completed in {engine_time:.2f}s")
                
            except Exception as e:
                self.log_error(f"Failed to process with {engine_name}: {str(e)}")
                ocr_results[engine_name] = {
                    'processing_status': 'failed',
                    'error': str(e),
                    'ocr_engine': engine_name
                }

        # Select the best result
        best_result = self._select_best_result(ocr_results)
        
        # Add comparison metrics
        comparison_metrics = self._generate_comparison_metrics(ocr_results)
        best_result['comparison_metrics'] = comparison_metrics
        best_result['all_results'] = ocr_results
        best_result['extraction_method'] = 'ocr'
        best_result['page_count'] = 1  # Images are single page

        return best_result

    async def _process_with_all_engines(self, pdf_path: str) -> Dict[str, Dict[str, Any]]:
        """Process PDF with all available OCR engines."""
        results = {}
        
        # Convert PDF to images for image-based OCR
        try:
            images = convert_from_path(pdf_path)
            self.log_info(f"Converted PDF to {len(images)} images")
        except Exception as e:
            self.log_error(f"Failed to convert PDF to images: {str(e)}")
            images = []

        # Process with each available engine
        for engine_name, engine in self.ocr_engines.items():
            if engine is None:
                continue
                
            try:
                self.log_info(f"Processing with {engine_name}")
                engine_start_time = time.time()
                
                if engine_name == 'pdfplumber':
                    result = self._extract_with_pdfplumber(pdf_path)
                else:
                    result = self._extract_with_image_ocr(images, engine_name, engine)
                
                engine_time = time.time() - engine_start_time
                result['processing_time'] = engine_time
                result['ocr_engine'] = engine_name
                
                results[engine_name] = result
                self.log_info(f"{engine_name} completed in {engine_time:.2f}s")
                
            except Exception as e:
                self.log_error(f"Failed to process with {engine_name}: {str(e)}")
                results[engine_name] = {
                    'processing_status': 'failed',
                    'error': str(e),
                    'ocr_engine': engine_name
                }

        return results

    def _extract_with_pdfplumber(self, pdf_path: str) -> Dict[str, Any]:
        """Extract text directly from PDF using pdfplumber."""
        if not PDFPLUMBER_AVAILABLE:
            return {
                'processing_status': 'failed',
                'error': 'PDFPlumber not available'
            }

        try:
            all_text = []
            total_confidence = 0
            total_confidence_count = 0
            page_count = 0

            with pdfplumber.open(pdf_path) as pdf:
                for page in pdf.pages:
                    page_count += 1
                    text = page.extract_text()
                    if text:
                        all_text.append(text.strip())
                        # PDFPlumber doesn't provide confidence scores, so we estimate
                        # based on text quality
                        confidence = self._estimate_text_confidence(text)
                        total_confidence += confidence
                        total_confidence_count += 1

            extracted_text = '\n'.join(all_text)
            avg_confidence = total_confidence / total_confidence_count if total_confidence_count > 0 else 0.0

            return {
                'processing_status': 'success',
                'extracted_text': extracted_text,
                'confidence_score': avg_confidence,
                'page_count': page_count,
                'text_length': len(extracted_text),
                'word_count': len(extracted_text.split())
            }

        except Exception as e:
            return {
                'processing_status': 'failed',
                'error': str(e)
            }

    def _extract_with_image_ocr(self, images: List[Image.Image], engine_name: str, engine) -> Dict[str, Any]:
        """Extract text from images using specified OCR engine."""
        all_text = []
        total_confidence = 0
        total_confidence_count = 0
        page_count = len(images)

        for i, image in enumerate(images):
            self.log_info(f"Processing page {i + 1}/{page_count} with {engine_name}")
            
            # Convert PIL image to numpy array
            image_np = np.array(image)
            
            # Preprocess image
            processed_image = self._preprocess_image(image_np)
            
            # Extract text based on engine
            if engine_name == 'easyocr':
                result = self._ocr_with_easyocr(processed_image, engine)
            elif engine_name == 'pytesseract':
                result = self._ocr_with_pytesseract(processed_image)
            elif engine_name == 'keras_ocr':
                result = self._ocr_with_keras_ocr(processed_image, engine)
            else:
                continue
            
            if result['processing_status'] == 'success':
                all_text.append(result['extracted_text'])
                total_confidence += result['confidence_score']
                total_confidence_count += 1

        if not all_text:
            return {
                'processing_status': 'failed',
                'error': f'No text extracted with {engine_name}'
            }

        extracted_text = '\n'.join(all_text)
        avg_confidence = total_confidence / total_confidence_count if total_confidence_count > 0 else 0.0

        return {
            'processing_status': 'success',
            'extracted_text': extracted_text,
            'confidence_score': avg_confidence,
            'page_count': page_count,
            'text_length': len(extracted_text),
            'word_count': len(extracted_text.split())
        }

    def _ocr_with_easyocr(self, image: np.ndarray, reader) -> Dict[str, Any]:
        """Extract text using EasyOCR."""
        try:
            results = reader.readtext(image)
            
            if not results:
                return {
                    'processing_status': 'success',
                    'extracted_text': '',
                    'confidence_score': 0.0
                }
            
            # Extract text and confidence scores
            texts = []
            confidences = []
            
            for (bbox, text, confidence) in results:
                texts.append(text)
                confidences.append(confidence)
            
            extracted_text = ' '.join(texts)
            avg_confidence = np.mean(confidences) if confidences else 0.0
            
            return {
                'processing_status': 'success',
                'extracted_text': extracted_text,
                'confidence_score': float(avg_confidence)
            }
            
        except Exception as e:
            return {
                'processing_status': 'failed',
                'error': str(e)
            }

    def _ocr_with_pytesseract(self, image: np.ndarray) -> Dict[str, Any]:
        """Extract text using Pytesseract."""
        try:
            # Convert to grayscale if needed
            if len(image.shape) == 3:
                gray = cv2.cvtColor(image, cv2.COLOR_RGB2GRAY)
            else:
                gray = image
            
            # Extract text
            text = pytesseract.image_to_string(gray)
            
            # Get confidence data
            data = pytesseract.image_to_data(gray, output_type=pytesseract.Output.DICT)
            confidences = [conf for conf in data['conf'] if conf > 0]
            avg_confidence = np.mean(confidences) / 100.0 if confidences else 0.0
            
            return {
                'processing_status': 'success',
                'extracted_text': text.strip(),
                'confidence_score': float(avg_confidence)
            }
            
        except Exception as e:
            return {
                'processing_status': 'failed',
                'error': str(e)
            }

    def _ocr_with_keras_ocr(self, image: np.ndarray, pipeline) -> Dict[str, Any]:
        """Extract text using Keras OCR."""
        try:
            # Convert numpy array to PIL Image for keras-ocr
            pil_image = Image.fromarray(image)
            
            # Extract text
            prediction_groups = pipeline.recognize([pil_image])
            
            if not prediction_groups or not prediction_groups[0]:
                return {
                    'processing_status': 'success',
                    'extracted_text': '',
                    'confidence_score': 0.0
                }
            
            # Extract text and confidence scores
            texts = []
            confidences = []
            
            for (bbox, text, confidence) in prediction_groups[0]:
                texts.append(text)
                confidences.append(confidence)
            
            extracted_text = ' '.join(texts)
            avg_confidence = np.mean(confidences) if confidences else 0.0
            
            return {
                'processing_status': 'success',
                'extracted_text': extracted_text,
                'confidence_score': float(avg_confidence)
            }
            
        except Exception as e:
            return {
                'processing_status': 'failed',
                'error': str(e)
            }

    def _select_best_result(self, ocr_results: Dict[str, Dict[str, Any]]) -> Dict[str, Any]:
        """Select the best OCR result based on confidence and text quality."""
        successful_results = [
            result for result in ocr_results.values()
            if result.get('processing_status') == 'success'
        ]
        
        if not successful_results:
            # Return the first failed result with error information
            failed_results = [
                result for result in ocr_results.values()
                if result.get('processing_status') == 'failed'
            ]
            if failed_results:
                return failed_results[0]
            else:
                return {
                    'processing_status': 'failed',
                    'error': 'No OCR engines available'
                }
        
        # Sort by confidence score and text length
        def score_result(result):
            confidence = result.get('confidence_score', 0.0)
            text_length = len(result.get('extracted_text', ''))
            # Prefer higher confidence, but also consider text length
            return confidence * 0.7 + min(text_length / 1000, 1.0) * 0.3
        
        best_result = max(successful_results, key=score_result)
        
        return best_result

    def _generate_comparison_metrics(self, ocr_results: Dict[str, Dict[str, Any]]) -> Dict[str, Any]:
        """Generate comparison metrics for all OCR results."""
        successful_engines = []
        failed_engines = []
        confidence_comparison = {}
        text_length_comparison = {}
        processing_time_comparison = {}
        
        for engine_name, result in ocr_results.items():
            if result.get('processing_status') == 'success':
                successful_engines.append(engine_name)
                confidence_comparison[engine_name] = result.get('confidence_score', 0.0)
                text_length_comparison[engine_name] = len(result.get('extracted_text', ''))
                processing_time_comparison[engine_name] = result.get('processing_time', 0.0)
            else:
                failed_engines.append(engine_name)
        
        # Determine best engine
        best_engine = None
        if successful_engines:
            best_engine = max(successful_engines, 
                            key=lambda x: confidence_comparison.get(x, 0.0))
        
        return {
            'engines_tested': list(ocr_results.keys()),
            'successful_engines': successful_engines,
            'failed_engines': failed_engines,
            'confidence_comparison': confidence_comparison,
            'text_length_comparison': text_length_comparison,
            'processing_time_comparison': processing_time_comparison,
            'best_engine': best_engine,
            'engine_rankings': sorted(successful_engines, 
                                    key=lambda x: confidence_comparison.get(x, 0.0), 
                                    reverse=True)
        }

    def _estimate_text_confidence(self, text: str) -> float:
        """Estimate confidence score for extracted text based on quality indicators."""
        if not text:
            return 0.0
        
        # Simple heuristics for text quality
        score = 0.5  # Base score
        
        # Check for common receipt elements
        receipt_keywords = ['total', 'amount', 'date', 'receipt', 'tax', 'subtotal', 'payment']
        text_lower = text.lower()
        
        keyword_matches = sum(1 for keyword in receipt_keywords if keyword in text_lower)
        score += min(keyword_matches / len(receipt_keywords), 0.3)
        
        # Check for numbers (receipts typically have amounts)
        import re
        numbers = re.findall(r'\d+\.?\d*', text)
        if numbers:
            score += 0.1
        
        # Check for reasonable text length
        if 10 <= len(text) <= 1000:
            score += 0.1
        
        return min(score, 1.0)

    def _preprocess_image(self, image: np.ndarray) -> np.ndarray:
        """Preprocess image for better OCR results."""
        try:
            # Convert to grayscale if needed
            if len(image.shape) == 3:
                gray = cv2.cvtColor(image, cv2.COLOR_RGB2GRAY)
            else:
                gray = image
            
            # Apply basic preprocessing
            # Resize if too small
            height, width = gray.shape
            if height < 100 or width < 100:
                scale = max(200 / height, 200 / width)
                new_height = int(height * scale)
                new_width = int(width * scale)
                gray = cv2.resize(gray, (new_width, new_height))
            
            # Apply slight blur to reduce noise
            gray = cv2.GaussianBlur(gray, (1, 1), 0)
            
            # Enhance contrast
            gray = cv2.equalizeHist(gray)
            
            return gray
            
        except Exception as e:
            self.log_warning(f"Image preprocessing failed: {str(e)}")
            return image 