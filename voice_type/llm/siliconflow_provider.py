"""
硅基流动 (SiliconFlow) LLM 提供商
支持 DeepSeek V3 等模型
"""
import openai
from typing import List, Dict, Any, Optional
from .base import LLMProvider, LLMError

class SiliconFlowProvider(LLMProvider):
    """硅基流动 LLM 提供商"""
    
    def __init__(self, api_key: str, model: str = "Qwen/Qwen2.5-7B-Instruct", 
                 base_url: str = "https://api.siliconflow.cn/v1",
                 temperature: float = 0.2, max_tokens: int = 2048, **kwargs):
        super().__init__(**kwargs)
        self.api_key = api_key
        self.model = model
        self.base_url = base_url
        self.temperature = temperature
        self.max_tokens = max_tokens
        
        # 创建OpenAI客户端，使用硅基流动的API
        self.client = openai.OpenAI(
            api_key=self.api_key,
            base_url=self.base_url
        )
    
    def validate_config(self) -> bool:
        """验证硅基流动配置"""
        if not self.api_key or self.api_key in ["your-siliconflow-api-key", "test"]:
            return False
        
        try:
            # 尝试一个简单的API调用来验证
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[{"role": "user", "content": "测试"}],
                max_tokens=1,
                temperature=0
            )
            return True
        except Exception:
            return False
    
    def complete(self, prompt: str, **kwargs) -> str:
        """生成文本补全"""
        try:
            messages = [{"role": "user", "content": prompt}]
            return self.chat(messages, **kwargs)
        except Exception as e:
            raise LLMError(f"硅基流动文本补全失败: {str(e)}", "SiliconFlow")
    
    def chat(self, messages: List[Dict[str, str]], **kwargs) -> str:
        """生成对话回复"""
        try:
            # 合并参数
            params = {
                "model": kwargs.get("model", self.model),
                "messages": messages,
                "temperature": kwargs.get("temperature", self.temperature),
                "max_tokens": kwargs.get("max_tokens", self.max_tokens),
            }
            
            # 移除None值
            params = {k: v for k, v in params.items() if v is not None}
            
            response = self.client.chat.completions.create(**params)
            
            if response.choices and len(response.choices) > 0:
                return response.choices[0].message.content.strip()
            else:
                raise LLMError("硅基流动返回空响应", "SiliconFlow")
                
        except openai.APIError as e:
            raise LLMError(f"硅基流动 API错误: {str(e)}", "SiliconFlow")
        except Exception as e:
            raise LLMError(f"硅基流动处理失败: {str(e)}", "SiliconFlow")
    
    def get_supported_models(self) -> List[str]:
        """获取支持的模型列表"""
        return [
            "deepseek-ai/DeepSeek-V3",  # 正确的模型名称
            "deepseek-ai/DeepSeek-V2.5",
            "deepseek-ai/deepseek-coder-6.7b-instruct", 
            "Qwen/Qwen2.5-72B-Instruct",
            "meta-llama/Meta-Llama-3.1-70B-Instruct",
            "01-ai/Yi-1.5-34B-Chat-16K",
            "microsoft/WizardLM-2-8x22B",
            "mistralai/Mixtral-8x7B-Instruct-v0.1",
        ]
    
    def get_provider_name(self) -> str:
        return "SiliconFlow"
    
    def formalize_text(self, text: str, **kwargs) -> str:
        """将口语化文本转换为正式表达"""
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
        """根据指令处理文本"""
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