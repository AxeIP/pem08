"""
Вкладка парсинга сайта
"""
import base64

from PyQt6.QtCore import Qt, QThread, pyqtSignal
from PyQt6.QtGui import QFont, QPixmap
from PyQt6.QtWidgets import (
    QFrame,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMessageBox,
    QPushButton,
    QScrollArea,
    QVBoxLayout,
    QWidget,
)

from backend.models.schemas import CompetitorAnalysis, ParsedContent
from backend.services.openai_service import OpenAIService
from backend.services.parser_service import ParserService
from desktop.ui.widgets.loading_overlay import LoadingOverlay
from desktop.ui.widgets.result_cards import CompetitorResultCard, ParseResultCard


class ParseWorker(QThread):
    """Рабочий поток для парсинга и анализа сайта"""

    # ParsedContent, CompetitorAnalysis, screenshot_bytes
    finished = pyqtSignal(object, object, object)
    error = pyqtSignal(str)

    def __init__(
        self,
        url: str,
        parser_service: ParserService,
        openai_service: OpenAIService,
    ):
        super().__init__()
        self.url = url
        self.parser_service = parser_service
        self.openai_service = openai_service

    def run(self):
        """Выполнить парсинг и анализ"""
        try:
            import asyncio
            from backend.models.schemas import ParsedContent

            # Парсим сайт (синхронно в этом потоке) - вызываем _parse_sync напрямую
            title, h1, first_paragraph, screenshot_bytes, error = \
                self.parser_service._parse_sync(self.url)

            if error:
                self.error.emit(error)
                return

            # Создаем объект ParsedContent
            parsed = ParsedContent(
                url=self.url,
                title=title,
                h1=h1,
                first_paragraph=first_paragraph,
            )

            # Анализируем скриншот через asyncio
            analysis = None
            if screenshot_bytes:
                loop = asyncio.new_event_loop()
                asyncio.set_event_loop(loop)
                analysis = loop.run_until_complete(
                    self.openai_service.analyze_website_screenshot(
                        screenshot_bytes, title or "", h1
                    )
                )
                loop.close()
                parsed.analysis = analysis

            self.finished.emit(parsed, analysis, screenshot_bytes)

        except Exception as e:
            self.error.emit(str(e))


class ParseTab(QWidget):
    """Вкладка парсинга сайта"""

    history_added = pyqtSignal(str, str, str)  # type, request_summary, response_summary

    def __init__(
        self,
        parser_service: ParserService,
        openai_service: OpenAIService,
        parent=None,
    ):
        super().__init__(parent)
        self.parser_service = parser_service
        self.openai_service = openai_service
        self.current_parsed = None
        self.current_analysis = None
        self.worker = None

        self._setup_ui()

    def _setup_ui(self):
        """Настройка интерфейса"""
        layout = QHBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(20)

        # === ЛЕВАЯ ПАНЕЛЬ ===
        left_panel = QFrame()
        left_panel.setFrameShape(QFrame.Shape.NoFrame)
        left_panel.setFixedWidth(400)
        left_panel.setStyleSheet("background-color: #111827; border-radius: 12px;")

        left_layout = QVBoxLayout(left_panel)
        left_layout.setContentsMargins(20, 20, 20, 20)
        left_layout.setSpacing(16)

        # Заголовок
        title = QLabel("🌐 Парсинг сайта")
        title.setFont(QFont("Segoe UI", 16, QFont.Weight.Bold))
        title.setStyleSheet("color: white; background: transparent;")
        left_layout.addWidget(title)

        # Описание
        desc = QLabel("Введите URL сайта конкурента. Приложение загрузит страницу, "
                    "сделает скриншот и проанализирует через AI.")
        desc.setWordWrap(True)
        desc.setStyleSheet("color: #9ca3af; font-size: 13px; background: transparent;")
        left_layout.addWidget(desc)

        left_layout.addSpacing(8)

        # Поле ввода URL
        url_label = QLabel("URL сайта")
        url_label.setStyleSheet("color: #d1d5db; font-size: 13px; background: transparent;")
        left_layout.addWidget(url_label)

        self.url_input = QLineEdit()
        self.url_input.setPlaceholderText("example.com или https://example.com")
        self.url_input.setMinimumHeight(40)
        self.url_input.setStyleSheet("""
            QLineEdit {
                background-color: #1f2937;
                border: 1px solid #374151;
                border-radius: 8px;
                padding: 8px 12px;
                color: #e5e7eb;
                font-size: 14px;
            }
            QLineEdit:focus {
                border: 1px solid #3b82f6;
            }
        """)
        self.url_input.returnPressed.connect(self._on_parse)
        left_layout.addWidget(self.url_input)

        # Кнопка парсинга
        self.parse_btn = QPushButton("🌐 Загрузить и анализировать")
        self.parse_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.parse_btn.setMinimumHeight(44)
        self.parse_btn.setStyleSheet("""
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
        self.parse_btn.clicked.connect(self._on_parse)
        left_layout.addWidget(self.parse_btn)

        left_layout.addSpacing(16)

        # Превью скриншота
        self.screenshot_label = QLabel()
        self.screenshot_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.screenshot_label.setStyleSheet("background: transparent;")
        self.screenshot_label.hide()
        left_layout.addWidget(self.screenshot_label)

        left_layout.addStretch()
        layout.addWidget(left_panel)

        # === ПРАВАЯ ПАНЕЛЬ (результаты) ===
        right_panel = QFrame()
        right_panel.setFrameShape(QFrame.Shape.NoFrame)
        right_panel.setStyleSheet("background-color: #111827; border-radius: 12px;")

        right_layout = QVBoxLayout(right_panel)
        right_layout.setContentsMargins(20, 20, 20, 20)
        right_layout.setSpacing(16)

        # Заголовок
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
            "Введите URL слева и нажмите «Загрузить и анализировать»"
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

    def _on_parse(self):
        """Запуск парсинга"""
        url = self.url_input.text().strip()

        if not url:
            QMessageBox.warning(self, "Ошибка", "Введите URL сайта")
            return

        self.loading.show_loading("Загружаем сайт и делаем скриншот...")
        self.parse_btn.setEnabled(False)

        self.worker = ParseWorker(url, self.parser_service, self.openai_service)
        self.worker.finished.connect(self._on_parse_finished)
        self.worker.error.connect(self._on_parse_error)
        self.worker.start()

    def _on_parse_finished(self, parsed: ParsedContent, analysis: CompetitorAnalysis, screenshot_bytes: bytes):
        """Обработка завершения парсинга"""
        self.loading.hide_loading()
        self.parse_btn.setEnabled(True)
        self.current_parsed = parsed
        self.current_analysis = analysis

        # Показываем скриншот
        if screenshot_bytes:
            pixmap = QPixmap()
            pixmap.loadFromData(screenshot_bytes)
            scaled = pixmap.scaled(
                350, 250,
                Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothTransformation
            )
            self.screenshot_label.setPixmap(scaled)
            self.screenshot_label.show()

        # Очищаем предыдущие результаты
        while self.result_layout.count():
            item = self.result_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        # Данные сайта
        parse_card = ParseResultCard(parsed)
        self.result_layout.addWidget(parse_card)

        # AI анализ
        if analysis:
            analysis_card = CompetitorResultCard(analysis)
            self.result_layout.addWidget(analysis_card)

        self.result_layout.addStretch()

        # Добавляем в историю
        url = self.url_input.text().strip()
        self.history_added.emit("parse", url, analysis.summary[:60] if analysis else "Проанализирован сайт")

    def _on_parse_error(self, error_msg: str):
        """Обработка ошибки"""
        self.loading.hide_loading()
        self.parse_btn.setEnabled(True)
        QMessageBox.critical(self, "Ошибка", f"Не удалось проанализировать сайт:\n{error_msg}")
