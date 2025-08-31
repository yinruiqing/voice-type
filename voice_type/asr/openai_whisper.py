import openai
import numpy as np
from typing import Union
from io import BytesIO
import wave
from .base import ASRProvider, ASRError

class OpenAIWhisperProvider(ASRProvider):
    """OpenAI Whisper ASR provider (compatible with openai>=1.0.0)"""
    
    def __init__(self, api_key: str, **kwargs):
        super().__init__(**kwargs)
        self.api_key = api_key
        self.model = kwargs.get("model", "whisper-1")
        
        # Initialize OpenAI client for v1.0+
        self.client = openai.OpenAI(api_key=self.api_key)
        
    def validate_config(self) -> bool:
        """Validate OpenAI configuration"""
        if not self.api_key:
            return False
        return True
    
    def transcribe(self, audio_data: Union[bytes, np.ndarray], **kwargs) -> str:
        """
        Transcribe audio using OpenAI Whisper API (v1.0+ compatible)
        
        Args:
            audio_data: Audio data (bytes or numpy array)
            **kwargs: Additional parameters (language, etc.)
            
        Returns:
            Transcribed text string
        """
        if not self.validate_config():
            raise ASRError("OpenAI API key not configured", "OpenAI Whisper")
        
        if audio_data is None:
            return ""
        
        try:
            # Convert numpy array to WAV format if needed
            if isinstance(audio_data, np.ndarray):
                audio_file = self._numpy_to_wav_file(audio_data)
            else:
                # If it's already bytes, create a file-like object
                audio_file = BytesIO(audio_data)
                audio_file.name = "audio.wav"
            
            # Get language from kwargs or config
            language = kwargs.get("language", self.config.get("language", "zh"))
            
            # Call OpenAI Whisper API using new v1.0+ interface
            transcript = self.client.audio.transcriptions.create(
                model=self.model,
                file=audio_file,
                language=language
            )
            
            return transcript.text.strip()
            
        except openai.AuthenticationError:
            raise ASRError("无效的OpenAI API密钥", "OpenAI Whisper", "auth_error")
        except openai.RateLimitError:
            raise ASRError("OpenAI API调用频率限制", "OpenAI Whisper", "rate_limit")
        except openai.BadRequestError as e:
            raise ASRError(f"无效请求: {str(e)}", "OpenAI Whisper", "bad_request")
        except Exception as e:
            raise ASRError(f"语音识别错误: {str(e)}", "OpenAI Whisper")
        finally:
            # Clean up file object if we created it
            if hasattr(audio_file, 'close'):
                audio_file.close()
    
    def _numpy_to_wav_file(self, audio_data: np.ndarray) -> BytesIO:
        """Convert numpy array to WAV format file-like object"""
        # Convert to 16-bit integer format
        audio_data = (audio_data * 32767).astype(np.int16)
        
        # Create WAV file in memory
        wav_buffer = BytesIO()
        with wave.open(wav_buffer, 'wb') as wav_file:
            wav_file.setnchannels(1)  # Mono
            wav_file.setsampwidth(2)  # 16-bit = 2 bytes
            wav_file.setframerate(16000)  # 16kHz sample rate
            wav_file.writeframes(audio_data.tobytes())
        
        # Reset buffer position and set filename for API
        wav_buffer.seek(0)
        wav_buffer.name = "audio.wav"
        
        return wav_buffer
    
    def get_provider_name(self) -> str:
        return "OpenAI Whisper"