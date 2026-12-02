"""
Document Processing Tools

This module provides tools for processing multiple document formats (PDF, TXT, DOC, DOCX),
extracting text, and handling images/flowcharts from guidelines and architecture documents.
"""

import os
import io
from typing import List, Dict, Any, Optional, Tuple
from pathlib import Path
import PyPDF2
from pdf2image import convert_from_path
from PIL import Image
import base64
from docx import Document

class MultiFormatDocumentProcessor:
    """Class for processing multiple document formats and extracting content."""
    
    def __init__(self, max_file_size_mb: int = 50):
        self.max_file_size_mb = max_file_size_mb
        self.max_file_size_bytes = max_file_size_mb * 1024 * 1024
        self.supported_formats = {
            '.pdf': self._process_pdf,
            '.txt': self._process_txt,
            '.doc': self._process_doc,
            '.docx': self._process_docx
        }
    
    def validate_file(self, file_path: str) -> bool:
        """Validate if the file exists, is supported format, and within size limits."""
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"File not found: {file_path}")
        
        file_extension = Path(file_path).suffix.lower()
        if file_extension not in self.supported_formats:
            supported = ', '.join(self.supported_formats.keys())
            raise ValueError(f"Unsupported file format: {file_extension}. Supported formats: {supported}")
        
        file_size = os.path.getsize(file_path)
        if file_size > self.max_file_size_bytes:
            raise ValueError(f"File size ({file_size / 1024 / 1024:.2f}MB) exceeds limit ({self.max_file_size_mb}MB)")
        
        return True
    
    def extract_text_from_document(self, file_path: str) -> Dict[str, Any]:
        """
        Extract text content from supported document formats.
        
        Args:
            file_path: Path to the document file
            
        Returns:
            Dict containing extracted text and metadata
        """
        self.validate_file(file_path)
        
        file_extension = Path(file_path).suffix.lower()
        processor_func = self.supported_formats[file_extension]
        
        return processor_func(file_path)
    
    def _process_txt(self, file_path: str) -> Dict[str, Any]:
        """Process TXT files."""
        result = {
            'file_path': file_path,
            'file_type': 'txt',
            'total_pages': 1,
            'pages': [],
            'full_text': '',
            'metadata': {'file_type': 'text'}
        }
        
        try:
            with open(file_path, 'r', encoding='utf-8') as file:
                content = file.read()
                result['full_text'] = content
                result['pages'].append({
                    'page_number': 1,
                    'text': content
                })
        except UnicodeDecodeError:
            # Try with different encoding
            with open(file_path, 'r', encoding='latin-1') as file:
                content = file.read()
                result['full_text'] = content
                result['pages'].append({
                    'page_number': 1,
                    'text': content
                })
        
        return result
    
    def _process_docx(self, file_path: str) -> Dict[str, Any]:
        """Process DOCX files."""
        result = {
            'file_path': file_path,
            'file_type': 'docx',
            'total_pages': 1,
            'pages': [],
            'full_text': '',
            'metadata': {'file_type': 'docx'}
        }
        
        try:
            doc = Document(file_path)
            
            # Extract text from paragraphs
            full_text = []
            for paragraph in doc.paragraphs:
                if paragraph.text.strip():
                    full_text.append(paragraph.text)
            
            # Extract text from tables
            for table in doc.tables:
                for row in table.rows:
                    for cell in row.cells:
                        if cell.text.strip():
                            full_text.append(cell.text)
            
            content = '\n'.join(full_text)
            result['full_text'] = content
            result['pages'].append({
                'page_number': 1,
                'text': content
            })
            
            # Add document properties as metadata
            if hasattr(doc.core_properties, 'author') and doc.core_properties.author:
                result['metadata']['author'] = doc.core_properties.author
            if hasattr(doc.core_properties, 'title') and doc.core_properties.title:
                result['metadata']['title'] = doc.core_properties.title
                
        except Exception as e:
            raise RuntimeError(f"Error processing DOCX {file_path}: {str(e)}")
        
        return result
    
    def _process_doc(self, file_path: str) -> Dict[str, Any]:
        """Process DOC files (legacy format)."""
        # For DOC files, we'll try to handle them as text or suggest conversion
        result = {
            'file_path': file_path,
            'file_type': 'doc',
            'total_pages': 1,
            'pages': [],
            'full_text': '',
            'metadata': {'file_type': 'doc', 'note': 'Legacy DOC format - consider converting to DOCX'}
        }
        
        # Note: python-docx doesn't support .doc files
        # For production, you might want to use python-docx2txt or other libraries
        # For now, we'll return a message suggesting conversion
        content = f"[DOC file detected: {file_path}]\n\nNote: Legacy DOC format is not fully supported. Please convert to DOCX, PDF, or TXT format for better text extraction."
        
        result['full_text'] = content
        result['pages'].append({
            'page_number': 1,
            'text': content
        })
        
        return result
    
    def _process_pdf(self, file_path: str) -> Dict[str, Any]:
        """Process PDF files."""
        return self.extract_text_from_pdf(file_path)
    
    def extract_text_from_pdf(self, file_path: str) -> Dict[str, Any]:
        """
        Extract text content from PDF file.
        
        Args:
            file_path: Path to the PDF file
            
        Returns:
            Dict containing extracted text and metadata
        """
        self.validate_file(file_path)
        
        result = {
            'file_path': file_path,
            'total_pages': 0,
            'pages': [],
            'full_text': '',
            'metadata': {}
        }
        
        try:
            with open(file_path, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)
                result['total_pages'] = len(pdf_reader.pages)
                result['metadata'] = pdf_reader.metadata or {}
                
                for page_num, page in enumerate(pdf_reader.pages):
                    page_text = page.extract_text()
                    result['pages'].append({
                        'page_number': page_num + 1,
                        'text': page_text
                    })
                    result['full_text'] += f"\n--- Page {page_num + 1} ---\n{page_text}\n"
                    
        except Exception as e:
            raise RuntimeError(f"Error processing PDF {file_path}: {str(e)}")
        
        return result
    
    def extract_images_from_pdf(self, file_path: str, output_dir: str = None) -> List[Dict[str, Any]]:
        """
        Extract images from PDF file.
        
        Args:
            file_path: Path to the PDF file
            output_dir: Directory to save extracted images (optional)
            
        Returns:
            List of image information dictionaries
        """
        self.validate_file(file_path)
        
        if output_dir:
            os.makedirs(output_dir, exist_ok=True)
        
        images_info = []
        
        try:
            # Convert PDF pages to images
            images = convert_from_path(file_path, dpi=150)
            
            for i, image in enumerate(images):
                image_info = {
                    'page_number': i + 1,
                    'image_object': image,
                    'width': image.width,
                    'height': image.height,
                    'format': image.format or 'PNG'
                }
                
                # Save image if output directory is specified
                if output_dir:
                    image_filename = f"page_{i + 1}.png"
                    image_path = os.path.join(output_dir, image_filename)
                    image.save(image_path, 'PNG')
                    image_info['saved_path'] = image_path
                
                # Convert to base64 for potential LLM processing
                buffer = io.BytesIO()
                image.save(buffer, format='PNG')
                image_info['base64'] = base64.b64encode(buffer.getvalue()).decode()
                
                images_info.append(image_info)
                
        except Exception as e:
            raise RuntimeError(f"Error extracting images from PDF {file_path}: {str(e)}")
        
        return images_info


class VisualDocumentProcessor:
    """Enhanced document processor with vision analysis capabilities."""
    
    def __init__(self, vision_provider: str = 'openai'):
        self.document_processor = MultiFormatDocumentProcessor()
        self.vision_provider = vision_provider
        
    def process_document_with_vision(self, file_path: str) -> Dict[str, Any]:
        """
        Process a document with both text and visual analysis.
        
        Args:
            file_path: Path to the document
            
        Returns:
            Combined text and visual analysis results
        """
        result = {
            'file_path': file_path,
            'success': False,
            'text_analysis': None,
            'visual_analysis': None,
            'error': None
        }
        
        try:
            # Extract text content
            text_data = self.document_processor.extract_text_from_document(file_path)
            result['text_analysis'] = text_data
            
            # Extract and analyze images if PDF
            if file_path.lower().endswith('.pdf'):
                try:
                    from .vision_analysis import create_vision_analysis_tool
                    
                    # Extract images
                    images_data = self.document_processor.extract_images_from_pdf(file_path)
                    
                    if images_data:
                        # Analyze images with vision AI
                        vision_tool = create_vision_analysis_tool(self.vision_provider)
                        visual_analysis = vision_tool.run(images_data, "comprehensive")
                        result['visual_analysis'] = visual_analysis
                        
                        print(f"Completed vision analysis of {len(images_data)} diagrams")
                    else:
                        result['visual_analysis'] = {
                            'success': True,
                            'message': 'No diagrams found in PDF',
                            'total_diagrams': 0
                        }
                        
                except ImportError:
                    result['visual_analysis'] = {
                        'success': False,
                        'error': 'Vision analysis dependencies not available'
                    }
                except Exception as e:
                    result['visual_analysis'] = {
                        'success': False,
                        'error': f'Vision analysis failed: {str(e)}'
                    }
            else:
                result['visual_analysis'] = {
                    'success': True,
                    'message': 'Visual analysis only supported for PDF files',
                    'total_diagrams': 0
                }
            
            result['success'] = True
            return result
            
        except Exception as e:
            result['error'] = str(e)
            return result


class DocumentAnalysisTool:
    """Custom tool for analyzing documents."""
    
    def __init__(self, enable_vision: bool = True, vision_provider: str = 'openai'):
        self.name = "Enhanced Document Analysis Tool"
        self.description = "Analyzes architecture documents with text and visual analysis capabilities"
        self.document_processor = MultiFormatDocumentProcessor()
        self.enable_vision = enable_vision
        self.vision_provider = vision_provider
        
        if enable_vision:
            self.visual_processor = VisualDocumentProcessor(vision_provider)
    
    def run(self, file_path: str, analysis_type: str = "full") -> Dict[str, Any]:
        """
        Run enhanced document analysis with optional vision capabilities.
        
        Args:
            file_path: Path to the document to analyze (PDF, TXT, DOC, DOCX)
            analysis_type: Type of analysis ('text', 'images', 'vision', 'full')
            
        Returns:
            Analysis results
        """
        try:
            result = {
                'file_path': file_path,
                'analysis_type': analysis_type,
                'success': True,
                'error': None,
                'vision_enabled': self.enable_vision
            }
            
            if analysis_type in ['text', 'full']:
                text_data = self.document_processor.extract_text_from_document(file_path)
                result['text_analysis'] = text_data
            
            # Basic image extraction
            if analysis_type in ['images', 'full'] and file_path.lower().endswith('.pdf'):
                images_data = self.document_processor.extract_images_from_pdf(file_path)
                result['images_analysis'] = {
                    'total_images': len(images_data),
                    'images': images_data
                }
            elif analysis_type in ['images', 'full']:
                result['images_analysis'] = {
                    'total_images': 0,
                    'images': [],
                    'note': 'Image extraction only supported for PDF files'
                }
            
            # Enhanced vision analysis
            if analysis_type in ['vision', 'full'] and self.enable_vision:
                vision_result = self.visual_processor.process_document_with_vision(file_path)
                result['vision_analysis'] = vision_result.get('visual_analysis')
                
                # Merge text analysis if not already done
                if analysis_type == 'vision' and not result.get('text_analysis'):
                    result['text_analysis'] = vision_result.get('text_analysis')
            elif analysis_type in ['vision', 'full']:
                result['vision_analysis'] = {
                    'success': False,
                    'message': 'Vision analysis disabled or not available'
                }
            
            return result
            
        except Exception as e:
            return {
                'file_path': file_path,
                'analysis_type': analysis_type,
                'success': False,
                'error': str(e)
            }


class GuidelinesLoader:
    """Class for loading and managing guidelines documents."""
    
    def __init__(self, guidelines_path: str):
        self.guidelines_path = Path(guidelines_path)
        self.document_processor = MultiFormatDocumentProcessor()
        self.loaded_guidelines = {}
    
    def load_all_guidelines(self) -> Dict[str, Dict[str, Any]]:
        """Load all guideline documents from the guidelines directory."""
        if not self.guidelines_path.exists():
            raise FileNotFoundError(f"Guidelines directory not found: {self.guidelines_path}")
        
        guidelines = {}
        
        # Support multiple formats for guidelines
        for pattern in ['*.pdf', '*.txt', '*.docx', '*.doc']:
            for doc_file in self.guidelines_path.glob(pattern):
                try:
                    guideline_data = self.document_processor.extract_text_from_document(str(doc_file))
                    guideline_name = doc_file.stem
                    guidelines[guideline_name] = guideline_data
                    
                    print(f"Loaded guideline: {guideline_name} ({doc_file.suffix})")
                    
                except Exception as e:
                    print(f"Error loading guideline {doc_file}: {str(e)}")
        
        self.loaded_guidelines = guidelines
        return guidelines
    
    def get_guideline(self, name: str) -> Optional[Dict[str, Any]]:
        """Get a specific guideline by name."""
        return self.loaded_guidelines.get(name)
    
    def search_guidelines(self, search_term: str) -> List[Dict[str, Any]]:
        """Search for a term across all loaded guidelines."""
        results = []
        
        for name, guideline in self.loaded_guidelines.items():
            if search_term.lower() in guideline['full_text'].lower():
                # Find relevant pages
                relevant_pages = []
                for page in guideline['pages']:
                    if search_term.lower() in page['text'].lower():
                        relevant_pages.append(page)
                
                results.append({
                    'guideline_name': name,
                    'relevant_pages': relevant_pages,
                    'total_matches': len(relevant_pages)
                })
        
        return results


# Initialize document analysis tools
document_analysis_tool = DocumentAnalysisTool(enable_vision=True)
vision_enabled_tool = DocumentAnalysisTool(enable_vision=True, vision_provider='openai')
text_only_tool = DocumentAnalysisTool(enable_vision=False)