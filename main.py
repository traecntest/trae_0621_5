import sys
import os
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

os.environ.setdefault('QT_AUTO_SCREEN_SCALE_FACTOR', '1')
os.environ.setdefault('QT_ENABLE_HIGHDPI_SCALING', '1')

import matplotlib
matplotlib.use('QtAgg')
matplotlib.rcParams['font.sans-serif'] = ['Microsoft YaHei', 'SimHei', 'KaiTi', 'Arial Unicode MS', 'DejaVu Sans']
matplotlib.rcParams['axes.unicode_minus'] = False
matplotlib.rcParams['font.size'] = 10

import warnings
warnings.filterwarnings('ignore', category=UserWarning, message='.*Glyph.*missing from font.*')

from PySide6.QtWidgets import QApplication
from PySide6.QtGui import QFont

from view.main_window import MainWindow
from controller.main_controller import MainController
from config import APP_FONT_FAMILY, APP_FONT_SIZE


def main():
    app = QApplication(sys.argv)
    app.setApplicationName("颐康管家")
    app.setOrganizationName("颐康科技")

    font = QFont(APP_FONT_FAMILY)
    font.setPointSize(APP_FONT_SIZE)
    app.setFont(font)

    window = MainWindow()
    controller = MainController(window)

    window.show()

    def on_exit():
        controller.close_app()

    app.aboutToQuit.connect(on_exit)

    sys.exit(app.exec())


if __name__ == "__main__":
    main()
