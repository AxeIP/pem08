"""
Боковая панель навигации
"""
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QFont
from PyQt6.QtWidgets import (
    QFrame,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QVBoxLayout,
    QWidget,
)


class NavButton(QPushButton):
    """Кнопка навигации в sidebar"""

    def __init__(self, icon_text: str, label: str, parent=None):
        super().__init__(parent)
        self.setCheckable(True)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setMinimumHeight(44)

        layout = QHBoxLayout(self)
        layout.setContentsMargins(16, 0, 16, 0)
        layout.setSpacing(12)

        # Иконка (emoji как текст)
        icon_label = QLabel(icon_text)
        icon_label.setStyleSheet("font-size: 18px; background: transparent;")
        layout.addWidget(icon_label)

        # Текст
        text_label = QLabel(label)
        text_label.setStyleSheet("font-size: 14px; font-weight: 500; background: transparent;")
        layout.addWidget(text_label)
        layout.addStretch()

        self.setLayout(layout)

        # Стили
        self.setStyleSheet("""
            NavButton {
                background-color: transparent;
                border: none;
                border-radius: 8px;
                color: #9ca3af;
                text-align: left;
            }
            NavButton:hover {
                background-color: #374151;
                color: #e5e7eb;
            }
            NavButton:checked {
                background-color: #3b82f6;
                color: white;
            }
            NavButton:checked:hover {
                background-color: #2563eb;
            }
        """)


class Sidebar(QFrame):
    """Боковая панель с навигацией"""

    navigation_changed = pyqtSignal(int)  # Индекс вкладки

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFixedWidth(220)
        self.setFrameShape(QFrame.Shape.NoFrame)
        self.setStyleSheet("background-color: #1f2937;")

        layout = QVBoxLayout(self)
        layout.setContentsMargins(12, 20, 12, 20)
        layout.setSpacing(8)

        # Логотип / заголовок
        title_layout = QHBoxLayout()
        logo = QLabel("🎯")
        logo.setStyleSheet("font-size: 24px; background: transparent;")
        title_layout.addWidget(logo)

        title = QLabel("Competitor AI")
        title.setFont(QFont("Segoe UI", 14, QFont.Weight.Bold))
        title.setStyleSheet("color: white; background: transparent;")
        title_layout.addWidget(title)
        title_layout.addStretch()
        layout.addLayout(title_layout)

        layout.addSpacing(20)

        # Кнопки навигации
        self.buttons = []
        nav_items = [
            ("📝", "Анализ текста"),
            ("🖼️", "Анализ изображения"),
            ("🌐", "Парсинг сайта"),
            ("📋", "История"),
        ]

        for i, (icon, label) in enumerate(nav_items):
            btn = NavButton(icon, label)
            btn.clicked.connect(lambda checked, idx=i: self._on_nav_clicked(idx))
            self.buttons.append(btn)
            layout.addWidget(btn)

        layout.addStretch()

        # Версия внизу
        version = QLabel("v1.0.0")
        version.setStyleSheet("color: #6b7280; font-size: 11px; background: transparent;")
        version.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(version)

        # Выбираем первую вкладку по умолчанию
        self.buttons[0].setChecked(True)

    def _on_nav_clicked(self, index: int):
        """Обработка клика по кнопке навигации"""
        for i, btn in enumerate(self.buttons):
            btn.setChecked(i == index)
        self.navigation_changed.emit(index)

    def set_current_index(self, index: int):
        """Установить активную вкладку"""
        for i, btn in enumerate(self.buttons):
            btn.setChecked(i == index)
