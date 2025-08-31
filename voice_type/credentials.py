import yaml
import os
from typing import Dict, Any, Optional

class CredentialsManager:
    """管理认证凭据的工具类"""
    
    def __init__(self, credentials_file: str = "credentials.yaml"):
        """
        初始化凭据管理器
        
        Args:
            credentials_file: 凭据文件路径
        """
        self.credentials_file = credentials_file
        self.credentials = {}
        self.load_credentials()
    
    def load_credentials(self) -> Dict[str, Any]:
        """
        从YAML文件或环境变量加载凭据
        
        Returns:
            凭据字典
        """
        # 首先尝试从YAML文件加载
        if os.path.exists(self.credentials_file):
            try:
                with open(self.credentials_file, 'r', encoding='utf-8') as f:
                    self.credentials = yaml.safe_load(f) or {}
                print(f"✅ 已从 {self.credentials_file} 加载凭据")
            except Exception as e:
                print(f"❌ 加载凭据文件失败: {e}")
                self.credentials = {}
        else:
            print(f"⚠️  凭据文件 {self.credentials_file} 不存在，将使用环境变量")
            self.credentials = {}
        
        # 从环境变量补充/覆盖凭据
        self._load_from_env()
        
        return self.credentials
    
    def _load_from_env(self):
        """从环境变量加载凭据"""
        env_mappings = {
            # OpenAI
            "OPENAI_API_KEY": ("openai", "api_key"),
            "OPENAI_ORGANIZATION": ("openai", "organization"),
            
            # ByteDance
            "BYTEDANCE_APPID": ("bytedance", "appid"),
            "BYTEDANCE_TOKEN": ("bytedance", "token"),
            "BYTEDANCE_CLUSTER": ("bytedance", "cluster"),
            
            # Aliyun
            "ALIYUN_TOKEN": ("aliyun", "token"),
            "ALIYUN_APPKEY": ("aliyun", "appkey"),
        }
        
        for env_var, (section, key) in env_mappings.items():
            value = os.getenv(env_var)
            if value:
                if section not in self.credentials:
                    self.credentials[section] = {}
                self.credentials[section][key] = value
                print(f"✅ 从环境变量 {env_var} 加载了 {section}.{key}")
    
    def get_openai_config(self) -> Dict[str, Any]:
        """获取OpenAI配置"""
        return self.credentials.get("openai", {})
    
    def get_bytedance_config(self) -> Dict[str, Any]:
        """获取ByteDance配置"""
        return self.credentials.get("bytedance", {})
    
    def get_aliyun_config(self) -> Dict[str, Any]:
        """获取阿里云配置"""
        return self.credentials.get("aliyun", {})
    
    def get_siliconflow_config(self) -> Dict[str, Any]:
        """获取硅基流动配置"""
        return self.credentials.get("siliconflow", {})
    
    def get_settings(self) -> Dict[str, Any]:
        """获取通用设置"""
        return self.credentials.get("settings", {})
    
    def validate_credentials(self) -> Dict[str, bool]:
        """
        验证各服务的凭据是否完整
        
        Returns:
            各服务凭据验证结果
        """
        results = {}
        
        # 验证硅基流动
        siliconflow_config = self.get_siliconflow_config()
        results["siliconflow"] = bool(siliconflow_config.get("api_key"))
        
        # 验证OpenAI
        openai_config = self.get_openai_config()
        results["openai"] = bool(openai_config.get("api_key"))
        
        # 验证ByteDance
        bytedance_config = self.get_bytedance_config()
        results["bytedance"] = bool(
            bytedance_config.get("appid") and
            bytedance_config.get("token") and
            bytedance_config.get("cluster")
        )
        
        # 验证阿里云
        aliyun_config = self.get_aliyun_config()
        results["aliyun"] = bool(
            aliyun_config.get("token") and
            aliyun_config.get("appkey")
        )
        
        return results
    
    def print_status(self):
        """打印凭据状态"""
        print("\n📋 凭据配置状态:")
        print("-" * 50)
        
        validation = self.validate_credentials()
        
        services = {
            "openai": "OpenAI Whisper/ChatGPT",
            "bytedance": "字节跳动 ASR",
            "aliyun": "阿里云 NLS"
        }
        
        for service, name in services.items():
            status = "✅ 已配置" if validation[service] else "❌ 未配置"
            print(f"{name:<20} {status}")
        
        print("-" * 50)
        
        # 打印获取链接
        if not validation["openai"]:
            print("🔗 获取OpenAI API Key: https://platform.openai.com/api-keys")
        
        if not validation["bytedance"]:
            print("🔗 获取字节跳动凭据: https://console.volcengine.com/speech/service")
        
        if not validation["aliyun"]:
            print("🔗 获取阿里云凭据: https://nls-portal.console.aliyun.com/applist")
            print("🔗 阿里云Token获取: https://help.aliyun.com/document_detail/450255.html")
        
        print()
    
    def get_config_for_legacy_system(self):
        """
        为现有系统提供兼容的配置对象
        
        Returns:
            兼容现有ConfigManager的配置对象
        """
        class LegacyConfig:
            def __init__(self, credentials):
                openai_config = credentials.get("openai", {})
                siliconflow_config = credentials.get("siliconflow", {})
                settings = credentials.get("settings", {})
                
                # 硅基流动配置（优先级最高）
                self.siliconflow_api_key = siliconflow_config.get("api_key", "")
                self.siliconflow_model = siliconflow_config.get("model", "Qwen/Qwen2.5-7B-Instruct")
                self.siliconflow_base_url = siliconflow_config.get("base_url", "https://api.siliconflow.cn/v1")
                
                # OpenAI配置（备用）
                self.api_key = openai_config.get("api_key", "")
                self.model = openai_config.get("model", settings.get("model", "gpt-3.5-turbo"))
                
                # 通用设置
                self.language = settings.get("language", "zh")
                self.formalize = "自动改进"  # 保持原有默认值
                self.temperature = settings.get("temperature", 0.2)
                self.max_tokens = settings.get("max_tokens", 2048)
                self.fast_mode = settings.get("fast_mode", False)  # 快速模式设置
                
                # ASR服务配置
                bytedance_config = credentials.get("bytedance", {})
                self.bytedance_appid = bytedance_config.get("appid", "")
                self.bytedance_token = bytedance_config.get("token", "")
                self.bytedance_cluster = bytedance_config.get("cluster", "")
                
                aliyun_config = credentials.get("aliyun", {})
                self.aliyun_token = aliyun_config.get("token", "")
                self.aliyun_appkey = aliyun_config.get("appkey", "")
        
        return LegacyConfig(self.credentials)

# 创建全局凭据管理器实例
credentials_manager = CredentialsManager()

def get_credentials_manager() -> CredentialsManager:
    """获取全局凭据管理器实例"""
    return credentials_manager