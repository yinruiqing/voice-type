from typing import Dict, Any, Union, Optional
import numpy as np
from .base import ASRProvider, ASRError

class ASRManager:
    """Unified ASR manager that handles multiple ASR providers"""
    
    def __init__(self):
        self.providers: Dict[str, ASRProvider] = {}
        self.default_provider: Optional[str] = None
    
    def register_provider(self, name: str, provider: ASRProvider, set_as_default: bool = False):
        """
        Register an ASR provider
        
        Args:
            name: Provider name (e.g., "openai", "bytedance", "aliyun")
            provider: ASR provider instance
            set_as_default: Whether to set this as the default provider
        """
        self.providers[name] = provider
        
        if set_as_default or not self.default_provider:
            self.default_provider = name
    
    def remove_provider(self, name: str):
        """Remove an ASR provider"""
        if name in self.providers:
            del self.providers[name]
            
        # If removed provider was default, set new default
        if self.default_provider == name:
            self.default_provider = next(iter(self.providers.keys())) if self.providers else None
    
    def set_default_provider(self, name: str):
        """Set the default ASR provider"""
        if name not in self.providers:
            raise ASRError(f"Provider '{name}' not registered")
        self.default_provider = name
    
    def get_provider(self, name: Optional[str] = None) -> ASRProvider:
        """
        Get an ASR provider
        
        Args:
            name: Provider name, or None to use default
            
        Returns:
            ASR provider instance
        """
        if name is None:
            name = self.default_provider
            
        if name is None:
            raise ASRError("No ASR provider configured")
            
        if name not in self.providers:
            raise ASRError(f"ASR provider '{name}' not found")
            
        return self.providers[name]
    
    def transcribe(self, audio_data: Union[bytes, np.ndarray], 
                  provider: Optional[str] = None, **kwargs) -> str:
        """
        Transcribe audio using specified or default provider
        
        Args:
            audio_data: Audio data (bytes or numpy array)
            provider: Provider name, or None to use default
            **kwargs: Additional parameters passed to the provider
            
        Returns:
            Transcribed text string
        """
        asr_provider = self.get_provider(provider)
        return asr_provider.transcribe(audio_data, **kwargs)
    
    def list_providers(self) -> Dict[str, str]:
        """
        List all registered providers
        
        Returns:
            Dict mapping provider names to their class names
        """
        return {name: provider.get_provider_name() for name, provider in self.providers.items()}
    
    def get_available_providers(self) -> list:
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

    @classmethod
    def create_default_manager(cls, config) -> 'ASRManager':
        """
        Create an ASR manager with default providers based on configuration
        
        Args:
            config: Configuration object with API keys and settings
            
        Returns:
            Configured ASR manager
        """
        manager = cls()
        
        # Try to register Aliyun first (highest priority)
        try:
            from .aliyun import AliyunProvider
            if (hasattr(config, 'aliyun_token') and config.aliyun_token and
                hasattr(config, 'aliyun_appkey') and config.aliyun_appkey):
                
                aliyun_provider = AliyunProvider(
                    token=config.aliyun_token,
                    appkey=config.aliyun_appkey
                )
                manager.register_provider('aliyun', aliyun_provider, set_as_default=True)
        except ImportError:
            pass
        
        # Try to register ByteDance if available and configured
        try:
            from .bytedance import ByteDanceProvider
            if (hasattr(config, 'bytedance_appid') and config.bytedance_appid and
                hasattr(config, 'bytedance_token') and config.bytedance_token and
                hasattr(config, 'bytedance_cluster') and config.bytedance_cluster):
                
                bytedance_provider = ByteDanceProvider(
                    appid=config.bytedance_appid,
                    token=config.bytedance_token,
                    cluster=config.bytedance_cluster,
                    language=getattr(config, 'language', 'zh-CN')
                )
                # 如果阿里云不可用，ByteDance作为备选默认
                default_flag = not manager.default_provider
                manager.register_provider('bytedance', bytedance_provider, set_as_default=default_flag)
        except ImportError:
            pass

        # Try to register OpenAI Whisper as fallback
        if (hasattr(config, 'api_key') and config.api_key and 
            config.api_key != "your-openai-api-key-here" and 
            not config.api_key.startswith("your-")):
            try:
                from .openai_whisper import OpenAIWhisperProvider
                openai_provider = OpenAIWhisperProvider(
                    api_key=config.api_key,
                    language=getattr(config, 'language', 'zh'),
                    model=getattr(config, 'whisper_model', 'whisper-1')
                )
                # 只有在没有其他可用服务时才设为默认
                default_flag = not manager.default_provider
                manager.register_provider('openai', openai_provider, set_as_default=default_flag)
            except ImportError:
                pass  # OpenAI not available
        
        return manager