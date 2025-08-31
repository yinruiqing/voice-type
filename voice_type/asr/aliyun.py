import time
import threading
import sys
from typing import Union
from io import BytesIO
import wave
import numpy as np

import nls
from .base import ASRProvider, ASRError

class AliyunProvider(ASRProvider):
    """Aliyun NLS ASR provider"""
    
    def __init__(self, token: str, appkey: str, **kwargs):
        super().__init__(**kwargs)
        self.token = token
        self.appkey = appkey
        self.url = kwargs.get("url", "wss://nls-gateway-cn-shanghai.aliyuncs.com/ws/v1")
        self.result_text = ""
        self.error_msg = ""
        self.completed = False
        
    def validate_config(self) -> bool:
        """Validate Aliyun configuration"""
        return bool(self.token and self.appkey)
    
    def transcribe(self, audio_data: Union[bytes, np.ndarray], **kwargs) -> str:
        """
        Transcribe audio using Aliyun NLS ASR
        
        Args:
            audio_data: Audio data (bytes or numpy array)
            **kwargs: Additional parameters
            
        Returns:
            Transcribed text string
        """
        if not self.validate_config():
            raise ASRError("Aliyun credentials not configured", "Aliyun")
        
        if audio_data is None:
            return ""
        
        try:
            # Convert numpy array to PCM bytes if needed
            if isinstance(audio_data, np.ndarray):
                pcm_data = self._numpy_to_pcm_bytes(audio_data)
            else:
                pcm_data = audio_data
            
            # Reset state
            self.result_text = ""
            self.error_msg = ""
            self.completed = False
            
            # Run synchronous transcription
            self._transcribe_sync(pcm_data)
            
            # Wait for completion
            timeout = 30  # 30 seconds timeout
            start_time = time.time()
            while not self.completed and time.time() - start_time < timeout:
                time.sleep(0.1)
            
            if self.error_msg:
                raise ASRError(self.error_msg, "Aliyun")
            
            return self.result_text.strip()
            
        except Exception as e:
            raise ASRError(f"Aliyun ASR error: {str(e)}", "Aliyun")
    
    def _numpy_to_pcm_bytes(self, audio_data: np.ndarray) -> bytes:
        """Convert numpy array to PCM bytes"""
        # Convert to 16-bit integer format
        audio_data = (audio_data * 32767).astype(np.int16)
        return audio_data.tobytes()
    
    def _transcribe_sync(self, pcm_data: bytes):
        """Synchronous transcription using Aliyun NLS"""
        sr = nls.NlsSpeechRecognizer(
            url=self.url,
            token=self.token,
            appkey=self.appkey,
            on_start=self._on_start,
            on_result_changed=self._on_result_changed,
            on_completed=self._on_completed,
            on_error=self._on_error,
            on_close=self._on_close
        )
        
        # 添加连接状态跟踪
        self.connection_started = False
        
        # Start session
        r = sr.start(aformat="pcm")
        # 注意：sr.start()可能返回None表示成功，或返回错误代码
        print(f"🔧 [DEBUG] sr.start() 返回值: {r}")
        if r is not None and r != 0:
            raise ASRError(f"Failed to start ASR session, error code: {r}", "Aliyun")
        
        # 等待连接建立
        wait_timeout = 5  # 5秒超时
        wait_start = time.time()
        while not self.connection_started and (time.time() - wait_start) < wait_timeout:
            time.sleep(0.1)
        
        if not self.connection_started:
            sr.stop()  # 清理连接
            raise ASRError("ASR connection timeout - failed to establish connection", "Aliyun")
        
        # Send audio data in chunks
        chunk_size = 640  # Same as original
        chunks = [pcm_data[i:i+chunk_size] for i in range(0, len(pcm_data), chunk_size)]
        
        try:
            for i, chunk in enumerate(chunks):
                if self.error_msg:  # 如果有错误，立即停止
                    break
                sr.send_audio(chunk)
                time.sleep(0.01)  # Same as original
        except Exception as e:
            print(f"Error sending audio chunk: {e}")
            self.error_msg = f"Failed to send audio data: {str(e)}"
        
        # Stop session
        sr.stop()
    
    def _on_start(self, message, *args):
        """Callback when ASR session starts"""
        print(f"🔧 [DEBUG] Aliyun ASR连接已启动: {message}")
        self.connection_started = True
    
    def _on_error(self, message, *args):
        """Callback when ASR error occurs"""
        self.error_msg = f"Aliyun ASR error: {message}"
        self.completed = True
    
    def _on_close(self, *args):
        """Callback when ASR session closes"""
        self.completed = True
    
    def _on_result_changed(self, message, *args):
        """Callback when partial result is received"""
        # Update with partial results if needed
        pass
    
    def _on_completed(self, message, *args):
        """Callback when ASR result is completed"""
        try:
            if isinstance(message, dict):
                # 如果是字典，尝试提取result字段
                if 'result' in message:
                    self.result_text = message['result']
                elif 'payload' in message and 'result' in message['payload']:
                    self.result_text = message['payload']['result']
                else:
                    self.result_text = str(message)
            elif isinstance(message, str):
                # 如果是字符串，尝试解析JSON
                import json
                try:
                    parsed = json.loads(message)
                    if 'payload' in parsed and 'result' in parsed['payload']:
                        self.result_text = parsed['payload']['result']
                    elif 'result' in parsed:
                        self.result_text = parsed['result']
                    else:
                        self.result_text = message
                except json.JSONDecodeError:
                    self.result_text = message
            else:
                self.result_text = str(message)
        except Exception as e:
            # 如果解析失败，返回原始消息
            self.result_text = str(message)
        
        self.completed = True
    
    def get_provider_name(self) -> str:
        return "Aliyun"

# Keep original TestSr class for backward compatibility
class TestSr:
    def __init__(self, tid, test_file):
        self.__th = threading.Thread(target=self.__test_run)
        self.__id = tid
        self.__test_file = test_file
   
    def loadfile(self, filename):
        with open(filename, "rb") as f:
            self.__data = f.read()
    
    def start(self):
        self.loadfile(self.__test_file)
        self.__th.start()

    def test_on_start(self, message, *args):
        print("test_on_start:{}".format(message))

    def test_on_error(self, message, *args):
        print("on_error args=>{}".format(args))

    def test_on_close(self, *args):
        print("on_close: args=>{}".format(args))

    def test_on_result_chg(self, message, *args):
        print("test_on_chg:{}".format(message))

    def test_on_completed(self, message, *args):
        print("on_completed:args=>{} message=>{}".format(args, message))


    def __test_run(self):
        print("thread:{} start..".format(self.__id))
        
        sr = nls.NlsSpeechRecognizer(
                    url=URL,
                    token=TOKEN,
                    appkey=APPKEY,
                    on_start=self.test_on_start,
                    on_result_changed=self.test_on_result_chg,
                    on_completed=self.test_on_completed,
                    on_error=self.test_on_error,
                    on_close=self.test_on_close,
                    callback_args=[self.__id]
                )

        print("{}: session start".format(self.__id))
        r = sr.start(aformat="pcm", ex={"hello":123})
            
        self.__slices = zip(*(iter(self.__data),) * 640)
        for i in self.__slices:
            sr.send_audio(bytes(i))
            time.sleep(0.01)

        r = sr.stop()
        print("{}: sr stopped:{}".format(self.__id, r))
        time.sleep(1)

def multiruntest(num=500):
    for i in range(0, num):
        name = "thread" + str(i)
        t = TestSr(name, "tests/test1.pcm")
        t.start()

# 原始测试代码（已禁用）
# 注意：以下代码仅在直接运行此文件时执行，不会影响模块导入
if __name__ == "__main__":
    # 设置打开日志输出
    nls.enableTrace(False)
    multiruntest(1)