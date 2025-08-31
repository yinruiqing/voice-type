from PyQt5.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QLabel,
    QGroupBox, QStatusBar
)
from PyQt5.QtCore import Qt, pyqtSignal, QThread, QTimer
from .audio import AudioRecorder
from .ai import AIProcessor
from .commands import CommandExecutor
from .credentials import CredentialsManager
import time
import threading

# 尝试导入pynput，如果没有安装则提供备用方案
try:
    from pynput import keyboard as pynput_keyboard
    PYNPUT_AVAILABLE = True
except ImportError:
    PYNPUT_AVAILABLE = False
    print("警告: pynput 未安装，热键释放检测可能不完整")

class AudioProcessingThread(QThread):
    finished = pyqtSignal(str)
    log_signal = pyqtSignal(str)
    status_update = pyqtSignal(str)
    
    def __init__(self, audio_data, config, ai_processor, command_executor, selected_text=None):
        super().__init__()
        self.audio_data = audio_data
        self.config = config
        self.ai_processor = ai_processor
        self.command_executor = command_executor
        self.selected_text = selected_text  # 预先获取的选中文本
    
    def run(self):
        try:
            self.log_signal.emit("正在处理音频数据...")
            
            # 使用预先获取的选中文本（已在主线程中获取）
            selected_text = self.selected_text
            
            # 语音转文本
            current_asr = self.ai_processor.asr_manager.default_provider or "未知"
            provider_name = self.ai_processor.asr_manager.get_provider(current_asr).get_provider_name()
            self.log_signal.emit(f"正在使用 {provider_name} 进行语音识别...")
            instruction_text = self.ai_processor.transcribe_audio(self.audio_data)
            self.log_signal.emit(f"转录完成: {instruction_text}")
            
            # 改进文本表达
            formalized_text = self.ai_processor.formalize_text(instruction_text)
            self.log_signal.emit(f"改进后的文本: {formalized_text}")
            
            if selected_text:
                # 处理文本并替换选中内容
                try:
                    processed_text = self.ai_processor.process_text(selected_text, formalized_text)
                    if processed_text:
                        self.command_executor.replace_selected_text(processed_text)
                        self.log_signal.emit(f"已替换选中文本: {processed_text[:50]}...")
                    else:
                        # LLM处理失败，回退到直接输入识别文本
                        self.log_signal.emit("⚠️ LLM处理失败，直接输入识别文本")
                        self.command_executor.type_text(formalized_text)
                        self.log_signal.emit(f"已输入文本: {formalized_text[:50]}...")
                except Exception as e:
                    # LLM处理失败，回退到直接输入识别文本
                    self.log_signal.emit(f"⚠️ LLM处理失败，直接输入识别文本: {str(e)}")
                    self.command_executor.type_text(formalized_text)
                    self.log_signal.emit(f"已输入文本: {formalized_text[:50]}...")
            else:
                # 没有选中文本，将指令文本作为普通文本输入
                self.command_executor.type_text(formalized_text)
                self.log_signal.emit(f"已输入文本: {formalized_text[:50]}...")
            
            self.status_update.emit("就绪")
            self.finished.emit("处理完成")
        except Exception as e:
            self.log_signal.emit(f"处理错误: {str(e)}")
            self.status_update.emit("错误")

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        # 使用新的凭据管理器
        self.credentials_manager = CredentialsManager()
        self.config = self.credentials_manager.get_config_for_legacy_system()
        
        # UI配置现在通过credentials.yaml管理
        
        self.audio_recorder = AudioRecorder()
        self.ai_processor = AIProcessor(self.config)
        self.command_executor = CommandExecutor()
        self.init_ui()
        self.setup_signals()
        
        # 设置初始状态
        self.recording_active = False
        
        # 设置固定的Ctrl+Space热键
        self.setup_hotkey()
        
        # 启动接口状态检测
        QTimer.singleShot(500, self.check_interface_status)
        
    def init_ui(self):
        self.setWindowTitle("AI Voice Type")
        self.setGeometry(100, 100, 450, 400)
        self.setFixedSize(450, 400)  # 固定窗口大小，增加高度
        
        # 中央部件和布局
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QVBoxLayout(central_widget)
        main_layout.setSpacing(15)
        main_layout.setContentsMargins(20, 20, 20, 20)
        
        # 标题
        title_label = QLabel("🎤 AI 语音输入助手")
        title_label.setStyleSheet("""
            font-size: 18px;
            font-weight: bold;
            color: #2c3e50;
            padding: 10px;
        """)
        title_label.setAlignment(Qt.AlignCenter)
        main_layout.addWidget(title_label)
        
        # 服务状态组
        status_group = self.create_status_group()
        main_layout.addWidget(status_group)
        
        # 使用说明
        usage_group = self.create_usage_group()
        main_layout.addWidget(usage_group)
        
        # 添加弹性空间
        main_layout.addStretch()
        
        # 状态栏
        self.status_bar = QStatusBar()
        self.setStatusBar(self.status_bar)
        self.status_bar.showMessage("正在启动...")
    
    def create_status_group(self):
        """创建服务状态显示组"""
        group = QGroupBox("🔧 服务状态")
        group.setStyleSheet("""
            QGroupBox {
                font-weight: bold;
                border: 2px solid #bdc3c7;
                border-radius: 5px;
                margin-top: 1ex;
                padding: 10px;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                subcontrol-position: top center;
                padding: 0 5px;
                color: #2c3e50;
            }
        """)
        layout = QVBoxLayout(group)
        layout.setSpacing(10)
        layout.setContentsMargins(15, 15, 15, 15)  # 增加内边距
        
        # ASR状态
        self.asr_status_label = QLabel("🎤 语音识别: 检测中...")
        self.asr_status_label.setStyleSheet("color: #f39c12; font-size: 13px; padding: 8px; min-height: 25px;")
        layout.addWidget(self.asr_status_label)
        
        # LLM状态
        self.llm_status_label = QLabel("🧠 语言模型: 检测中...")
        self.llm_status_label.setStyleSheet("color: #f39c12; font-size: 13px; padding: 8px; min-height: 25px;")
        layout.addWidget(self.llm_status_label)
        
        # 系统就绪状态
        self.ready_status_label = QLabel("⏳ 系统状态: 正在初始化...")
        self.ready_status_label.setStyleSheet("color: #f39c12; font-size: 13px; padding: 8px; font-weight: bold; min-height: 25px;")
        layout.addWidget(self.ready_status_label)
        
        return group
    
    def create_usage_group(self):
        """创建快捷键说明组"""
        group = QGroupBox("⌨️ 快捷键")
        group.setStyleSheet("""
            QGroupBox {
                font-weight: bold;
                border: 2px solid #bdc3c7;
                border-radius: 5px;
                margin-top: 1ex;
                padding: 10px;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                subcontrol-position: top center;
                padding: 0 5px;
                color: #2c3e50;
            }
        """)
        layout = QVBoxLayout(group)
        layout.setSpacing(10)
        
        # 热键说明
        hotkey_label = QLabel("Ctrl + Space")
        hotkey_label.setStyleSheet("color: #2980b9; font-size: 16px; font-weight: bold; text-align: center;")
        hotkey_label.setAlignment(Qt.AlignCenter)
        layout.addWidget(hotkey_label)
        
        # 简单说明
        usage_label = QLabel("按住录音，松开处理")
        usage_label.setStyleSheet("color: #7f8c8d; font-size: 12px; text-align: center;")
        usage_label.setAlignment(Qt.AlignCenter)
        layout.addWidget(usage_label)
        
        return group
    
    
    
    def setup_signals(self):
        # 不需要额外的信号连接，因为我们在处理线程中直接调用方法
        pass
    
    
    
    def setup_hotkey(self):
        """设置固定的 Ctrl+Space 热键"""
        try:
            # 清理现有的热键绑定
            self.cleanup_hotkeys()
            
            
            # 使用pynput设置Ctrl+Space热键
            if PYNPUT_AVAILABLE:
                self.setup_ctrl_space_hotkey()
            else:
                self.add_log("❌ pynput不可用，无法设置热键")
                
        except Exception as e:
            self.add_log(f"设置快捷键错误: {str(e)}")
    
    def setup_ctrl_space_hotkey(self):
        """设置固定的 Ctrl+Space 热键"""
        try:
            
            # 定义热键组合
            hotkey_combination = {pynput_keyboard.Key.ctrl_l, pynput_keyboard.Key.space}
            self.hotkey_combination = hotkey_combination
            
            # 设置键盘监听器
            self.pressed_keys = set()
            self.hotkey_triggered = False
            
            def on_press(key):
                try:
                    self.pressed_keys.add(key)
                    
                    # 检查是否同时按下了Ctrl和Space
                    ctrl_pressed = any(k in self.pressed_keys for k in [pynput_keyboard.Key.ctrl_l, pynput_keyboard.Key.ctrl_r])
                    space_pressed = pynput_keyboard.Key.space in self.pressed_keys
                    
                    if ctrl_pressed and space_pressed and not self.hotkey_triggered:
                        self.hotkey_triggered = True
                        if not self.recording_active:
                            self.add_log("🎯 Ctrl+Space 按下 - 开始录音")
                            QTimer.singleShot(0, self.start_recording_via_hotkey)
                except Exception:
                    pass
            
            def on_release(key):
                try:
                    if key in self.pressed_keys:
                        self.pressed_keys.remove(key)
                    
                    # 如果Ctrl或Space任一键被释放，停止录音
                    ctrl_pressed = any(k in self.pressed_keys for k in [pynput_keyboard.Key.ctrl_l, pynput_keyboard.Key.ctrl_r])
                    space_pressed = pynput_keyboard.Key.space in self.pressed_keys
                    
                    if self.hotkey_triggered and not (ctrl_pressed and space_pressed):
                        self.hotkey_triggered = False
                        if self.recording_active:
                            self.add_log("🎯 Ctrl+Space 释放 - 停止录音")
                            QTimer.singleShot(0, self.stop_recording_via_hotkey)
                except Exception:
                    pass
            
            # 启动监听器
            self.key_listener = pynput_keyboard.Listener(
                on_press=on_press,
                on_release=on_release,
                suppress=False,
                daemon=True
            )
            self.key_listener.start()
            
        except Exception as e:
            self.add_log(f"Ctrl+Space 热键设置失败: {str(e)}")
            raise
    
    
    def cleanup_hotkeys(self):
        """清理热键绑定"""
        try:
            # 清理pynput监听器
            if hasattr(self, 'key_listener'):
                self.key_listener.stop()
                delattr(self, 'key_listener')
            
            # 重置相关状态
            if hasattr(self, 'pressed_keys'):
                delattr(self, 'pressed_keys')
            if hasattr(self, 'hotkey_combination'):
                delattr(self, 'hotkey_combination')
            if hasattr(self, 'hotkey_triggered'):
                delattr(self, 'hotkey_triggered')
                
        except Exception:
            # 静默处理清理错误
            pass
    
    
    def start_recording_via_hotkey(self):
        """通过热键开始录音 - 使用信号机制避免阻塞"""
        try:
            if not self.recording_active:
                # 使用Qt信号机制异步执行，避免阻塞热键响应
                QTimer.singleShot(0, self._start_recording_async)
        except Exception as e:
            print(f"热键开始录音错误: {str(e)}")
    
    def stop_recording_via_hotkey(self):
        """通过热键结束录音 - 使用信号机制避免阻塞"""
        try:
            if self.recording_active:
                # 使用Qt信号机制异步执行，避免阻塞热键响应
                QTimer.singleShot(0, self._stop_recording_async)
        except Exception as e:
            print(f"热键结束录音错误: {str(e)}")
    
    def _start_recording_async(self):
        """异步开始录音"""
        if not self.recording_active:
            # 立即提供视觉反馈
            self.status_bar.showMessage("🎤 开始录音...")
            self.add_log("🎤 热键触发 - 正在启动录音...")
            self.start_recording()
    
    def _stop_recording_async(self):
        """异步结束录音"""
        if self.recording_active:
            # 立即提供视觉反馈
            self.status_bar.showMessage("⏹️ 正在停止...")
            self.add_log("⏹️ 热键释放 - 正在结束录音...")
            self.stop_recording()
    
    def toggle_recording(self):
        """切换录音状态 - 由UI按钮触发（保留用于按钮功能）"""
        try:
            if self.recording_active:
                self.stop_recording()
            else:
                self.start_recording()
        except Exception as e:
            self.add_log(f"切换录音状态错误: {str(e)}")
    
    def start_recording(self):
            
        if not self.recording_active:
            # 立即更新状态，提供即时反馈
            self.recording_active = True
            self.status_bar.showMessage("录音中...")
            
            # UI状态已通过状态栏更新
            
            # 使用线程异步启动录音，避免阻塞UI
            import threading
            def start_recording_thread():
                try:
                    if self.audio_recorder.start_recording():
                        self.add_log("🎤 录音已启动 - 请说话...")
                    else:
                        self.add_log("❌ 音频设备启动失败")
                        # 如果启动失败，重置状态
                        self.recording_active = False
                        self.status_bar.showMessage("录音设备错误")
                except Exception as e:
                    self.add_log(f"录音启动错误: {str(e)}")
                    self.recording_active = False
                    self.status_bar.showMessage("录音异常")
            
            # 在后台线程中启动录音
            threading.Thread(target=start_recording_thread, daemon=True).start()
    
    def stop_recording(self):
        if self.recording_active:
            self.recording_active = False
            self.status_bar.showMessage("处理中...")
            self.status_bar.showMessage("处理音频中...")
            self.add_log("停止录音 - 正在处理音频...")
            
            # UI状态已通过状态栏更新
            
            # 停止录音并获取音频数据
            audio_data = self.audio_recorder.stop_recording()
            
            if audio_data is not None:
                # 在处理音频之前先获取选中文本
                self.add_log("正在获取选中文本...")
                selected_text = self.command_executor.get_selected_text()
                if selected_text:
                    self.add_log(f"检测到选中文本: '{selected_text}'")
                else:
                    self.add_log("没有检测到选中文本")
                
                # 启动处理线程，传入预先获取的选中文本
                self.processing_thread = AudioProcessingThread(
                    audio_data,
                    self.config,
                    self.ai_processor,
                    self.command_executor,
                    selected_text  # 传入预先获取的选中文本
                )
                
                # 连接信号
                self.processing_thread.log_signal.connect(self.add_log)
                self.processing_thread.status_update.connect(self.update_status)
                self.processing_thread.finished.connect(self.on_processing_finished)
                
                # 启动线程
                self.processing_thread.start()
            else:
                self.add_log("错误: 未获取到音频数据")
                self.status_bar.showMessage("处理完成")
                self.status_bar.showMessage("错误")
    
    def on_processing_finished(self, message):
        self.add_log(message)
    
    def add_log(self, message):
        timestamp = time.strftime("%H:%M:%S")
        log_entry = f"[{timestamp}] {message}"
        print(log_entry)  # 只保留控制台输出
    
    def check_interface_status(self):
        """检查ASR和LLM接口状态"""
        # 检查ASR状态
        try:
            asr_provider = self.ai_processor.asr_manager.get_provider()
            if asr_provider.validate_config():
                asr_name = asr_provider.get_provider_name()
                self.asr_status_label.setText(f"🎤 语音识别: {asr_name} ✅")
                self.asr_status_label.setStyleSheet("color: #27ae60; font-size: 13px; padding: 8px; min-height: 25px;")
            else:
                self.asr_status_label.setText("🎤 语音识别: 配置错误 ❌")
                self.asr_status_label.setStyleSheet("color: #e74c3c; font-size: 13px; padding: 8px; min-height: 25px;")
        except Exception:
            self.asr_status_label.setText("🎤 语音识别: 不可用 ❌")
            self.asr_status_label.setStyleSheet("color: #e74c3c; font-size: 13px; padding: 8px; min-height: 25px;")
        
        # 检查LLM状态
        try:
            if self.ai_processor.llm_manager.providers:
                llm_provider = self.ai_processor.llm_manager.get_provider()
                if llm_provider and llm_provider.validate_config():
                    llm_name = llm_provider.get_provider_name()
                    self.llm_status_label.setText(f"🧠 语言模型: {llm_name} ✅")
                    self.llm_status_label.setStyleSheet("color: #27ae60; font-size: 13px; padding: 8px; min-height: 25px;")
                else:
                    self.llm_status_label.setText("🧠 语言模型: 配置错误 ❌")
                    self.llm_status_label.setStyleSheet("color: #e74c3c; font-size: 13px; padding: 8px; min-height: 25px;")
            else:
                self.llm_status_label.setText("🧠 语言模型: 未配置 ❌")
                self.llm_status_label.setStyleSheet("color: #e74c3c; font-size: 13px; padding: 8px; min-height: 25px;")
        except Exception:
            self.llm_status_label.setText("🧠 语言模型: 不可用 ❌")
            self.llm_status_label.setStyleSheet("color: #e74c3c; font-size: 13px; padding: 8px; min-height: 25px;")
        
        # 更新系统状态
        asr_ok = "✅" in self.asr_status_label.text()
        llm_ok = "✅" in self.llm_status_label.text()
        
        if asr_ok and llm_ok:
            self.ready_status_label.setText("✅ 系统状态: 就绪")
            self.ready_status_label.setStyleSheet("color: #27ae60; font-size: 13px; padding: 8px; font-weight: bold; min-height: 25px;")
            self.status_bar.showMessage("系统就绪 - 可以使用 Ctrl+Space 开始语音输入")
        elif asr_ok:
            self.ready_status_label.setText("⚠️ 系统状态: ASR就绪，LLM不可用")
            self.ready_status_label.setStyleSheet("color: #f39c12; font-size: 13px; padding: 8px; font-weight: bold; min-height: 25px;")
            self.status_bar.showMessage("部分功能可用 - 仅支持基础语音输入")
        else:
            self.ready_status_label.setText("❌ 系统状态: 服务不可用")
            self.ready_status_label.setStyleSheet("color: #e74c3c; font-size: 13px; padding: 8px; font-weight: bold; min-height: 25px;")
            self.status_bar.showMessage("服务不可用 - 请检查配置")
    
    
    def update_status(self, status):
        # 简化为只更新状态栏
        self.status_bar.showMessage(status)
    
    def closeEvent(self, event):
        """应用关闭时清理资源"""
        try:
            self.cleanup_hotkeys()
        except:
            pass
        
        # 确保音频录制停止
        if hasattr(self, 'recording_active') and self.recording_active:
            try:
                self.audio_recorder.stop_recording()
            except:
                pass
        
        event.accept()
    
