import sounddevice as sd
import numpy as np

class AudioRecorder:
    def __init__(self, samplerate=16000):
        self.samplerate = samplerate
        self.audio_frames = []
        self.stream = None
        self.recording = False
        
    def start_recording(self):
        self.recording = True
        self.audio_frames = []
        
        try:
            device = sd.default.device
            input_device_info = sd.query_devices(device, 'input')
            max_input_channels = input_device_info['max_input_channels']
            
            self.stream = sd.InputStream(
                samplerate=self.samplerate,
                channels=min(1, max_input_channels),
                callback=self.audio_callback
            )
            self.stream.start()
            return True
        except Exception:
            return False
    
    def stop_recording(self):
        if self.recording:
            self.recording = False
            if self.stream:
                self.stream.stop()
                self.stream.close()
                self.stream = None
            
            if self.audio_frames:
                # 合并所有音频帧
                audio_data = np.concatenate(self.audio_frames, axis=0)
                return audio_data
        return None
    
    def audio_callback(self, indata, frames, time_info, status):
        if self.recording:
            self.audio_frames.append(indata.copy())