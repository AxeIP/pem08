"""
Главное окно приложения
"""
import logging
import sys
from pathlib import Path

# Добавляем корень проекта в путь для импорта backend
project_root = Path(__file__).parent.parent.parent.parent  # desktop/ui/ -> desktop/ -> PEm08/
sys.path.insert(0, str(project_root))

from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont
from PyQt6.QtWidgets import (
    QApplication,
    QHBoxLayout,
    QMainWindow,
    QStackedWidget,
    QWidget,
)

from backend.config import settings
from backend.services.history_service import HistoryService
from backend.services.openai_service import OpenAIService
from backend.services.parser_service import ParserService
from desktop.ui.tabs.history_tab import HistoryTab
from desktop.ui.tabs.image_tab import ImageTab
from desktop.ui.tabs.parse_tab import ParseTab
from desktop.ui.tabs.text_tab import TextTab
from desktop.ui.widgets.sidebar import Sidebar

logger = logging.getLogger(__name__)


class MainWindow(QMainWindow):
    """Главное окно приложения Competitor Monitor AI"""

    def __init__(self):
        super().__init__()
        self.setWindowTitle(f"Competitor Monitor AI v1.0")
        self.setMinimumSize(1000, 700)

        # Инициализация сервисов
        logger.info("Инициализация приложения...")

        self.openai_service = OpenAIService()
        self.parser_service = ParserService()
        self.history_service = HistoryService()

        # Настройка шрифтов
        self._setup_fonts()

        # Настройка UI
        self._setup_ui()

        # Применяем темную тему
        self._apply_dark_theme()

        logger.info("Приложение готово к работе")

    def _setup_fonts(self):
        """Настройка шрифтов"""
        # Устанавливаем системный шрифт
        font = QFont("Segoe UI", 10)
        if not font.exactMatch():
            font = QFont("Inter", 10)
        if not font.exactMatch():
            font = QFont("Noto Sans", 10)
        if not font.exactMatch():
            font = QFont("DejaVu Sans", 10)
        QApplication.setFont(font)

    def _setup_ui(self):
        """Настройка интерфейса"""
        # Центральный виджет
        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        # Главный layout
        main_layout = QHBoxLayout(central_widget)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        # Sidebar
        self.sidebar = Sidebar()
        self.sidebar.navigation_changed.connect(self._on_navigation_changed)
        main_layout.addWidget(self.sidebar)

        # Контентная область со вкладками
        self.stack = QStackedWidget()
        self.stack.setStyleSheet("background-color: #0f172a;")

        # Создаем вкладки
        self.text_tab = TextTab(self.openai_service)
        self.text_tab.history_added.connect(self._on_history_added)
        self.stack.addWidget(self.text_tab)

        self.image_tab = ImageTab(self.openai_service)
        self.image_tab.history_added.connect(self._on_history_added)
        self.stack.addWidget(self.image_tab)

        self.parse_tab = ParseTab(self.parser_service, self.openai_service)
        self.parse_tab.history_added.connect(self._on_history_added)
        self.stack.addWidget(self.parse_tab)

        self.history_tab = HistoryTab(self.history_service)
        self.stack.addWidget(self.history_tab)

        main_layout.addWidget(self.stack, stretch=1)

    def _on_navigation_changed(self, index: int):
        """Обработка смены вкладки"""
        self.stack.setCurrentIndex(index)

        # Обновляем историю при переключении на вкладку истории
        if index == 3:
            self.history_tab.refresh()

    def _on_history_added(self, request_type: str, request_summary: str, response_summary: str):
        """Добавление записи в историю"""
        self.history_service.add_entry(request_type, request_summary, response_summary)

    def _apply_dark_theme(self):
        """Применение темной темы к приложению"""
        self.setStyleSheet("""
            QMainWindow {
                background-color: #0f172a;
            }
            QWidget {
                background-color: #0f172a;
            }
            QScrollArea {
                border: none;
                background: transparent;
            }
            QScrollBar:vertical {
                background: #1f2937;
                width: 8px;
                border-radius: 4px;
            }
            QScrollBar::handle:vertical {
                background: #4b5563;
                border-radius: 4px;
                min-height: 30px;
            }
            QScrollBar::handle:vertical:hover {
                background: #6b7280;
            }
            QScrollBar::add-line:vertical,
            QScrollBar::sub-line:vertical {
                height: 0px;
            }
            QScrollBar:horizontal {
                background: #1f2937;
                height: 8px;
                border-radius: 4px;
            }
            QScrollBar::handle:horizontal {
                background: #4b5563;
                border-radius: 4px;
                min-width: 30px;
            }
            QScrollBar::handle:horizontal:hover {
                background: #6b7280;
            }
            QScrollBar::add-line:horizontal,
            QScrollBar::sub-line:horizontal {
                width: 0px;
            }
            QMessageBox {
                background-color: #1f2937;
            }
            QMessageBox QLabel {
                color: #e5e7eb;
            }
            QMessageBox QPushButton {
                background-color: #3b82f6;
                color: white;
                border: none;
                border-radius: 6px;
                padding: 8px 16px;
                min-width: 80px;
            }
            QMessageBox QPushButton:hover {
                background-color: #2563eb;
            }
        """)
