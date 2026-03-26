"""
Вкладка анализа текста
"""
from PyQt6.QtCore import Qt, QThread, pyqtSignal
from PyQt6.QtGui import QFont
from PyQt6.QtWidgets import (
    QFrame,
    QHBoxLayout,
    QLabel,
    QMessageBox,
    QPushButton,
    QScrollArea,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)

from backend.models.schemas import CompetitorAnalysis
from backend.services.openai_service import OpenAIService
from desktop.ui.widgets.loading_overlay import LoadingOverlay
from desktop.ui.widgets.result_cards import CompetitorResultCard


class AnalysisWorker(QThread):
    """Рабочий поток для анализа текста"""

    finished = pyqtSignal(object)  # CompetitorAnalysis или Exception
    error = pyqtSignal(str)

    def __init__(self, text: str, openai_service: OpenAIService):
        super().__init__()
        self.text = text
        self.openai_service = openai_service

    def run(self):
        """Выполнить анализ в отдельном потоке"""
        try:
            import asyncio
            # Запускаем async метод в новом event loop
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            result = loop.run_until_complete(
                self.openai_service.analyze_text(self.text)
            )
            loop.close()
            self.finished.emit(result)
        except Exception as e:
            self.error.emit(str(e))


class TextTab(QWidget):
    """Вкладка анализа текста конкурента"""

    history_added = pyqtSignal(str, str, str)  # type, request_summary, response_summary

    def __init__(self, openai_service: OpenAIService, parent=None):
        super().__init__(parent)
        self.openai_service = openai_service
        self.current_result = None
        self.worker = None

        self._setup_ui()

    def _setup_ui(self):
        """Настройка интерфейса"""
        layout = QHBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(20)

        # === ЛЕВАЯ ПАНЕЛЬ (ввод) ===
        left_panel = QFrame()
        left_panel.setFrameShape(QFrame.Shape.NoFrame)
        left_panel.setFixedWidth(400)
        left_panel.setStyleSheet("background-color: #111827; border-radius: 12px;")

        left_layout = QVBoxLayout(left_panel)
        left_layout.setContentsMargins(20, 20, 20, 20)
        left_layout.setSpacing(16)

        # Заголовок
        title = QLabel("📝 Анализ текста конкурента")
        title.setFont(QFont("Segoe UI", 16, QFont.Weight.Bold))
        title.setStyleSheet("color: white; background: transparent;")
        left_layout.addWidget(title)

        # Описание
        desc = QLabel("Вставьте текст с сайта конкурента для AI-анализа")
        desc.setWordWrap(True)
        desc.setStyleSheet("color: #9ca3af; font-size: 13px; background: transparent;")
        left_layout.addWidget(desc)

        left_layout.addSpacing(8)

        # Поле ввода
        input_label = QLabel("Текст для анализа (минимум 10 символов)")
        input_label.setStyleSheet("color: #d1d5db; font-size: 13px; background: transparent;")
        left_layout.addWidget(input_label)

        self.text_input = QTextEdit()
        self.text_input.setPlaceholderText(
            "Вставьте сюда текст с сайта конкурента, рекламные слоганы, "
            "описание услуг или любой другой маркетинговый контент..."
        )
        self.text_input.setMinimumHeight(200)
        self.text_input.setStyleSheet("""
            QTextEdit {
                background-color: #1f2937;
                border: 1px solid #374151;
                border-radius: 8px;
                padding: 12px;
                color: #e5e7eb;
                font-size: 14px;
            }
            QTextEdit:focus {
                border: 1px solid #3b82f6;
            }
        """)
        left_layout.addWidget(self.text_input)

        # Кнопка анализа
        self.analyze_btn = QPushButton("🔍 Анализировать")
        self.analyze_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.analyze_btn.setMinimumHeight(44)
        self.analyze_btn.setStyleSheet("""
            QPushButton {
                background-color: #3b82f6;
                color: white;
                border: none;
                border-radius: 8px;
                font-size: 14px;
                font-weight: 500;
            }
            QPushButton:hover {
                background-color: #2563eb;
            }
            QPushButton:pressed {
                background-color: #1d4ed8;
            }
            QPushButton:disabled {
                background-color: #374151;
                color: #9ca3af;
            }
        """)
        self.analyze_btn.clicked.connect(self._on_analyze)
        left_layout.addWidget(self.analyze_btn)

        left_layout.addStretch()
        layout.addWidget(left_panel)

        # === ПРАВАЯ ПАНЕЛЬ (результаты) ===
        right_panel = QFrame()
        right_panel.setFrameShape(QFrame.Shape.NoFrame)
        right_panel.setStyleSheet("background-color: #111827; border-radius: 12px;")

        right_layout = QVBoxLayout(right_panel)
        right_layout.setContentsMargins(20, 20, 20, 20)
        right_layout.setSpacing(16)

        # Заголовок результатов
        result_title = QLabel("📊 Результаты анализа")
        result_title.setFont(QFont("Segoe UI", 16, QFont.Weight.Bold))
        result_title.setStyleSheet("color: white; background: transparent;")
        right_layout.addWidget(result_title)

        # Область результатов
        self.result_scroll = QScrollArea()
        self.result_scroll.setWidgetResizable(True)
        self.result_scroll.setFrameShape(QFrame.Shape.NoFrame)
        self.result_scroll.setStyleSheet("background: transparent;")

        self.result_container = QWidget()
        self.result_layout = QVBoxLayout(self.result_container)
        self.result_layout.setAlignment(Qt.AlignmentFlag.AlignTop)
        self.result_layout.setSpacing(16)

        # Placeholder
        self.placeholder = QLabel(
            "Результаты анализа появятся здесь\n\n"
            "Введите текст слева и нажмите «Анализировать»"
        )
        self.placeholder.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.placeholder.setStyleSheet("""
            color: #6b7280;
            font-size: 14px;
            background: transparent;
            padding: 40px;
        """)
        self.result_layout.addWidget(self.placeholder)
        self.result_layout.addStretch()

        self.result_scroll.setWidget(self.result_container)
        right_layout.addWidget(self.result_scroll)

        # Loading overlay
        self.loading = LoadingOverlay(right_panel)

        layout.addWidget(right_panel, stretch=1)

    def _on_analyze(self):
        """Обработка кнопки анализа"""
        text = self.text_input.toPlainText().strip()

        if len(text) < 10:
            QMessageBox.warning(
                self, "Ошибка", "Введите минимум 10 символов для анализа"
            )
            return

        # Показываем загрузку
        self.loading.show_loading("Анализируем текст через AI...")
        self.analyze_btn.setEnabled(False)

        # Запускаем в отдельном потоке
        self.worker = AnalysisWorker(text, self.openai_service)
        self.worker.finished.connect(self._on_analysis_finished)
        self.worker.error.connect(self._on_analysis_error)
        self.worker.start()

    def _on_analysis_finished(self, result: CompetitorAnalysis):
        """Обработка завершения анализа"""
        self.loading.hide_loading()
        self.analyze_btn.setEnabled(True)
        self.current_result = result

        # Очищаем предыдущие результаты
        while self.result_layout.count():
            item = self.result_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        # Добавляем карточку результата
        result_card = CompetitorResultCard(result)
        self.result_layout.addWidget(result_card)
        self.result_layout.addStretch()

        # Добавляем в историю
        preview = self.text_input.toPlainText()[:50] + "..."
        self.history_added.emit("text", preview, result.summary[:60])

    def _on_analysis_error(self, error_msg: str):
        """Обработка ошибки анализа"""
        self.loading.hide_loading()
        self.analyze_btn.setEnabled(True)

        QMessageBox.critical(self, "Ошибка", f"Не удалось выполнить анализ:\n{error_msg}")
