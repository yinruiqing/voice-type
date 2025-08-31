from .base import ASRProvider, ASRError
from .manager import ASRManager

# Optional imports - only if dependencies are available
try:
    from .openai_whisper import OpenAIWhisperProvider
    OPENAI_AVAILABLE = True
except ImportError:
    OPENAI_AVAILABLE = False

try:
    from .bytedance import ByteDanceProvider
    BYTEDANCE_AVAILABLE = True
except ImportError:
    BYTEDANCE_AVAILABLE = False

try:
    from .aliyun import AliyunProvider
    ALIYUN_AVAILABLE = True
except ImportError:
    ALIYUN_AVAILABLE = False

__all__ = [
    'ASRProvider',
    'ASRError',
    'ASRManager'
]

# Add optional providers if available
if OPENAI_AVAILABLE:
    __all__.append('OpenAIWhisperProvider')

if BYTEDANCE_AVAILABLE:
    __all__.append('ByteDanceProvider')

if ALIYUN_AVAILABLE:
    __all__.append('AliyunProvider')