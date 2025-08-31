import sys
from PyQt5.QtWidgets import QApplication
from .ui import MainWindow

def main():
    # 检查是否已有应用实例
    app = QApplication.instance()
    if app is None:
        app = QApplication(sys.argv)
    
    window = MainWindow()
    window.show()
    
    # 确保应用正确退出
    sys.exit(app.exec_())

if __name__ == "__main__":
    main()