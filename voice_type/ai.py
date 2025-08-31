import numpy as np
from .asr import ASRManager, ASRError
from .llm import LLMManager, LLMError

class AIProcessor:
    def __init__(self, config):
        self.config = config
        # Initialize ASR manager with all available providers
        self.asr_manager = ASRManager.create_default_manager(config)
        # Initialize LLM manager with all available providers
        self.llm_manager = LLMManager.create_default_manager(config)
    
    def transcribe_audio(self, audio_data, provider=None):
        """
        将音频数据转录为文本
        
        Args:
            audio_data: Audio data (numpy array)
            provider: Optional ASR provider name to use
        """
        if audio_data is None:
            return ""
        
        try:
            # Use the unified ASR manager to transcribe
            return self.asr_manager.transcribe(
                audio_data, 
                provider=provider, 
                language=self.config.language
            )
        except ASRError as e:
            raise Exception(f"语音识别错误: {str(e)}")
        except Exception as e:
            raise Exception(f"语音识别错误: {str(e)}")
    
    def get_available_asr_providers(self):
        """获取可用的ASR提供商列表"""
        return self.asr_manager.list_providers()
    
    def set_asr_provider(self, provider_name):
        """设置默认ASR提供商"""
        try:
            self.asr_manager.set_default_provider(provider_name)
        except ASRError as e:
            raise Exception(f"设置ASR提供商错误: {str(e)}")
    
    def formalize_text(self, text, provider=None):
        """
        将口语化文本转换为正式表达
        
        Args:
            text: Input text to formalize
            provider: Optional LLM provider name to use
        """
        # 检查快速模式设置
        if hasattr(self.config, 'fast_mode') and self.config.fast_mode:
            print("⚡ 快速模式：跳过文本改进")
            return text
            
        formalize_option = self.config.formalize
        
        # 根据设置决定是否改进文本
        if formalize_option == "从不改进":
            return text
        
        # 检查是否有可用的LLM提供商
        if not self.llm_manager.providers:
            print("⚠️ 没有可用的LLM提供商，跳过文本改进")
            return text
        
        # 自动改进：只在文本看起来是口语化时才改进
        if formalize_option == "自动改进":
            # 简单的口语化检测
            informal_indicators = ["呃", "啊", "那个", "然后", "就是", "嗯", "我觉得", "可能"]
            if not any(indicator in text for indicator in informal_indicators):
                return text
        
        try:
            # 使用LLM管理器改进文本（不传递model参数，让提供商使用自己的默认模型）
            return self.llm_manager.formalize_text(
                text, 
                provider=provider,
                temperature=0.2,
                max_tokens=2048
            )
        except LLMError as e:
            print(f"⚠️ LLM处理失败，使用原始文本: {str(e)}")
            return text
        except Exception as e:
            print(f"⚠️ 文本改进失败，使用原始文本: {str(e)}")
            return text
    
    def process_text(self, selected_text, instruction_text, provider=None):
        """
        使用AI处理文本（根据指令修改选中文本）
        
        Args:
            selected_text: Text to be modified
            instruction_text: Instruction for modification
            provider: Optional LLM provider name to use
        """
        try:
            # 使用LLM管理器处理文本（不传递model参数，让提供商使用自己的默认模型）
            return self.llm_manager.process_text_with_instruction(
                selected_text,
                instruction_text,
                provider=provider,
                temperature=0.2,
                max_tokens=2048
            )
        except LLMError as e:
            raise Exception(f"AI处理错误: {str(e)}")
        except Exception as e:
            raise Exception(f"AI处理错误: {str(e)}")
    
    # LLM管理相关方法
    def get_available_llm_providers(self):
        """获取可用的LLM提供商列表"""
        return self.llm_manager.list_providers()
    
    def set_llm_provider(self, provider_name):
        """设置默认LLM提供商"""
        try:
            self.llm_manager.set_default_provider(provider_name)
        except LLMError as e:
            raise Exception(f"设置LLM提供商错误: {str(e)}")
    
    def get_supported_models(self, provider=None):
        """获取指定提供商支持的模型列表"""
        try:
            return self.llm_manager.get_supported_models(provider)
        except LLMError as e:
            raise Exception(f"获取模型列表错误: {str(e)}")
    
    # 通用LLM调用方法
    def chat_with_llm(self, messages, provider=None, **kwargs):
        """
        与LLM进行对话
        
        Args:
            messages: List of message dicts with 'role' and 'content' keys
            provider: Optional LLM provider name to use
            **kwargs: Additional parameters
        """
        try:
            return self.llm_manager.chat(
                messages,
                provider=provider,
                **kwargs
            )
        except LLMError as e:
            raise Exception(f"LLM对话错误: {str(e)}")
        except Exception as e:
            raise Exception(f"LLM对话错误: {str(e)}")
    
    def complete_with_llm(self, prompt, provider=None, **kwargs):
        """
        使用LLM进行文本补全
        
        Args:
            prompt: Input text prompt
            provider: Optional LLM provider name to use
            **kwargs: Additional parameters
        """
        try:
            return self.llm_manager.complete(
                prompt,
                provider=provider,
                **kwargs
            )
        except LLMError as e:
            raise Exception(f"LLM补全错误: {str(e)}")
        except Exception as e:
            raise Exception(f"LLM补全错误: {str(e)}")