"""
LLM Provider Configuration Module

This module handles the configuration and initialization of different LLM providers
including OpenRouter, Google Gemini, and local Ollama.
"""

import os
from typing import Optional, Dict, Any, List, Iterator
from dotenv import load_dotenv
import litellm
from langchain_community.llms import Ollama
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_openai import ChatOpenAI

# Load environment variables
load_dotenv()

class LLMProviderConfig:
    """Configuration class for managing different LLM providers."""
    
    def __init__(self):
        self.providers = {
            'openrouter': self._init_openrouter,
            'gemini': self._init_gemini,
            'ollama': self._init_ollama
        }
        self.default_provider = os.getenv('DEFAULT_LLM_PROVIDER', 'openrouter')
    
    def _init_openrouter(self, **kwargs):
        """Return OpenRouter config for LiteLLM."""
        api_key = os.getenv('OPENROUTER_API_KEY') or os.getenv('OPENAI_API_KEY')
        if not api_key:
            raise ValueError("OpenRouter API key not found in environment variables")
        return {
            "model": kwargs.get('model', 'openrouter/meta-llama/llama-3.3-70b-instruct:free'),
            "api_key": api_key,
            "api_base": "https://openrouter.ai/api/v1",
            "provider": "openrouter",
            "temperature": kwargs.get('temperature', 0.1),
            "max_tokens": kwargs.get('max_tokens', 32000)
        }
    
    def _init_gemini(self, **kwargs):
        """Return Gemini config for LiteLLM."""
        api_key = os.getenv('GOOGLE_API_KEY')
        if not api_key:
            raise ValueError("Google API key not found in environment variables")
        return {
            "model": kwargs.get('model', 'gemini-1.5-flash'),
            "api_key": api_key,
            "provider": "gemini",
            "temperature": kwargs.get('temperature', 0.1),
            "max_tokens": kwargs.get('max_tokens', 32000)
        }
    
    def _init_ollama(self, **kwargs):
        """Return Ollama config for LiteLLM."""
        base_url = os.getenv('OLLAMA_BASE_URL', 'http://localhost:11434')
        model = kwargs.get('model') or os.getenv('OLLAMA_MODEL', 'llama3.1:8b')
        return {
            "model": f"ollama/{model}",
            "api_base": base_url,
            "provider": "ollama",
            "temperature": kwargs.get('temperature', 0.1)
        }
    
    def get_llm(self, provider: Optional[str] = None, **kwargs):
        """
        Get an LLM instance from the specified provider.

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
                api_key = os.getenv('OPENROUTER_API_KEY') or os.getenv('OPENAI_API_KEY')
                if not api_key:
                    raise ValueError("OpenRouter API key not found in environment variables")
                
                return ChatOpenAI(
                    model="openrouter/meta-llama/llama-3.3-70b-instruct:free",
                    api_key=api_key,
                    base_url="https://openrouter.ai/api/v1",
                    temperature=kwargs.get('temperature', 0.1),
                    max_tokens=kwargs.get('max_tokens', 32000),
                    default_headers={"HTTP-Referer": "https://github.com/your-repo", "X-Title": "Architecture Review"}
                )
            
            elif provider == 'gemini':
                api_key = os.getenv('GOOGLE_API_KEY')
                if not api_key:
                    raise ValueError("Google API key not found in environment variables")
                
                # Use ChatGoogleGenerativeAI for proper Gemini integration
                return ChatGoogleGenerativeAI(
                    model="gemini-1.5-flash",
                    google_api_key=api_key,
                    temperature=kwargs.get('temperature', 0.1),
                    max_output_tokens=kwargs.get('max_tokens', 32000)
                )
            
            elif provider == 'ollama':
                base_url = os.getenv('OLLAMA_BASE_URL', 'http://localhost:11434')
                model = kwargs.get('model') or os.getenv('OLLAMA_MODEL', 'llama3.1:8b')
                
                # Use native Ollama class for direct testing
                return Ollama(
                    model=model,
                    base_url=base_url,
                    temperature=kwargs.get('temperature', 0.1),
                    num_predict=kwargs.get('max_tokens', 32000)
                )
            
        except Exception as e:
            raise RuntimeError(f"Failed to initialize {provider} LLM: {str(e)}")
    
    def get_crewai_llm(self, provider: str, **kwargs) -> Any:
        """
        Get an LLM instance specifically configured for CrewAI execution.
        Uses proper native classes for each provider.
        
        Args:
            provider: The LLM provider to use
            **kwargs: Additional arguments for the LLM
            
        Returns:
            LLM instance configured for CrewAI
        """
        try:
            if provider == 'openrouter':
                api_key = os.getenv('OPENROUTER_API_KEY') or os.getenv('OPENAI_API_KEY')
                if not api_key:
                    raise ValueError("OpenRouter API key not found in environment variables")
                
                return ChatOpenAI(
                    model="openrouter/meta-llama/llama-3.3-70b-instruct:free",
                    api_key=api_key,
                    base_url="https://openrouter.ai/api/v1",
                    temperature=kwargs.get('temperature', 0.1),
                    max_tokens=kwargs.get('max_tokens', 32000),
                    default_headers={"HTTP-Referer": "https://github.com/your-repo", "X-Title": "Architecture Review"}
                )
            
            elif provider == 'gemini':
                api_key = os.getenv('GOOGLE_API_KEY')
                if not api_key:
                    raise ValueError("Google API key not found in environment variables")
                
                # Use ChatGoogleGenerativeAI for proper Gemini integration
                return ChatGoogleGenerativeAI(
                    model="gemini-1.5-flash",
                    google_api_key=api_key,
                    temperature=kwargs.get('temperature', 0.1),
                    max_output_tokens=kwargs.get('max_tokens', 32000)
                )
            
            elif provider == 'ollama':
                base_url = os.getenv('OLLAMA_BASE_URL', 'http://localhost:11434')
                model = kwargs.get('model') or os.getenv('OLLAMA_MODEL', 'llama3.1:8b')
                
                # Use native Ollama class for CrewAI
                return Ollama(
                    model=model,
                    base_url=base_url,
                    temperature=kwargs.get('temperature', 0.1),
                    num_predict=kwargs.get('max_tokens', 32000)
                )
            
        except Exception as e:
            raise RuntimeError(f"Failed to initialize {provider} LLM for CrewAI: {str(e)}")
    
    def list_providers(self) -> Dict[str, str]:
        """List available LLM providers with descriptions."""
        return {
            'openrouter': 'OpenRouter API - Access to various open-source models',
            'gemini': 'Google Gemini - Google\'s advanced AI model',
            'ollama': 'Local Ollama - Run models locally on your machine'
        }
    
    def test_provider(self, provider: str) -> bool:
        """
        Test if a provider is properly configured and accessible.
        
        Args:
            provider: The provider to test
            
        Returns:
            bool: True if provider is accessible, False otherwise
        """
        try:
            llm = self.get_llm(provider)
            # Simple test prompt using LangChain interface
            response = llm.invoke("Hello, this is a test. Please respond with 'OK'.")
            return "OK" in str(response).upper()
        except Exception:
            return False

# Global instance
llm_config = LLMProviderConfig()
