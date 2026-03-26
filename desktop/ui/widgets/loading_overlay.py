"""
Overlay для отображения загрузки
"""
from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import (
    QFrame,
    QLabel,
    QProgressBar,
    QVBoxLayout,
    QWidget,
)


class LoadingOverlay(QFrame):
    """Полупрозрачный overlay с индикатором загрузки"""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFrameShape(QFrame.Shape.NoFrame)
        self.setStyleSheet("""
            LoadingOverlay {
                background-color: rgba(17, 24, 39, 0.85);
                border-radius: 8px;
            }
        """)
        self.hide()

        layout = QVBoxLayout(self)
        layout.setSpacing(16)

        # Спиннер (emoji)
        self.spinner = QLabel("⏳")
        self.spinner.setStyleSheet("font-size: 48px; background: transparent;")
        self.spinner.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self.spinner)

        # Текст
        self.text_label = QLabel("Обработка...")
        self.text_label.setStyleSheet("color: white; font-size: 14px; background: transparent;")
        self.text_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self.text_label)

        # Прогресс бар
        self.progress = QProgressBar()
        self.progress.setRange(0, 0)  # Бесконечный режим
        self.progress.setTextVisible(False)
        self.progress.setFixedHeight(4)
        self.progress.setStyleSheet("""
            QProgressBar {
                background-color: #374151;
                border-radius: 2px;
                max-width: 200px;
            }
            QProgressBar::chunk {
                background-color: #3b82f6;
                border-radius: 2px;
            }
        """)
        layout.addWidget(self.progress, alignment=Qt.AlignmentFlag.AlignCenter)

    def show_loading(self, text: str = "Обработка..."):
        """Показать overlay с текстом"""
        self.text_label.setText(text)
        self.show()
        self.raise_()

    def hide_loading(self):
        """Скрыть overlay"""
        self.hide()

    def resizeEvent(self, event):
        """Центрируем overlay при изменении размера родителя"""
        if self.parent():
            self.setGeometry(self.parent().rect())
        super().resizeEvent(event)
