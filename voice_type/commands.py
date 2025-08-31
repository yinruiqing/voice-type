import pyautogui
import pyperclip
import time
import platform
import subprocess

class CommandExecutor:
    @staticmethod
    def get_selected_text():
        """获取当前选中的文本"""
        try:
            # 保存当前剪贴板内容
            original_clipboard = ""
            try:
                original_clipboard = pyperclip.paste()
            except:
                pass
            
            # 使用Ctrl+C复制选中文本
            system = platform.system()
            
            try:
                if system == "Darwin":  # macOS
                    subprocess.run(['osascript', '-e', 'tell application "System Events" to keystroke "c" using command down'], check=True)
                elif system == "Windows":  # Windows
                    subprocess.run(['powershell', '-Command', 'Add-Type -AssemblyName System.Windows.Forms; [System.Windows.Forms.SendKeys]::SendWait("^c")'], check=True)
                elif system == "Linux":  # Linux
                    subprocess.run(['xdotool', 'key', 'ctrl+c'], check=True)
                else:
                    pyautogui.hotkey('ctrl', 'c')
                
                # 等待复制操作完成
                time.sleep(0.2)
                
                # 获取复制的文本
                selected_text = pyperclip.paste()
                
                # 如果复制的内容和原始剪贴板内容相同，说明没有选中文本
                if selected_text == original_clipboard:
                    return ""
                
                # 恢复原始剪贴板内容
                if original_clipboard != selected_text:
                    try:
                        pyperclip.copy(original_clipboard)
                    except:
                        pass
                
                return selected_text.strip()
                
            except Exception:
                # 恢复剪贴板
                try:
                    pyperclip.copy(original_clipboard)
                except:
                    pass
                return ""
                
        except Exception:
            return ""
    
    @staticmethod
    def replace_selected_text(text):
        """替换选中的文本"""
        if not text:
            # 如果替换文本为空，只删除选中文本
            pyautogui.press('delete')
            return
        
        try:
            # 使用剪贴板替换（最可靠）
            clipboard_backup = ""
            try:
                clipboard_backup = pyperclip.paste()
            except:
                pass
            
            # 复制新文本到剪贴板
            pyperclip.copy(text)
            time.sleep(0.1)
            
            # 验证剪贴板
            clipboard_check = pyperclip.paste()
            if clipboard_check == text:
                # 跨平台的粘贴实现（直接替换选中文本）
                system = platform.system()
                
                try:
                    if system == "Darwin":  # macOS
                        subprocess.run(['osascript', '-e', 'tell application "System Events" to keystroke "v" using command down'], check=True)
                    elif system == "Windows":  # Windows
                        subprocess.run(['powershell', '-Command', 'Add-Type -AssemblyName System.Windows.Forms; [System.Windows.Forms.SendKeys]::SendWait("^v")'], check=True)
                    elif system == "Linux":  # Linux
                        subprocess.run(['xdotool', 'key', 'ctrl+v'], check=True)
                    else:
                        raise Exception(f"不支持的操作系统: {system}")
                    
                    # 等待粘贴操作完成再恢复剪贴板
                    time.sleep(0.5)
                    
                    # 恢复剪贴板
                    if clipboard_backup:
                        pyperclip.copy(clipboard_backup)
                    
                    return
                    
                except Exception:
                    # 恢复剪贴板后尝试备用方法
                    if clipboard_backup:
                        pyperclip.copy(clipboard_backup)
            
            # 备用方法：删除后输入
            pyautogui.press('delete')
            time.sleep(0.1)
            
            # 使用type_text方法
            CommandExecutor.type_text(text)
            
        except Exception as e:
            # 最后的备用方案：直接删除选中文本
            try:
                pyautogui.press('delete')
            except:
                pass
            raise Exception(f"替换选中文本失败: {str(e)}")
    
    @staticmethod
    def type_text(text):
        """在当前光标位置输入文本"""
        if not text:
            return
            
        # 尝试多种输入方法
        success = False
        
        # 方法1: 使用剪贴板输入（最可靠）
        try:
            # 保存当前剪贴板
            clipboard_backup = ""
            try:
                clipboard_backup = pyperclip.paste()
            except:
                pass
            
            # 复制文本到剪贴板
            pyperclip.copy(text)
            time.sleep(0.1)
            
            # 验证剪贴板
            clipboard_check = pyperclip.paste()
            if clipboard_check == text:
                # 跨平台的粘贴实现
                system = platform.system()
                
                try:
                    if system == "Darwin":  # macOS
                        subprocess.run(['osascript', '-e', 'tell application "System Events" to keystroke "v" using command down'], check=True)
                    elif system == "Windows":  # Windows
                        subprocess.run(['powershell', '-Command', 'Add-Type -AssemblyName System.Windows.Forms; [System.Windows.Forms.SendKeys]::SendWait("^v")'], check=True)
                    elif system == "Linux":  # Linux
                        subprocess.run(['xdotool', 'key', 'ctrl+v'], check=True)
                    else:
                        raise Exception(f"不支持的操作系统: {system}")
                    
                    # 等待粘贴操作完成再恢复剪贴板
                    time.sleep(0.5)
                    
                    # 恢复剪贴板
                    if clipboard_backup:
                        pyperclip.copy(clipboard_backup)
                    
                    success = True
                    
                except Exception:
                    # 恢复剪贴板后继续尝试其他方法
                    if clipboard_backup:
                        pyperclip.copy(clipboard_backup)
                
        except Exception:
            pass
        
        # 方法2: 如果剪贴板失败，尝试原始typewrite
        if not success:
            try:
                pyautogui.typewrite(text, interval=0.05)
                success = True
            except Exception:
                pass
        
        # 方法3: 如果都失败，逐字符输入
        if not success:
            try:
                for char in text:
                    pyautogui.typewrite(char)
                    time.sleep(0.02)
                success = True
            except Exception:
                pass
        
        if not success:
            raise Exception(f"所有文本输入方法都失败了")