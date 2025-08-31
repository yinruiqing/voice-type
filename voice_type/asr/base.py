from abc import ABC, abstractmethod
from typing import Optional, Union
import numpy as np

class ASRProvider(ABC):
    """ASR (Automatic Speech Recognition) provider base class"""
    
    def __init__(self, **kwargs):
        """Initialize ASR provider with configuration"""
        self.config = kwargs
    
    @abstractmethod
    def transcribe(self, audio_data: Union[bytes, np.ndarray], **kwargs) -> str:
        """
        Transcribe audio data to text
        
        Args:
            audio_data: Audio data (bytes or numpy array)
            **kwargs: Additional parameters specific to each provider
            
        Returns:
            Transcribed text string
            
        Raises:
            ASRError: If transcription fails
        """
        pass
    
    def validate_config(self) -> bool:
        """Validate provider configuration"""
        return True
    
    def get_provider_name(self) -> str:
        """Get the name of this ASR provider"""
        return self.__class__.__name__

class ASRError(Exception):
    """Exception raised for ASR-related errors"""
    
    def __init__(self, message: str, provider: str = None):
        self.message = message
        self.provider = provider
        super().__init__(self.message)
    
    def __str__(self):
        if self.provider:
            return f"[{self.provider}] {self.message}"
        return self.message