"""
Вкладка анализа изображения
"""
import os
from pathlib import Path

from PyQt6.QtCore import Qt, QThread, pyqtSignal
from PyQt6.QtGui import QFont, QPixmap
from PyQt6.QtWidgets import (
    QFileDialog,
    QFrame,
    QHBoxLayout,
    QLabel,
    QMessageBox,
    QPushButton,
    QScrollArea,
    QVBoxLayout,
    QWidget,
)

from backend.models.schemas import ImageAnalysis
from backend.services.openai_service import OpenAIService
from desktop.ui.widgets.loading_overlay import LoadingOverlay
from desktop.ui.widgets.result_cards import ImageResultCard


class ImageAnalysisWorker(QThread):
    """Рабочий поток для анализа изображения"""

    finished = pyqtSignal(object)  # ImageAnalysis или Exception
    error = pyqtSignal(str)

    def __init__(self, image_path: str, openai_service: OpenAIService):
        super().__init__()
        self.image_path = image_path
        self.openai_service = openai_service

    def run(self):
        """Выполнить анализ в отдельном потоке"""
        try:
            import asyncio

            # Читаем файл
            with open(self.image_path, "rb") as f:
                image_bytes = f.read()

            # Определяем MIME тип
            ext = Path(self.image_path).suffix.lower()
            mime_types = {
                ".png": "image/png",
                ".jpg": "image/jpeg",
                ".jpeg": "image/jpeg",
                ".gif": "image/gif",
                ".webp": "image/webp",
            }
            mime_type = mime_types.get(ext, "image/png")

            # Запускаем async метод в новом event loop
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            result = loop.run_until_complete(
                self.openai_service.analyze_image(image_bytes, mime_type)
            )
            loop.close()
            self.finished.emit(result)
        except Exception as e:
            self.error.emit(str(e))


class ImageTab(QWidget):
    """Вкладка анализа изображения"""

    history_added = pyqtSignal(str, str, str)  # type, request_summary, response_summary

    def __init__(self, openai_service: OpenAIService, parent=None):
        super().__init__(parent)
        self.openai_service = openai_service
        self.current_image_path = None
        self.current_result = None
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
        title = QLabel("🖼️ Анализ изображения")
        title.setFont(QFont("Segoe UI", 16, QFont.Weight.Bold))
        title.setStyleSheet("color: white; background: transparent;")
        left_layout.addWidget(title)

        # Описание
        desc = QLabel("Загрузите баннер, рекламное изображение или скриншот для AI-анализа")
        desc.setWordWrap(True)
        desc.setStyleSheet("color: #9ca3af; font-size: 13px; background: transparent;")
        left_layout.addWidget(desc)

        left_layout.addSpacing(8)

        # Зона загрузки
        self.drop_zone = QFrame()
        self.drop_zone.setFrameShape(QFrame.Shape.StyledPanel)
        self.drop_zone.setMinimumHeight(200)
        self.drop_zone.setStyleSheet("""
            QFrame {
                background-color: #1f2937;
                border: 2px dashed #374151;
                border-radius: 12px;
            }
            QFrame:hover {
                border-color: #3b82f6;
            }
        """)
        drop_layout = QVBoxLayout(self.drop_zone)
        drop_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.drop_icon = QLabel("📁")
        self.drop_icon.setStyleSheet("font-size: 48px; background: transparent;")
        self.drop_icon.setAlignment(Qt.AlignmentFlag.AlignCenter)
        drop_layout.addWidget(self.drop_icon)

        self.drop_text = QLabel("Перетащите изображение сюда\nили нажмите кнопку ниже")
        self.drop_text.setStyleSheet("color: #9ca3af; background: transparent;")
        self.drop_text.setAlignment(Qt.AlignmentFlag.AlignCenter)
        drop_layout.addWidget(self.drop_text)

        # Кнопка выбора файла
        self.select_btn = QPushButton("Выбрать файл")
        self.select_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.select_btn.setStyleSheet("""
            QPushButton {
                background-color: #374151;
                color: #e5e7eb;
                border: none;
                border-radius: 6px;
                padding: 8px 16px;
                font-size: 13px;
            }
            QPushButton:hover {
                background-color: #4b5563;
            }
        """)
        self.select_btn.clicked.connect(self._select_file)
        drop_layout.addWidget(self.select_btn, alignment=Qt.AlignmentFlag.AlignCenter)

        left_layout.addWidget(self.drop_zone)

        # Превью изображения
        self.preview_label = QLabel()
        self.preview_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.preview_label.setStyleSheet("background: transparent;")
        self.preview_label.hide()
        left_layout.addWidget(self.preview_label)

        # Кнопка анализа
        self.analyze_btn = QPushButton("🔍 Анализировать изображение")
        self.analyze_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.analyze_btn.setMinimumHeight(44)
        self.analyze_btn.setEnabled(False)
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

        # Кнопка очистки
        self.clear_btn = QPushButton("🗑️ Очистить")
        self.clear_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.clear_btn.setStyleSheet("""
            QPushButton {
                background-color: transparent;
                color: #9ca3af;
                border: 1px solid #374151;
                border-radius: 8px;
                padding: 8px 16px;
                font-size: 13px;
            }
            QPushButton:hover {
                color: #ef4444;
                border-color: #ef4444;
            }
        """)
        self.clear_btn.clicked.connect(self._clear)
        self.clear_btn.hide()
        left_layout.addWidget(self.clear_btn)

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
            "Загрузите изображение слева для анализа"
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

    def _select_file(self):
        """Выбор файла изображения"""
        file_path, _ = QFileDialog.getOpenFileName(
            self,
            "Выберите изображение",
            "",
            "Images (*.png *.jpg *.jpeg *.gif *.webp)",
        )
        if file_path:
            self._load_image(file_path)

    def _load_image(self, file_path: str):
        """Загрузка и отображение изображения"""
        self.current_image_path = file_path

        # Показываем превью
        pixmap = QPixmap(file_path)
        scaled_pixmap = pixmap.scaled(
            350, 250, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation
        )
        self.preview_label.setPixmap(scaled_pixmap)
        self.preview_label.show()

        # Скрываем зону загрузки
        self.drop_zone.hide()

        # Показываем кнопки
        self.analyze_btn.setEnabled(True)
        self.clear_btn.show()

        # Очищаем результаты
        self._clear_results()

    def _on_analyze(self):
        """Запуск анализа"""
        if not self.current_image_path:
            return

        self.loading.show_loading("Анализируем изображение через AI...")
        self.analyze_btn.setEnabled(False)

        self.worker = ImageAnalysisWorker(self.current_image_path, self.openai_service)
        self.worker.finished.connect(self._on_analysis_finished)
        self.worker.error.connect(self._on_analysis_error)
        self.worker.start()

    def _on_analysis_finished(self, result: ImageAnalysis):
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
        result_card = ImageResultCard(result)
        self.result_layout.addWidget(result_card)
        self.result_layout.addStretch()

        # Добавляем в историю
        filename = os.path.basename(self.current_image_path)
        self.history_added.emit("image", filename, result.description[:60])

    def _on_analysis_error(self, error_msg: str):
        """Обработка ошибки"""
        self.loading.hide_loading()
        self.analyze_btn.setEnabled(True)
        QMessageBox.critical(self, "Ошибка", f"Не удалось проанализировать:\n{error_msg}")

    def _clear(self):
        """Очистка"""
        self.current_image_path = None
        self.current_result = None

        self.preview_label.hide()
        self.preview_label.clear()
        self.drop_zone.show()
        self.analyze_btn.setEnabled(False)
        self.clear_btn.hide()

        self._clear_results()

    def _clear_results(self):
        """Очистка результатов"""
        while self.result_layout.count():
            item = self.result_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        self.placeholder = QLabel(
            "Результаты анализа появятся здесь\n\n"
            "Загрузите изображение слева для анализа"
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
