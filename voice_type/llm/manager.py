from typing import Dict, Any, Union, Optional, List
from .base import LLMProvider, LLMError
from .openai_provider import OpenAIProvider
from .siliconflow_provider import SiliconFlowProvider

class LLMManager:
    """Unified LLM manager that handles multiple LLM providers"""
    
    def __init__(self):
        self.providers: Dict[str, LLMProvider] = {}
        self.default_provider: Optional[str] = None
    
    def register_provider(self, name: str, provider: LLMProvider, set_as_default: bool = False):
        """
        Register an LLM provider
        
        Args:
            name: Provider name (e.g., "openai", "anthropic", "local")
            provider: LLM provider instance
            set_as_default: Whether to set this as the default provider
        """
        self.providers[name] = provider
        
        if set_as_default or not self.default_provider:
            self.default_provider = name
    
    def remove_provider(self, name: str):
        """Remove an LLM provider"""
        if name in self.providers:
            del self.providers[name]
            
        # If removed provider was default, set new default
        if self.default_provider == name:
            self.default_provider = next(iter(self.providers.keys())) if self.providers else None
    
    def set_default_provider(self, name: str):
        """Set the default LLM provider"""
        if name not in self.providers:
            raise LLMError(f"Provider '{name}' not registered")
        self.default_provider = name
    
    def get_provider(self, name: Optional[str] = None) -> LLMProvider:
        """
        Get an LLM provider
        
        Args:
            name: Provider name, or None to use default
            
        Returns:
            LLM provider instance
        """
        if name is None:
            name = self.default_provider
            
        if name is None:
            raise LLMError("No LLM provider configured")
            
        if name not in self.providers:
            raise LLMError(f"LLM provider '{name}' not found")
            
        return self.providers[name]
    
    def complete(self, prompt: str, provider: Optional[str] = None, **kwargs) -> str:
        """
        Generate text completion using specified or default provider
        
        Args:
            prompt: Input text prompt
            provider: Provider name, or None to use default
            **kwargs: Additional parameters passed to the provider
            
        Returns:
            Generated text response
        """
        llm_provider = self.get_provider(provider)
        return llm_provider.complete(prompt, **kwargs)
    
    def chat(self, messages: List[Dict[str, str]], provider: Optional[str] = None, **kwargs) -> str:
        """
        Generate chat response using specified or default provider
        
        Args:
            messages: List of message dicts with 'role' and 'content' keys
            provider: Provider name, or None to use default
            **kwargs: Additional parameters passed to the provider
            
        Returns:
            Generated text response
        """
        llm_provider = self.get_provider(provider)
        return llm_provider.chat(messages, **kwargs)
    
    def list_providers(self) -> Dict[str, str]:
        """
        List all registered providers
        
        Returns:
            Dict mapping provider names to their class names
        """
        return {name: provider.get_provider_name() for name, provider in self.providers.items()}
    
    def get_available_providers(self) -> List[str]:
        """Get list of available provider names"""
        return list(self.providers.keys())
    
    def is_provider_available(self, name: str) -> bool:
        """Check if a provider is available and properly configured"""
        if name not in self.providers:
            return False
            
        try:
            return self.providers[name].validate_config()
        except:
            return False
    
    def get_supported_models(self, provider: Optional[str] = None) -> List[str]:
        """
        Get supported models for a provider
        
        Args:
            provider: Provider name, or None to use default
            
        Returns:
            List of supported model names
        """
        llm_provider = self.get_provider(provider)
        return llm_provider.get_supported_models()
    
    # Convenience methods for common LLM tasks
    def formalize_text(self, text: str, provider: Optional[str] = None, **kwargs) -> str:
        """
        Convert informal text to formal expression
        
        Args:
            text: Input informal text
            provider: Provider name, or None to use default
            **kwargs: Additional parameters
            
        Returns:
            Formalized text
        """
        llm_provider = self.get_provider(provider)
        
        # Check if provider has a specific formalize_text method
        if hasattr(llm_provider, 'formalize_text'):
            return llm_provider.formalize_text(text, **kwargs)
        
        # Fallback to generic chat method
        system_message = {
            "role": "system",
            "content": "你是一个文本改进助手，负责将用户的口语化表达转换为正式、专业的书面表达。只返回改进后的文本，不要添加其他内容。"
        }
        
        user_message = {
            "role": "user",
            "content": text
        }
        
        return self.chat([system_message, user_message], provider=provider, **kwargs)
    
    def process_text_with_instruction(self, selected_text: str, instruction_text: str, 
                                    provider: Optional[str] = None, **kwargs) -> str:
        """
        Process text according to given instruction
        
        Args:
            selected_text: Text to be modified
            instruction_text: Instruction for modification
            provider: Provider name, or None to use default
            **kwargs: Additional parameters
            
        Returns:
            Processed text
        """
        llm_provider = self.get_provider(provider)
        
        # Check if provider has a specific method
        if hasattr(llm_provider, 'process_text_with_instruction'):
            return llm_provider.process_text_with_instruction(selected_text, instruction_text, **kwargs)
        
        # Fallback to generic chat method
        system_message = {
            "role": "system",
            "content": "你是一个文本优化助手，请根据用户指令修改提供的文本。"
        }
        
        prompt = f"指令: {instruction_text}\n需要修改的文本: {selected_text}"
        user_message = {
            "role": "user",
            "content": prompt
        }
        
        return self.chat([system_message, user_message], provider=provider, **kwargs)

    @classmethod
    def create_default_manager(cls, config) -> 'LLMManager':
        """
        Create an LLM manager with default providers based on configuration
        
        Args:
            config: Configuration object with API keys and settings
            
        Returns:
            Configured LLM manager
        """
        manager = cls()
        
        # Register SiliconFlow first (highest priority)
        if (hasattr(config, 'siliconflow_api_key') and config.siliconflow_api_key and 
            config.siliconflow_api_key != "your-siliconflow-api-key" and 
            config.siliconflow_api_key != "test" and
            not config.siliconflow_api_key.startswith("your-") and
            len(config.siliconflow_api_key) > 10):
            siliconflow_provider = SiliconFlowProvider(
                api_key=config.siliconflow_api_key,
                model=getattr(config, 'siliconflow_model', 'Qwen/Qwen2.5-7B-Instruct'),
                base_url=getattr(config, 'siliconflow_base_url', 'https://api.siliconflow.cn/v1'),
                temperature=getattr(config, 'temperature', 0.2),
                max_tokens=getattr(config, 'max_tokens', 2048)
            )
            manager.register_provider('siliconflow', siliconflow_provider, set_as_default=True)
        
        # Register OpenAI as fallback
        elif (hasattr(config, 'api_key') and config.api_key and 
              config.api_key != "your-openai-api-key-here" and 
              config.api_key != "test" and
              not config.api_key.startswith("your-") and
              len(config.api_key) > 10):
            openai_provider = OpenAIProvider(
                api_key=config.api_key,
                model=getattr(config, 'model', 'gpt-3.5-turbo'),
                temperature=getattr(config, 'temperature', 0.2),
                max_tokens=getattr(config, 'max_tokens', 2048)
            )
            manager.register_provider('openai', openai_provider, set_as_default=True)
        
        # Future: Add other LLM providers here
        # - Anthropic Claude
        # - Local models (Ollama, etc.)
        # - Other cloud providers
        
        return manager