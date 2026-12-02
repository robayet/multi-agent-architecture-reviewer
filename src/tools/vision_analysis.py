"""
Vision Analysis Tools for Architecture Diagrams

This module provides specialized tools for analyzing images, diagrams, and flowcharts
from architecture documents using vision-capable LLMs.
"""

import os
import base64
import io
from typing import List, Dict, Any, Optional
from PIL import Image
import openai
import google.generativeai as genai
from anthropic import Anthropic
from langchain_openai import ChatOpenAI


class VisionAnalyzer:
    """Analyzes architecture diagrams and flowcharts using vision-capable LLMs."""
    
    def __init__(self, provider: str = 'openai'):
        """
        Initialize the vision analyzer.
        
        Args:
            provider: Vision LLM provider ('openai', 'gemini', 'anthropic', 'openrouter')
        """
        self.provider = provider
        self.setup_provider()
    
    def setup_provider(self):
        """Set up the vision LLM provider."""
        if self.provider == 'openai':
            self.client = openai.OpenAI(api_key=os.getenv('OPENAI_API_KEY'))
            self.model = "gpt-4-vision-preview"
        elif self.provider == 'openrouter':
            # Use OpenRouter with vision-capable model
            api_key = os.getenv('OPENROUTER_API_KEY') or os.getenv('OPENAI_API_KEY')
            if not api_key:
                raise ValueError("OpenRouter API key not found in environment variables")
            self.client = ChatOpenAI(
                model='qwen/qwen2.5-vl-72b-instruct:free',
                openai_api_key=api_key,
                openai_api_base="https://openrouter.ai/api/v1",
                temperature=0.1,
                max_tokens=1500
            )
            self.model = "qwen/qwen2.5-vl-72b-instruct:free"
        elif self.provider == 'gemini':
            genai.configure(api_key=os.getenv('GOOGLE_API_KEY'))
            self.model = genai.GenerativeModel('gemini-1.5-flash')
        elif self.provider == 'anthropic':
            self.client = Anthropic(api_key=os.getenv('ANTHROPIC_API_KEY'))
            self.model = "claude-3-sonnet-20240229"
        elif self.provider == 'ollama':
            base_url = os.getenv('OLLAMA_BASE_URL', 'http://localhost:11434')
            self.client = openai.OpenAI(
                api_key="ollama",  # Dummy API key for Ollama
                base_url=f"{base_url}/v1"
            )
            self.model = "llava:7b"
        else:
            raise ValueError(f"Unsupported vision provider: {self.provider}")
    
    def analyze_architecture_diagram(self, image_data: str, analysis_type: str = "comprehensive") -> Dict[str, Any]:
        """
        Analyze an architecture diagram using vision AI.
        
        Args:
            image_data: Base64 encoded image data
            analysis_type: Type of analysis ('comprehensive', 'components', 'flow', 'security')
            
        Returns:
            Analysis results
        """
        
        analysis_prompts = {
            "comprehensive": """
            Analyze this architecture diagram comprehensively. Identify:
            1. System components and their relationships
            2. Data flow patterns and directions
            3. Communication protocols and interfaces
            4. Security boundaries and controls
            5. Technology stack and platforms
            6. Scalability and redundancy patterns
            7. Integration points and dependencies
            8. Potential architectural concerns or issues
            
            Provide detailed findings in a structured format.
            """,
            
            "components": """
            Focus on identifying and cataloging all system components in this diagram:
            1. List all visible components/services/systems
            2. Categorize components by type (database, service, gateway, etc.)
            3. Identify component relationships and dependencies
            4. Note any missing or unclear component labels
            """,
            
            "flow": """
            Analyze the data and process flows in this architecture diagram:
            1. Trace all data flow paths and directions
            2. Identify process sequences and workflows
            3. Note synchronous vs asynchronous communication patterns
            4. Identify potential bottlenecks or flow issues
            """,
            
            "security": """
            Focus on security aspects of this architecture diagram:
            1. Identify security boundaries and perimeters
            2. Locate authentication and authorization points
            3. Note encryption and secure communication channels
            4. Identify potential security gaps or vulnerabilities
            5. Assess compliance with security best practices
            """
        }
        
        prompt = analysis_prompts.get(analysis_type, analysis_prompts["comprehensive"])
        
        try:
            if self.provider == 'openai':
                return self._analyze_with_openai(image_data, prompt)
            elif self.provider == 'openrouter':
                return self._analyze_with_openrouter(image_data, prompt)
            elif self.provider == 'gemini':
                return self._analyze_with_gemini(image_data, prompt)
            elif self.provider == 'anthropic':
                return self._analyze_with_anthropic(image_data, prompt)
            elif self.provider == 'ollama':
                return self._analyze_with_ollama(image_data, prompt)
        except Exception as e:
            return {
                'success': False,
                'error': str(e),
                'provider': self.provider,
                'analysis_type': analysis_type
            }
    
    def _analyze_with_openai(self, image_data: str, prompt: str) -> Dict[str, Any]:
        """Analyze image using OpenAI GPT-4 Vision."""
        response = self.client.chat.completions.create(
            model=self.model,
            messages=[
                {
                    "role": "user",
                    "content": [
                        {"type": "text", "text": prompt},
                        {
                            "type": "image_url",
                            "image_url": {
                                "url": f"data:image/png;base64,{image_data}"
                            }
                        }
                    ]
                }
            ],
            max_tokens=1500
        )
        
        return {
            'success': True,
            'provider': 'openai',
            'model': self.model,
            'analysis': response.choices[0].message.content,
            'usage': response.usage.dict() if response.usage else None
        }
    
    def _analyze_with_gemini(self, image_data: str, prompt: str) -> Dict[str, Any]:
        """Analyze image using Google Gemini Vision."""
        # Convert base64 to PIL Image for Gemini
        image_bytes = base64.b64decode(image_data)
        image = Image.open(io.BytesIO(image_bytes))
        
        response = self.model.generate_content([prompt, image])
        
        return {
            'success': True,
            'provider': 'gemini',
            'model': 'gemini-1.5-flash',
            'analysis': response.text,
            'usage': None
        }
    
    def _analyze_with_anthropic(self, image_data: str, prompt: str) -> Dict[str, Any]:
        """Analyze image using Anthropic Claude Vision."""
        message = self.client.messages.create(
            model=self.model,
            max_tokens=1500,
            messages=[
                {
                    "role": "user",
                    "content": [
                        {
                            "type": "image",
                            "source": {
                                "type": "base64",
                                "media_type": "image/png",
                                "data": image_data
                            }
                        },
                        {
                            "type": "text",
                            "text": prompt
                        }
                    ]
                }
            ]
        )
        
        return {
            'success': True,
            'provider': 'anthropic',
            'model': self.model,
            'analysis': message.content[0].text,
            'usage': message.usage.dict() if hasattr(message, 'usage') else None
        }
    def _analyze_with_openrouter(self, image_data: str, prompt: str) -> Dict[str, Any]:
        """Analyze image using OpenRouter with vision-capable model."""
        try:
            # Create message content for vision analysis
            from langchain_core.messages import HumanMessage
            
            message = HumanMessage(
                content=[
                    {"type": "text", "text": prompt},
                    {
                        "type": "image_url",
                        "image_url": {
                            "url": f"data:image/png;base64,{image_data}"
                        }
                    }
                ]
            )
            
            response = self.client.invoke([message])
            
            return {
                'success': True,
                'provider': 'openrouter',
                'model': self.model,
                'analysis': response.content,
                'usage': None
            }
            
        except Exception as e:
            # Fallback: Use text-only analysis with note about image
            try:
                fallback_prompt = f"""
                {prompt}
                
                Note: An architecture diagram image was provided but vision analysis failed. 
                Please provide general guidance for architecture diagram analysis based on the prompt requirements.
                Error: {str(e)}
                """
                
                from langchain_core.messages import HumanMessage
                response = self.client.invoke([HumanMessage(content=fallback_prompt)])
                
                return {
                    'success': True,
                    'provider': 'openrouter',
                    'model': self.model,
                    'analysis': f"[TEXT-ONLY FALLBACK] {response.content}",
                    'usage': None,
                    'note': 'Vision analysis failed, used text-only fallback'
                }
            except Exception as fallback_error:
                raise Exception(f"Vision analysis failed: {str(e)}, Fallback failed: {str(fallback_error)}")

    def _analyze_with_ollama(self, image_data: str, prompt: str) -> Dict[str, Any]:
        """Analyze image using Ollama LLaVA model."""
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {
                        "role": "user",
                        "content": [
                            {"type": "text", "text": prompt},
                            {
                                "type": "image_url",
                                "image_url": {
                                    "url": f"data:image/png;base64,{image_data}"
                                }
                            }
                        ]
                    }
                ],
                max_tokens=1500
            )
            
            return {
                'success': True,
                'provider': 'ollama',
                'model': self.model,
                'analysis': response.choices[0].message.content,
                'usage': response.usage.dict() if response.usage else None
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': str(e),
                'provider': 'ollama',
                'analysis_type': 'comprehensive'
            }

    
    def analyze_multiple_diagrams(self, images_data: List[Dict[str, Any]], 
                                 analysis_type: str = "comprehensive") -> Dict[str, Any]:
        """
        Analyze multiple architecture diagrams and provide consolidated insights.
        
        Args:
            images_data: List of image data dictionaries with base64 and metadata
            analysis_type: Type of analysis to perform
            
        Returns:
            Consolidated analysis results
        """
        individual_analyses = []
        
        for idx, image_info in enumerate(images_data):
            print(f"Analyzing diagram {idx + 1}/{len(images_data)} (Page {image_info.get('page_number', 'Unknown')})")
            
            analysis = self.analyze_architecture_diagram(
                image_info['base64'], 
                analysis_type
            )
            
            analysis['page_number'] = image_info.get('page_number')
            analysis['image_metadata'] = {
                'width': image_info.get('width'),
                'height': image_info.get('height'),
                'format': image_info.get('format')
            }
            
            individual_analyses.append(analysis)
        
        # Generate consolidated insights
        consolidation_prompt = f"""
        Based on the following {len(individual_analyses)} architecture diagram analyses, 
        provide consolidated insights:
        
        1. Overall architecture patterns and themes
        2. Consistency across diagrams
        3. Evolution or progression shown across pages
        4. Critical architectural decisions
        5. Potential integration issues
        6. Security considerations across the architecture
        7. Scalability and performance implications
        
        Individual analyses:
        {self._format_analyses_for_consolidation(individual_analyses)}
        """
        
        try:
            if self.provider == 'openai':
                consolidation = self._get_text_analysis_openai(consolidation_prompt)
            elif self.provider == 'openrouter':
                consolidation = self._get_text_analysis_openrouter(consolidation_prompt)
            elif self.provider == 'gemini':
                consolidation = self._get_text_analysis_gemini(consolidation_prompt)
            elif self.provider == 'anthropic':
                consolidation = self._get_text_analysis_anthropic(consolidation_prompt)
            else:
                consolidation = "Consolidation not available for this provider"
        except Exception as e:
            consolidation = f"Error generating consolidation: {str(e)}"
        
        return {
            'success': True,
            'total_diagrams': len(images_data),
            'analysis_type': analysis_type,
            'individual_analyses': individual_analyses,
            'consolidated_insights': consolidation,
            'provider': self.provider
        }
    
    def _format_analyses_for_consolidation(self, analyses: List[Dict[str, Any]]) -> str:
        """Format individual analyses for consolidation prompt."""
        formatted = []
        for i, analysis in enumerate(analyses):
            if analysis.get('success'):
                formatted.append(f"Page {analysis.get('page_number', i+1)}:\n{analysis.get('analysis', 'No analysis available')}\n")
            else:
                formatted.append(f"Page {analysis.get('page_number', i+1)}: Analysis failed - {analysis.get('error', 'Unknown error')}\n")
        return "\n".join(formatted)
    
    def _get_text_analysis_openai(self, prompt: str) -> str:
        """Get text-only analysis from OpenAI."""
        response = self.client.chat.completions.create(
            model="gpt-4",
            messages=[{"role": "user", "content": prompt}],
            max_tokens=1000
        )
        return response.choices[0].message.content
    
    def _get_text_analysis_gemini(self, prompt: str) -> str:
        """Get text-only analysis from Gemini."""
        model = genai.GenerativeModel('gemini-1.5-flash')
        response = model.generate_content(prompt)
        return response.text
    
    def _get_text_analysis_anthropic(self, prompt: str) -> str:
        """Get text-only analysis from Anthropic."""
        message = self.client.messages.create(
            model="claude-3-sonnet-20240229",
            max_tokens=1000,
            messages=[{"role": "user", "content": prompt}]
        )
        return message.content[0].text
    
    def _get_text_analysis_openrouter(self, prompt: str) -> str:
        """Get text-only analysis from OpenRouter."""
        from langchain_core.messages import HumanMessage
        response = self.client.invoke([HumanMessage(content=prompt)])
        return response.content


class ArchitectureDiagramAnalysisTool:
    """Tool for analyzing architecture diagrams in documents."""
    
    def __init__(self, vision_provider: str = 'openai'):
        self.name = "Architecture Diagram Analysis Tool"
        self.description = "Analyzes architecture diagrams and flowcharts using vision AI"
        self.vision_analyzer = VisionAnalyzer(vision_provider)
    
    def run(self, images_data: List[Dict[str, Any]], 
            analysis_type: str = "comprehensive") -> Dict[str, Any]:
        """
        Run diagram analysis on extracted images.
        
        Args:
            images_data: List of image data from document processor
            analysis_type: Type of analysis to perform
            
        Returns:
            Analysis results
        """
        if not images_data:
            return {
                'success': False,
                'error': 'No images provided for analysis',
                'total_diagrams': 0
            }
        
        print(f"Starting vision analysis of {len(images_data)} diagrams using {self.vision_analyzer.provider}")
        
        result = self.vision_analyzer.analyze_multiple_diagrams(images_data, analysis_type)
        
        # Add tool metadata
        result['tool_name'] = self.name
        result['timestamp'] = self._get_timestamp()
        
        return result
    
    def _get_timestamp(self) -> str:
        """Get current timestamp."""
        from datetime import datetime
        return datetime.now().isoformat()


# Initialize the vision analysis tool
def create_vision_analysis_tool(provider: str = 'openai') -> ArchitectureDiagramAnalysisTool:
    """Create a vision analysis tool with specified provider."""
    return ArchitectureDiagramAnalysisTool(provider)