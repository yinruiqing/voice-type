from abc import ABC, abstractmethod
from typing import Optional, List, Dict, Any, Union

class LLMProvider(ABC):
    """LLM (Large Language Model) provider base class"""
    
    def __init__(self, **kwargs):
        """Initialize LLM provider with configuration"""
        self.config = kwargs
    
    @abstractmethod
    def complete(self, prompt: str, **kwargs) -> str:
        """
        Generate text completion for a single prompt
        
        Args:
            prompt: Input text prompt
            **kwargs: Additional parameters specific to each provider
            
        Returns:
            Generated text response
            
        Raises:
            LLMError: If completion fails
        """
        pass
    
    @abstractmethod
    def chat(self, messages: List[Dict[str, str]], **kwargs) -> str:
        """
        Generate response using chat/conversation format
        
        Args:
            messages: List of message dicts with 'role' and 'content' keys
            **kwargs: Additional parameters specific to each provider
            
        Returns:
            Generated text response
            
        Raises:
            LLMError: If chat completion fails
        """
        pass
    
    def validate_config(self) -> bool:
        """Validate provider configuration"""
        return True
    
    def get_provider_name(self) -> str:
        """Get the name of this LLM provider"""
        return self.__class__.__name__
    
    def get_supported_models(self) -> List[str]:
        """Get list of supported model names"""
        return []
    
    def estimate_tokens(self, text: str) -> int:
        """Estimate token count for given text (rough approximation)"""
        # Simple approximation: ~4 characters per token for most languages
        return len(text) // 4

class LLMError(Exception):
    """Exception raised for LLM-related errors"""
    
    def __init__(self, message: str, provider: str = None, error_code: str = None):
        self.message = message
        self.provider = provider
        self.error_code = error_code
        super().__init__(self.message)
    
    def __str__(self):
        parts = []
        if self.provider:
            parts.append(f"[{self.provider}]")
        if self.error_code:
            parts.append(f"({self.error_code})")
        parts.append(self.message)
        return " ".join(parts)