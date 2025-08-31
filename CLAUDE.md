# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

This is a voice-to-text application called "AI Voice Type" that provides AI-powered speech recognition and text processing capabilities. The application allows users to:

- Record audio using configurable hotkeys
- Convert speech to text using multiple ASR providers (Aliyun NLS, OpenAI Whisper, etc.)
- Process and improve text using LLM providers (SiliconFlow, OpenAI ChatGPT)
- Execute text replacement via cross-platform GUI automation

## Development Commands

```bash
# Run the application
python run_app.py

# Run the application directly from the module
python -m voice_type.app
```

## Architecture Overview

The application follows a modular PyQt5-based architecture with the following core components:

### Main Components

- **`app.py`**: Entry point and main application runner using PyQt5
- **`ui.py`**: Main window GUI implementation with threading for audio processing
- **`audio.py`**: Audio recording functionality using sounddevice
- **`ai.py`**: OpenAI API integration for speech-to-text and text processing
- **`commands.py`**: System command execution and text manipulation via pyautogui
- **`config.py`**: Configuration management with JSON persistence
- **`utils.py`**: Utility functions (currently minimal)

### Configuration System

Configuration is managed through `ConfigManager` class which handles:
- OpenAI API key storage
- Hotkey configuration 
- Language settings for recognition
- Model selection (GPT-3.5/GPT-4)
- Text formalization preferences

Configuration is persisted in `wispr_config.json` in the project root.

### Audio Processing Pipeline

1. **Recording**: `AudioRecorder` captures audio using sounddevice with 16kHz sample rate
2. **Threading**: `AudioProcessingThread` handles async processing to keep UI responsive
3. **Transcription**: Audio data is sent to OpenAI Whisper API via `AIProcessor`
4. **Text Processing**: Raw transcription is optionally improved using ChatGPT
5. **Command Execution**: `CommandExecutor` performs text replacement or system commands

### GUI Automation Integration

The application uses pyautogui and pyperclip for:
- Detecting selected text in other applications
- Replacing selected text with processed results
- Typing text at cursor position
- Executing system commands (delete, case conversion, etc.)

### Hotkey System

Global hotkey functionality is implemented using the `keyboard` library, allowing voice recording to be triggered from any application context.

## Key Dependencies

- **PyQt5**: GUI framework
- **openai**: API client for Whisper and ChatGPT
- **sounddevice**: Audio recording
- **numpy**: Audio data processing  
- **pyautogui**: GUI automation
- **pyperclip**: Clipboard operations
- **keyboard**: Global hotkey handling

## LLM Provider Configuration

### SiliconFlow (Recommended)
硅基流动提供高性价比的DeepSeek V3等模型API：

1. 注册账户: https://cloud.siliconflow.cn/
2. 获取API密钥: https://cloud.siliconflow.cn/account/ak
3. 在 `credentials.yaml` 中配置:
   ```yaml
   siliconflow:
     api_key: "your-actual-api-key"
     model: "deepseek-v3"  # 或其他支持模型
   ```

### OpenAI (Backup)
如果需要使用OpenAI作为备用:
```yaml
openai:
  api_key: "your-openai-api-key"
  model: "gpt-3.5-turbo"
```

### Supported Models
**硅基流动支持的模型:**
- `deepseek-v3` (推荐)
- `deepseek-v2.5`
- `deepseek-coder-v2`
- `Qwen/Qwen2.5-72B-Instruct`
- `meta-llama/Meta-Llama-3.1-70B-Instruct`

## Important Notes

- ASR服务使用阿里云NLS (优先) 或 OpenAI Whisper
- LLM服务使用硅基流动 (优先) 或 OpenAI
- Audio is processed at 16kHz sample rate for Whisper compatibility
- Threading is used extensively to prevent UI blocking during API calls
- Configuration supports Chinese language interface with English fallback
- System commands are detected via keyword matching in multiple languages
- Cross-platform text input support (macOS/Windows/Linux)