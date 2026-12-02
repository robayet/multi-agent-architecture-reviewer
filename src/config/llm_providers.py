"""
LLM Provider Configuration Module

This module handles the configuration and initialization of different LLM providers
including OpenRouter, Google Gemini, and local Ollama.
"""

import os
from typing import Optional, Dict, Any, List, Iterator
from dotenv import load_dotenv
import litellm
from langchain_ollama import OllamaLLM
from langchain_google_genai import ChatGoogleGenerativeAI

class CrewAICompatibleLLM:
    """Wrapper to make LLMs compatible with CrewAI's LiteLLM expectations."""
    
    def __init__(self, llm, model_name):
        self.llm = llm
        self.model_name = model_name
        # Set required attributes for CrewAI compatibility
        self.model = model_name
        
    def invoke(self, prompt, **kwargs):
        return self.llm.invoke(prompt, **kwargs)
    
    def __getattr__(self, name):
        # Delegate all other attributes to the wrapped LLM
        return getattr(self.llm, name)

# Load environment variables
load_dotenv()

class LLMProviderConfig:
    """Configuration class for managing different LLM providers."""
    
    def __init__(self):
        """Initialize the LLM provider configuration."""
        self.providers = {
            'openrouter': self._init_openrouter,
            'gemini': self._init_gemini,
            'ollama': self._init_ollama
        }
        self.default_provider = 'ollama'
    
    def _init_openrouter(self, **kwargs) -> Dict[str, Any]:
        """Return OpenRouter config for LiteLLM."""
        return {
            'model': kwargs.get('model', 'openrouter/meta-llama/llama-3.3-70b-instruct:free'),
            'api_key': os.getenv('OPENROUTER_API_KEY'),
            'base_url': 'https://openrouter.ai/api/v1',
            'temperature': kwargs.get('temperature', 0.1),
            'max_tokens': kwargs.get('max_tokens', 8000)
        }
    
    def _init_gemini(self, **kwargs) -> Dict[str, Any]:
        """Return Gemini config for direct API."""
        return {
            'model': kwargs.get('model', 'gemini-2.5-flash'),
            'google_api_key': os.getenv('GOOGLE_API_KEY'),
            'temperature': kwargs.get('temperature', 0.1),
            'max_output_tokens': kwargs.get('max_tokens', 8000)
        }
    
    def _init_ollama(self, **kwargs) -> Dict[str, Any]:
        """Return Ollama config for local LLM."""
        return {
            'model': kwargs.get('model') or os.getenv('OLLAMA_MODEL', 'llama3.1:8b'),
            'base_url': os.getenv('OLLAMA_BASE_URL', 'http://localhost:11434'),
            'temperature': kwargs.get('temperature', 0.1),
            'num_predict': kwargs.get('max_tokens', 8000)
        }
    
    def get_llm(self, provider: str = None, **kwargs) -> Any:
        """
        Get an LLM instance for direct usage.
        
        Args:
            provider: The LLM provider to use ('openrouter', 'gemini', 'ollama')
            **kwargs: Additional configuration parameters
        
        Returns:
            Configured LLM instance
        """
        provider = provider or self.default_provider

        if provider not in self.providers:
            raise ValueError(f"Unsupported provider: {provider}. Available: {list(self.providers.keys())}")

        try:
            if provider == 'openrouter':
                api_key = os.getenv('OPENROUTER_API_KEY')
                if not api_key:
                    raise ValueError("OpenRouter API key not found in environment variables")
                
                # Use direct litellm for OpenRouter
                import litellm
                
                class OpenRouterLLM:
                    def __init__(self, model, api_key, temperature, max_tokens):
                        self.model = model
                        self.api_key = api_key
                        self.temperature = temperature
                        self.max_tokens = max_tokens
                        os.environ['OPENROUTER_API_KEY'] = api_key
                    
                    def invoke(self, prompt):
                        response = litellm.completion(
                            model=self.model,
                            messages=[{"role": "user", "content": prompt}],
                            temperature=self.temperature,
                            max_tokens=self.max_tokens
                        )
                        return response.choices[0].message.content
                
                openrouter_llm = OpenRouterLLM(
                    model="openrouter/meta-llama/llama-3.3-70b-instruct:free",
                    api_key=api_key,
                    temperature=kwargs.get('temperature', 0.1),
                    max_tokens=kwargs.get('max_tokens', 8000)
                )
                return CrewAICompatibleLLM(openrouter_llm, "openrouter/meta-llama/llama-3.3-70b-instruct:free")
            
            elif provider == 'gemini':
                api_key = os.getenv('GOOGLE_API_KEY')
                if not api_key:
                    raise ValueError("Google API key not found in environment variables")
                
                # Get model from environment variable or use default
                model = kwargs.get('model') or os.getenv('GEMINI_MODEL', 'gemini-2.5-flash')
                
                # Set environment variables for LiteLLM to use direct Gemini API
                os.environ['GEMINI_API_KEY'] = api_key
                os.environ['GOOGLE_API_KEY'] = api_key
                
                # Use ChatGoogleGenerativeAI directly for Gemini with CrewAI wrapper
                llm = ChatGoogleGenerativeAI(
                    model=model,
                    google_api_key=api_key,
                    temperature=kwargs.get('temperature', 0.1),
                    max_output_tokens=kwargs.get('max_tokens', 8000)
                )
                return CrewAICompatibleLLM(llm, f"gemini/{model}")
            
            elif provider == 'ollama':
                base_url = os.getenv('OLLAMA_BASE_URL', 'http://localhost:11434')
                model = kwargs.get('model') or os.getenv('OLLAMA_MODEL', 'llama3.1:8b')
                
                # Use native Ollama class for direct testing
                return OllamaLLM(
                    model=model,
                    base_url=base_url,
                    temperature=kwargs.get('temperature', 0.1),
                    num_predict=kwargs.get('max_tokens', 8000)
                )
            
        except Exception as e:
            raise RuntimeError(f"Failed to initialize {provider} LLM: {str(e)}")

    def get_crewai_llm(self, provider: str, **kwargs) -> Any:
        """
        Get an LLM instance specifically configured for CrewAI execution.
        
        Args:
            provider: The LLM provider to use ('openrouter', 'gemini', 'ollama')
            **kwargs: Additional configuration parameters
        
        Returns:
            LLM instance configured for CrewAI
        """
        provider = provider or self.default_provider

        if provider not in self.providers:
            raise ValueError(f"Unsupported provider: {provider}. Available: {list(self.providers.keys())}")

        try:
            if provider == 'openrouter':
                api_key = os.getenv('OPENROUTER_API_KEY')
                if not api_key:
                    raise ValueError("OpenRouter API key not found in environment variables")
                
                # Use direct litellm for OpenRouter
                import litellm
                
                class OpenRouterLLM:
                    def __init__(self, model, api_key, temperature, max_tokens):
                        self.model = model
                        self.api_key = api_key
                        self.temperature = temperature
                        self.max_tokens = max_tokens
                        os.environ['OPENROUTER_API_KEY'] = api_key
                    
                    def invoke(self, prompt):
                        response = litellm.completion(
                            model=self.model,
                            messages=[{"role": "user", "content": prompt}],
                            temperature=self.temperature,
                            max_tokens=self.max_tokens
                        )
                        return response.choices[0].message.content
                
                openrouter_llm = OpenRouterLLM(
                    model="openrouter/meta-llama/llama-3.3-70b-instruct:free",
                    api_key=api_key,
                    temperature=kwargs.get('temperature', 0.1),
                    max_tokens=kwargs.get('max_tokens', 8000)
                )
                return CrewAICompatibleLLM(openrouter_llm, "openrouter/meta-llama/llama-3.3-70b-instruct:free")
            
            elif provider == 'gemini':
                api_key = os.getenv('GOOGLE_API_KEY')
                if not api_key:
                    raise ValueError("Google API key not found in environment variables")
                
                # Get model from environment variable or use default
                model = kwargs.get('model') or os.getenv('GEMINI_MODEL', 'gemini-2.5-flash')
                
                # Set environment variables for LiteLLM to use direct Gemini API
                os.environ['GEMINI_API_KEY'] = api_key
                os.environ['GOOGLE_API_KEY'] = api_key
                
                # Use ChatGoogleGenerativeAI directly for Gemini with CrewAI wrapper
                llm = ChatGoogleGenerativeAI(
                    model=model,
                    google_api_key=api_key,
                    temperature=kwargs.get('temperature', 0.1),
                    max_output_tokens=kwargs.get('max_tokens', 8000)
                )
                return CrewAICompatibleLLM(llm, f"gemini/{model}")
            
            elif provider == 'ollama':
                base_url = os.getenv('OLLAMA_BASE_URL', 'http://localhost:11434')
                model = kwargs.get('model') or os.getenv('OLLAMA_MODEL', 'llama3.1:8b')
                
                # Use native Ollama class for CrewAI with wrapper
                llm = OllamaLLM(
                    model=model,
                    base_url=base_url,
                    temperature=kwargs.get('temperature', 0.1),
                    num_predict=kwargs.get('max_tokens', 8000)
                )
                return CrewAICompatibleLLM(llm, f"ollama/{model}")
            
        except Exception as e:
            raise RuntimeError(f"Failed to initialize {provider} LLM for CrewAI: {str(e)}")

    def test_provider(self, provider: str, **kwargs) -> bool:
        """
        Test if a provider is working correctly.
        
        Args:
            provider: The provider to test
            **kwargs: Additional configuration parameters
            
        Returns:
            True if provider is working, False otherwise
        """
        try:
            llm = self.get_llm(provider, **kwargs)
            # Simple test call
            if hasattr(llm, 'invoke'):
                response = llm.invoke("Hello")
                return bool(response)
            return True
        except Exception as e:
            print(f"Provider {provider} test failed: {e}")
            return False

    def list_available_providers(self) -> List[str]:
        """Return list of available providers."""
        return list(self.providers.keys())

    def get_provider_info(self, provider: str) -> Dict[str, Any]:
        """Get information about a specific provider."""
        if provider not in self.providers:
            raise ValueError(f"Unknown provider: {provider}")
        
        info = {
            'name': provider,
            'config_method': self.providers[provider].__name__,
            'required_env_vars': []
        }
        
        if provider == 'openrouter':
            info['required_env_vars'] = ['OPENROUTER_API_KEY']
        elif provider == 'gemini':
            info['required_env_vars'] = ['GOOGLE_API_KEY']
        elif provider == 'ollama':
            info['required_env_vars'] = []  # Optional: OLLAMA_BASE_URL, OLLAMA_MODEL
            
        return info

# Global instance
llm_config = LLMProviderConfig()
