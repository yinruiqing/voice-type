# AI Voice Type

**Language / 语言**: [English](#english) | [中文](#中文)

---

## English

An AI-powered intelligent voice input tool that supports speech recognition, text processing, and automation. Convert speech to text and automatically input it into any application with simple hotkey operations.

### ✨ Key Features

- **🎤 Speech Recognition**: Support for multiple ASR services including Aliyun NLS and OpenAI Whisper
- **🤖 Intelligent Text Processing**: Integrated with SiliconFlow LLM and OpenAI GPT for text improvement and processing
- **⌨️ Global Hotkeys**: Ctrl+Space hotkey works in any application
- **📝 Smart Text Replacement**: Automatically detects selected text and processes it based on voice commands
- **🔄 Cross-Platform Support**: Compatible with macOS, Windows, and Linux
- **🎯 Multi-Language Recognition**: Supports Chinese, English, and other languages

### 🚀 Quick Start

#### Prerequisites

- Python 3.7+
- PyQt5
- Supported OS: macOS, Windows, Linux

#### Installation

```bash
# Clone the project
git clone <repository-url>
cd voice-type

# Install dependencies
pip install -r requirements.txt

# For Aliyun ASR support
pip install alibabacloud-nls-python-sdk

# For OpenAI Whisper support
pip install openai
```

#### Configuration

Create a `credentials.yaml` configuration file:

```yaml
# Aliyun NLS Configuration (Recommended)
aliyun:
  token: "your-aliyun-token"
  appkey: "your-aliyun-appkey"
  url: "wss://nls-gateway-cn-shanghai.aliyuncs.com/ws/v1"

# SiliconFlow LLM Configuration (Recommended)
siliconflow:
  api_key: "your-siliconflow-api-key"
  model: "Qwen/Qwen2.5-7B-Instruct"
  base_url: "https://api.siliconflow.cn/v1"

# OpenAI Configuration (Optional)
openai:
  api_key: "your-openai-api-key"
  model: "gpt-3.5-turbo"
```

#### Running the Application

```bash
# Method 1: Using the startup script
python run_app.py

# Method 2: Running the module directly
python -m voice_type.app
```

### 📖 Usage Guide

#### Basic Operations

1. **Start Application**: Run the program to display the system status window
2. **Voice Input**: Hold `Ctrl+Space` to start recording, release to stop
3. **Text Input**: Recognized text will be automatically input at the current cursor position

#### Smart Text Processing

When you select text, voice input becomes intelligent processing mode:

1. **Select Text**: Select the text you want to process in any application
2. **Voice Commands**: Hold the hotkey and speak processing instructions, such as:
   - "Translate to English"
   - "Summarize this paragraph"
   - "Rewrite more formally"
   - "Correct grammar errors"
3. **Auto Replace**: Selected text will be replaced with the processed result

#### System Commands

Support voice execution of system commands:

- **Delete**: "delete", "remove"
- **Format Conversion**: "uppercase", "lowercase"
- **Copy/Paste**: "copy", "paste"

### ⚙️ Configuration Guide

#### ASR Service Configuration

**Aliyun NLS (Recommended)**:
- High-quality Chinese recognition
- Real-time streaming recognition
- Low latency response

Get configuration:
1. Register an [Aliyun account](https://www.aliyun.com/)
2. Enable [Intelligent Speech Interaction Service](https://nls.console.aliyun.com/)
3. Create a project to get AppKey and Token

**OpenAI Whisper (Alternative)**:
- Multi-language support
- High accuracy
- Requires internet connection

#### LLM Service Configuration

**SiliconFlow (Recommended)**:
- Cost-effective
- Supports excellent models like DeepSeek and Qwen
- Stable access in China

Get configuration:
1. Register a [SiliconFlow account](https://cloud.siliconflow.cn/)
2. Get [API Key](https://cloud.siliconflow.cn/account/ak)

**OpenAI (Alternative)**:
- GPT-3.5/GPT-4 series models
- Powerful text processing capabilities

### 🏗️ Project Structure

```
voice-type/
├── voice_type/
│   ├── __init__.py
│   ├── app.py              # Application entry point
│   ├── ui.py               # User interface
│   ├── audio.py            # Audio recording
│   ├── ai.py               # AI processing core
│   ├── commands.py         # Command execution and text operations
│   ├── config.py           # Configuration management
│   ├── credentials.py      # Credentials management
│   ├── asr/                # Speech recognition modules
│   │   ├── manager.py      # ASR manager
│   │   ├── aliyun.py       # Aliyun NLS
│   │   └── openai_whisper.py # OpenAI Whisper
│   └── llm/                # Large language model modules
│       ├── manager.py      # LLM manager
│       ├── siliconflow_provider.py # SiliconFlow
│       └── openai_provider.py # OpenAI
├── tests/                  # Test scripts and utilities
│   ├── test_*.py          # Various test files
│   └── README.md          # Test documentation
├── credentials.yaml        # Service configuration file
├── run_app.py             # Startup script
└── README.md              # Project documentation
```

### 🐛 Troubleshooting

#### Common Issues

**1. Speech recognition not working**
- Check microphone permissions
- Verify ASR service configuration
- Check console error messages

**2. Text cannot be input**
- Ensure target application has focus
- Check operating system permission settings
- Try different text input methods

**3. Hotkeys not responding**
- Check if other programs are using the same hotkey
- Ensure app has accessibility permissions (macOS)
- Restart the application

**4. LLM processing failed**
- Check network connection
- Verify API key validity
- Check service provider API quota

### 🤝 Contributing

Contributions are welcome! Please follow these steps:

1. Fork the project
2. Create a feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Create a Pull Request

### 📄 License

This project is licensed under the MIT License. See the [LICENSE](LICENSE) file for details.

---

## 中文

一个基于AI的智能语音输入工具，支持语音识别、文本处理和自动化操作。通过简单的热键操作，将语音转换为文字并自动输入到任何应用程序中。

### ✨ 主要功能

- **🎤 语音识别**：支持阿里云NLS和OpenAI Whisper多种ASR服务
- **🤖 智能文本处理**：集成硅基流动LLM和OpenAI GPT进行文本改进和处理
- **⌨️ 全局热键**：Ctrl+Space 热键，在任何应用中都可使用
- **📝 智能文本替换**：自动检测选中文字并根据语音指令进行处理
- **🔄 跨平台支持**：支持 macOS、Windows 和 Linux
- **🎯 多语言识别**：支持中文、英文等多种语言

### 🚀 快速开始

#### 环境要求

- Python 3.7+
- PyQt5
- 支持的操作系统：macOS、Windows、Linux

#### 安装依赖

```bash
# 克隆项目
git clone <repository-url>
cd voice-type

# 安装依赖
pip install -r requirements.txt

# 如果需要阿里云ASR支持
pip install alibabacloud-nls-python-sdk

# 如果需要OpenAI Whisper支持
pip install openai
```

#### 配置服务

创建 `credentials.yaml` 配置文件：

```yaml
# 阿里云NLS配置（推荐）
aliyun:
  token: "your-aliyun-token"
  appkey: "your-aliyun-appkey"
  url: "wss://nls-gateway-cn-shanghai.aliyuncs.com/ws/v1"

# 硅基流动LLM配置（推荐）
siliconflow:
  api_key: "your-siliconflow-api-key"
  model: "Qwen/Qwen2.5-7B-Instruct"
  base_url: "https://api.siliconflow.cn/v1"

# OpenAI配置（可选）
openai:
  api_key: "your-openai-api-key"
  model: "gpt-3.5-turbo"
```

#### 运行应用

```bash
# 方式1：使用启动脚本
python run_app.py

# 方式2：直接运行模块
python -m voice_type.app
```

### 📖 使用说明

#### 基本操作

1. **启动应用**：运行程序后会显示系统状态窗口
2. **语音输入**：按住 `Ctrl+Space` 键开始录音，松开结束
3. **文本输入**：识别的文字会自动输入到当前光标位置

#### 智能文本处理

当你选中一段文字时，语音输入会变成智能处理模式：

1. **选中文字**：在任何应用中选中需要处理的文字
2. **语音指令**：按住热键说出处理指令，例如：
   - "翻译成英文"
   - "总结一下这段话"
   - "改写得更正式一些"
   - "纠正语法错误"
3. **自动替换**：选中的文字会被处理后的结果替换

#### 系统命令

支持语音执行系统命令：

- **删除**："删除"、"去掉"、"remove"、"delete"
- **格式转换**："转大写"、"转小写"
- **复制粘贴**："复制"、"粘贴"

### ⚙️ 配置说明

#### ASR服务配置

**阿里云NLS（推荐）**：
- 高质量中文识别
- 实时流式识别
- 低延迟响应

获取配置：
1. 注册[阿里云账号](https://www.aliyun.com/)
2. 开通[智能语音交互服务](https://nls.console.aliyun.com/)
3. 创建项目获取AppKey和Token

**OpenAI Whisper（备选）**：
- 多语言支持
- 高准确度
- 需要网络连接

#### LLM服务配置

**硅基流动（推荐）**：
- 高性价比
- 支持DeepSeek、Qwen等优秀模型
- 国内访问稳定

获取配置：
1. 注册[硅基流动账号](https://cloud.siliconflow.cn/)
2. 获取[API密钥](https://cloud.siliconflow.cn/account/ak)

**OpenAI（备选）**：
- GPT-3.5/GPT-4系列模型
- 强大的文本处理能力

### 🏗️ 项目结构

```
voice-type/
├── voice_type/
│   ├── __init__.py
│   ├── app.py              # 应用入口
│   ├── ui.py               # 用户界面
│   ├── audio.py            # 音频录制
│   ├── ai.py               # AI处理核心
│   ├── commands.py         # 命令执行和文本操作
│   ├── config.py           # 配置管理
│   ├── credentials.py      # 凭据管理
│   ├── asr/                # 语音识别模块
│   │   ├── manager.py      # ASR管理器
│   │   ├── aliyun.py       # 阿里云NLS
│   │   └── openai_whisper.py # OpenAI Whisper
│   └── llm/                # 大语言模型模块
│       ├── manager.py      # LLM管理器
│       ├── siliconflow_provider.py # 硅基流动
│       └── openai_provider.py # OpenAI
├── credentials.yaml        # 服务配置文件
├── run_app.py             # 启动脚本
└── README.md              # 项目文档
```

### 🐛 故障排除

#### 常见问题

**1. 语音识别不工作**
- 检查麦克风权限
- 确认ASR服务配置正确
- 查看控制台错误信息

**2. 文本不能输入**
- 确认目标应用有焦点
- 检查操作系统权限设置
- 尝试不同的文本输入方法

**3. 热键不响应**
- 检查是否有其他程序占用相同热键
- 确认应用有辅助功能权限（macOS）
- 重启应用程序

**4. LLM处理失败**
- 检查网络连接
- 确认API密钥有效
- 查看服务商API配额

#### 日志调试

应用会在控制台输出详细的调试信息，包括：
- ASR服务连接状态
- 音频数据处理过程
- LLM请求和响应
- 文本输入操作结果

### 🤝 贡献指南

欢迎贡献代码！请遵循以下步骤：

1. Fork 项目
2. 创建特性分支 (`git checkout -b feature/AmazingFeature`)
3. 提交更改 (`git commit -m 'Add some AmazingFeature'`)
4. 推送到分支 (`git push origin feature/AmazingFeature`)
5. 创建 Pull Request

### 📄 许可证

本项目采用 MIT 许可证。详见 [LICENSE](LICENSE) 文件。

### 🙏 致谢

感谢以下开源项目和服务：

- [PyQt5](https://pypi.org/project/PyQt5/) - GUI框架
- [OpenAI](https://openai.com/) - AI服务
- [阿里云智能语音交互](https://ai.aliyun.com/nls) - 语音识别服务
- [硅基流动](https://cloud.siliconflow.cn/) - 大语言模型服务
- [SoundDevice](https://python-sounddevice.readthedocs.io/) - 音频处理
- [PyAutoGUI](https://pyautogui.readthedocs.io/) - GUI自动化

### 📞 支持

如遇问题或有建议，请：

1. 查看[常见问题](#故障排除)
2. 搜索[Issues](../../issues)
3. 创建新的[Issue](../../issues/new)

---

**Made with ❤️ for productivity enthusiasts**
