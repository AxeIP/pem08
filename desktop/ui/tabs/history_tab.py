"""
Вкладка истории запросов
"""
from datetime import datetime

from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont
from PyQt6.QtWidgets import (
    QFrame,
    QHBoxLayout,
    QLabel,
    QMessageBox,
    QPushButton,
    QScrollArea,
    QVBoxLayout,
    QWidget,
)

from backend.models.schemas import HistoryItem
from backend.services.history_service import HistoryService


class HistoryItemWidget(QFrame):
    """Виджет одного элемента истории"""

    def __init__(self, item: HistoryItem, parent=None):
        super().__init__(parent)
        self.item = item
        self.setFrameShape(QFrame.Shape.StyledPanel)
        self.setStyleSheet("""
            QFrame {
                background-color: #1f2937;
                border-radius: 10px;
                border: 1px solid #374151;
            }
            QFrame:hover {
                border-color: #4b5563;
            }
        """)

        layout = QHBoxLayout(self)
        layout.setContentsMargins(16, 12, 16, 12)
        layout.setSpacing(16)

        # Иконка типа
        type_icons = {
            "text": "📝",
            "image": "🖼️",
            "parse": "🌐",
        }
        icon = QLabel(type_icons.get(item.request_type, "❓"))
        icon.setStyleSheet("font-size: 24px; background: transparent;")
        layout.addWidget(icon)

        # Контент
        content = QVBoxLayout()
        content.setSpacing(4)

        # Заголовок с типом и временем
        header = QHBoxLayout()

        type_names = {
            "text": "Анализ текста",
            "image": "Анализ изображения",
            "parse": "Парсинг сайта",
        }
        type_label = QLabel(type_names.get(item.request_type, "Неизвестно"))
        type_label.setFont(QFont("Segoe UI", 11, QFont.Weight.Bold))
        type_label.setStyleSheet("color: #e5e7eb; background: transparent;")
        header.addWidget(type_label)

        header.addStretch()

        # Время
        if isinstance(item.timestamp, str):
            time_str = item.timestamp
        else:
            time_str = item.timestamp.strftime("%d.%m.%Y %H:%M")
        time_label = QLabel(time_str)
        time_label.setStyleSheet("color: #6b7280; font-size: 11px; background: transparent;")
        header.addWidget(time_label)

        content.addLayout(header)

        # Запрос
        request = QLabel(f"<b>Запрос:</b> {item.request_summary}")
        request.setStyleSheet("color: #9ca3af; font-size: 12px; background: transparent;")
        content.addWidget(request)

        # Ответ
        response = QLabel(f"<b>Результат:</b> {item.response_summary}")
        response.setStyleSheet("color: #d1d5db; font-size: 12px; background: transparent;")
        response.setWordWrap(True)
        content.addWidget(response)

        layout.addLayout(content, stretch=1)


class HistoryTab(QWidget):
    """Вкладка истории запросов"""

    def __init__(self, history_service: HistoryService, parent=None):
        super().__init__(parent)
        self.history_service = history_service

        self._setup_ui()
        self._load_history()

    def _setup_ui(self):
        """Настройка интерфейса"""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(16)

        # === ШАПКА ===
        header = QHBoxLayout()

        # Заголовок
        title = QLabel("📋 История запросов")
        title.setFont(QFont("Segoe UI", 20, QFont.Weight.Bold))
        title.setStyleSheet("color: white;")
        header.addWidget(title)

        header.addStretch()

        # Кнопка очистки
        self.clear_btn = QPushButton("🗑️ Очистить историю")
        self.clear_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.clear_btn.setStyleSheet("""
            QPushButton {
                background-color: #ef4444;
                color: white;
                border: none;
                border-radius: 8px;
                padding: 8px 16px;
                font-size: 13px;
            }
            QPushButton:hover {
                background-color: #dc2626;
            }
        """)
        self.clear_btn.clicked.connect(self._on_clear)
        header.addWidget(self.clear_btn)

        # Кнопка обновления
        self.refresh_btn = QPushButton("🔄 Обновить")
        self.refresh_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.refresh_btn.setStyleSheet("""
            QPushButton {
                background-color: #374151;
                color: #e5e7eb;
                border: none;
                border-radius: 8px;
                padding: 8px 16px;
                font-size: 13px;
            }
            QPushButton:hover {
                background-color: #4b5563;
            }
        """)
        self.refresh_btn.clicked.connect(self._load_history)
        header.addWidget(self.refresh_btn)

        layout.addLayout(header)

        # Описание
        desc = QLabel("Последние 10 запросов сохраняются автоматически")
        desc.setStyleSheet("color: #9ca3af; font-size: 13px;")
        layout.addWidget(desc)

        # === СПИСОК ИСТОРИИ ===
        self.scroll = QScrollArea()
        self.scroll.setWidgetResizable(True)
        self.scroll.setFrameShape(QFrame.Shape.NoFrame)
        self.scroll.setStyleSheet("background: transparent;")

        self.container = QWidget()
        self.container.setStyleSheet("background: transparent;")
        self.items_layout = QVBoxLayout(self.container)
        self.items_layout.setAlignment(Qt.AlignmentFlag.AlignTop)
        self.items_layout.setSpacing(12)

        self.scroll.setWidget(self.container)
        layout.addWidget(self.scroll)

    def _load_history(self):
        """Загрузка и отображение истории"""
        # Очищаем
        while self.items_layout.count():
            item = self.items_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        # Загружаем
        items = self.history_service.get_history()

        if not items:
            empty = QLabel(
                "История пуста\n\n"
                "Ваши запросы будут автоматически сохраняться здесь"
            )
            empty.setAlignment(Qt.AlignmentFlag.AlignCenter)
            empty.setStyleSheet("""
                color: #6b7280;
                font-size: 14px;
                padding: 60px;
            """)
            self.items_layout.addWidget(empty)
        else:
            for item in items:
                widget = HistoryItemWidget(item)
                self.items_layout.addWidget(widget)

        self.items_layout.addStretch()

    def _on_clear(self):
        """Очистка истории"""
        reply = QMessageBox.question(
            self,
            "Подтверждение",
            "Вы уверены, что хотите очистить всю историю?\n\n"
            "Это действие нельзя отменить.",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No,
        )

        if reply == QMessageBox.StandardButton.Yes:
            self.history_service.clear_history()
            self._load_history()

    def refresh(self):
        """Обновить отображение (вызвать при переключении на вкладку)"""
        self._load_history()
