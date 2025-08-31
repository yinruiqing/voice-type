import openai
from typing import List, Dict, Optional
from .base import LLMProvider, LLMError

class OpenAIProvider(LLMProvider):
    """OpenAI GPT LLM provider (compatible with openai>=1.0.0)"""
    
    def __init__(self, api_key: str, **kwargs):
        super().__init__(**kwargs)
        self.api_key = api_key
        self.model = kwargs.get("model", "gpt-3.5-turbo")
        self.temperature = kwargs.get("temperature", 0.2)
        self.max_tokens = kwargs.get("max_tokens", 2048)
        
        # Initialize OpenAI client for v1.0+
        self.client = openai.OpenAI(api_key=self.api_key)
        
    def validate_config(self) -> bool:
        """Validate OpenAI configuration"""
        if not self.api_key:
            return False
        return True
    
    def complete(self, prompt: str, **kwargs) -> str:
        """
        Generate text completion using OpenAI GPT
        
        Args:
            prompt: Input text prompt
            **kwargs: Additional parameters (temperature, max_tokens, etc.)
            
        Returns:
            Generated text response
        """
        if not self.validate_config():
            raise LLMError("OpenAI API key not configured", "OpenAI")
        
        try:
            # Extract parameters from kwargs or use defaults
            temperature = kwargs.get("temperature", self.temperature)
            max_tokens = kwargs.get("max_tokens", self.max_tokens)
            model = kwargs.get("model", self.model)
            
            # Convert single prompt to chat format for newer models
            messages = [{"role": "user", "content": prompt}]
            
            response = self.client.chat.completions.create(
                model=model,
                messages=messages,
                temperature=temperature,
                max_tokens=max_tokens
            )
            
            return response.choices[0].message.content.strip()
            
        except openai.AuthenticationError:
            raise LLMError("无效的API密钥", "OpenAI", "auth_error")
        except openai.RateLimitError:
            raise LLMError("API调用频率限制", "OpenAI", "rate_limit")
        except openai.BadRequestError as e:
            raise LLMError(f"无效请求: {str(e)}", "OpenAI", "invalid_request")
        except Exception as e:
            raise LLMError(f"OpenAI API错误: {str(e)}", "OpenAI")
    
    def chat(self, messages: List[Dict[str, str]], **kwargs) -> str:
        """
        Generate response using OpenAI chat format
        
        Args:
            messages: List of message dicts with 'role' and 'content' keys
            **kwargs: Additional parameters
            
        Returns:
            Generated text response
        """
        if not self.validate_config():
            raise LLMError("OpenAI API key not configured", "OpenAI")
        
        try:
            # Extract parameters from kwargs or use defaults
            temperature = kwargs.get("temperature", self.temperature)
            max_tokens = kwargs.get("max_tokens", self.max_tokens)
            model = kwargs.get("model", self.model)
            
            response = self.client.chat.completions.create(
                model=model,
                messages=messages,
                temperature=temperature,
                max_tokens=max_tokens
            )
            
            return response.choices[0].message.content.strip()
            
        except openai.AuthenticationError:
            raise LLMError("无效的API密钥", "OpenAI", "auth_error")
        except openai.RateLimitError:
            raise LLMError("API调用频率限制", "OpenAI", "rate_limit")
        except openai.BadRequestError as e:
            raise LLMError(f"无效请求: {str(e)}", "OpenAI", "invalid_request")
        except Exception as e:
            raise LLMError(f"OpenAI API错误: {str(e)}", "OpenAI")
    
    def get_provider_name(self) -> str:
        return "OpenAI"
    
    def get_supported_models(self) -> List[str]:
        return [
            "gpt-3.5-turbo",
            "gpt-3.5-turbo-16k", 
            "gpt-4",
            "gpt-4-turbo",
            "gpt-4-32k"
        ]
    
    def formalize_text(self, text: str, **kwargs) -> str:
        """
        Convert informal text to formal expression
        
        Args:
            text: Input informal text
            **kwargs: Additional parameters
            
        Returns:
            Formalized text
        """
        system_message = {
            "role": "system",
            "content": """你是一个专业的文本改进助手，负责将语音识别的口语化文本转换为正式、清晰的书面表达。

请严格执行以下改进操作：

1. 移除语气词和填充词：
   - 删除："嗯"、"呃"、"啊"、"哦"、"额"、"嗯嗯"、"那个"、"这个"、"就是"、"就是说"、"然后呢"、"怎么说呢"、"吧"、"呢"等
   - 删除无意义的停顿词和犹豫词

2. 消除重复和结巴：
   - 处理连续重复的词语：如"今天今天"→"今天"、"会议会议"→"会议"
   - 处理结巴现象：如"我我我想"→"我想"、"这这这个"→"这个"
   - 删除句子中的重复表达

3. 口语转书面语：
   - "咱们"→"我们"、"搞定"→"完成"、"事儿"→"事情"
   - "赶紧"→"尽快"、"麻烦了"→"有问题"
   - 使用更正式的表达方式

4. 语法和结构优化：
   - 添加合适的标点符号（句号、逗号等）
   - 修正语序和时态错误
   - 使句子结构更清晰

5. 保持原意不变：
   - 确保改进后的文本完全保留原始含义
   - 不添加原文中没有的信息

示例转换：
- "呃，我我我想说，那个，这个项目呢，就是，啊，需要改进一下。" → "我想说这个项目需要改进一下。"
- "今天今天的会议会议很重要重要" → "今天的会议很重要"
- "咱们得赶紧搞定这个事儿" → "我们需要尽快完成这件事情"

注意：只返回改进后的文本，不要添加任何解释。"""
        }
        
        user_message = {
            "role": "user", 
            "content": text
        }
        
        return self.chat([system_message, user_message], **kwargs)
    
    def process_text_with_instruction(self, selected_text: str, instruction_text: str, **kwargs) -> str:
        """
        Process text according to given instruction
        
        Args:
            selected_text: Text to be modified
            instruction_text: Instruction for modification
            **kwargs: Additional parameters
            
        Returns:
            Processed text
        """
        system_message = {
            "role": "system",
            "content": "你是一个文本优化助手，请根据用户指令修改提供的文本。"
        }
        
        prompt = f"指令: {instruction_text}\n需要修改的文本: {selected_text}"
        user_message = {
            "role": "user",
            "content": prompt
        }
        
        return self.chat([system_message, user_message], **kwargs)