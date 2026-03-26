"""
Виджеты для отображения результатов анализа
"""
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont
from PyQt6.QtWidgets import (
    QFrame,
    QHBoxLayout,
    QLabel,
    QProgressBar,
    QVBoxLayout,
    QWidget,
)

from backend.models.schemas import CompetitorAnalysis, ImageAnalysis, ParsedContent


class SectionCard(QFrame):
    """Карточка секции с заголовком и списком"""

    def __init__(self, title: str, icon: str, items: list, color: str = "#3b82f6", parent=None):
        super().__init__(parent)
        self.setFrameShape(QFrame.Shape.StyledPanel)
        self.setStyleSheet(f"""
            SectionCard {{
                background-color: #1f2937;
                border-radius: 12px;
                border: 1px solid #374151;
            }}
        """)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 16, 16, 16)
        layout.setSpacing(12)

        # Заголовок
        header = QHBoxLayout()
        icon_label = QLabel(icon)
        icon_label.setStyleSheet(f"font-size: 20px; color: {color}; background: transparent;")
        header.addWidget(icon_label)

        title_label = QLabel(title)
        title_label.setFont(QFont("Segoe UI", 12, QFont.Weight.Bold))
        title_label.setStyleSheet(f"color: {color}; background: transparent;")
        header.addWidget(title_label)
        header.addStretch()
        layout.addLayout(header)

        # Список пунктов
        if items:
            for item in items:
                item_widget = QLabel(f"• {item}")
                item_widget.setWordWrap(True)
                item_widget.setStyleSheet("""
                    color: #d1d5db;
                    font-size: 13px;
                    padding: 4px 0;
                    background: transparent;
                """)
                layout.addWidget(item_widget)
        else:
            empty = QLabel("Нет данных")
            empty.setStyleSheet("color: #6b7280; font-style: italic; background: transparent;")
            layout.addWidget(empty)

        layout.addStretch()


class SummaryCard(QFrame):
    """Карточка с резюме"""

    def __init__(self, text: str, parent=None):
        super().__init__(parent)
        self.setFrameShape(QFrame.Shape.StyledPanel)
        self.setStyleSheet("""
            SummaryCard {
                background-color: #1f2937;
                border-radius: 12px;
                border: 1px solid #374151;
            }
        """)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 16, 16, 16)
        layout.setSpacing(12)

        # Заголовок
        header = QLabel("📝 Резюме")
        header.setFont(QFont("Segoe UI", 13, QFont.Weight.Bold))
        header.setStyleSheet("color: #e5e7eb; background: transparent;")
        layout.addWidget(header)

        # Текст
        content = QLabel(text)
        content.setWordWrap(True)
        content.setStyleSheet("""
            color: #d1d5db;
            font-size: 14px;
            line-height: 1.5;
            background: transparent;
        """)
        layout.addWidget(content)


class ScoreCard(QFrame):
    """Карточка с прогресс-баром оценки"""

    def __init__(self, title: str, icon: str, score: int, color: str, description: str = "", parent=None):
        super().__init__(parent)
        self.setFrameShape(QFrame.Shape.StyledPanel)
        self.setStyleSheet("""
            ScoreCard {
                background-color: #1f2937;
                border-radius: 12px;
                border: 1px solid #374151;
            }
        """)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 16, 16, 16)

        # Заголовок
        header = QHBoxLayout()
        icon_label = QLabel(icon)
        icon_label.setStyleSheet(f"font-size: 20px; color: {color}; background: transparent;")
        header.addWidget(icon_label)

        title_label = QLabel(title)
        title_label.setFont(QFont("Segoe UI", 12, QFont.Weight.Bold))
        title_label.setStyleSheet(f"color: {color}; background: transparent;")
        header.addWidget(title_label)
        header.addStretch()
        layout.addLayout(header)

        # Прогресс бар
        score_bar = QProgressBar()
        score_bar.setRange(0, 10)
        score_bar.setValue(score)
        score_bar.setTextVisible(True)
        score_bar.setFormat(f"{score}/10")
        score_bar.setFixedHeight(24)
        score_bar.setStyleSheet(f"""
            QProgressBar {{
                background-color: #374151;
                border-radius: 12px;
                color: white;
                font-weight: bold;
            }}
            QProgressBar::chunk {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 {color}, stop:1 #ffffff);
                border-radius: 12px;
            }}
        """)
        layout.addWidget(score_bar)

        if description:
            desc = QLabel(description)
            desc.setWordWrap(True)
            desc.setStyleSheet("color: #9ca3af; font-size: 12px; background: transparent;")
            layout.addWidget(desc)


class CompetitorResultCard(QFrame):
    """Карточка результата анализа конкурента"""

    def __init__(self, result: CompetitorAnalysis, parent=None):
        super().__init__(parent)
        self.setFrameShape(QFrame.Shape.NoFrame)
        self.setStyleSheet("background: transparent;")

        layout = QVBoxLayout(self)
        layout.setSpacing(16)

        # Сетка 2x2 для основных секций
        grid = QHBoxLayout()
        grid.setSpacing(16)

        # Левая колонка
        left_col = QVBoxLayout()
        left_col.setSpacing(16)
        left_col.addWidget(SectionCard(
            "Сильные стороны", "✅", result.strengths, "#10b981"
        ))
        left_col.addWidget(SectionCard(
            "Слабые стороны", "❌", result.weaknesses, "#ef4444"
        ))
        grid.addLayout(left_col, stretch=1)

        # Правая колонка
        right_col = QVBoxLayout()
        right_col.setSpacing(16)
        right_col.addWidget(SectionCard(
            "Уникальные предложения", "💡", result.unique_offers, "#f59e0b"
        ))
        right_col.addWidget(SectionCard(
            "Рекомендации", "🎯", result.recommendations, "#8b5cf6"
        ))
        grid.addLayout(right_col, stretch=1)

        layout.addLayout(grid)

        # Оценки (design_score и animation_potential)
        scores_layout = QHBoxLayout()

        if result.design_score > 0:
            scores_layout.addWidget(ScoreCard(
                "Оценка дизайна", "🎨", result.design_score, "#8b5cf6"
            ))

        if result.animation_potential:
            anim_card = QFrame()
            anim_card.setFrameShape(QFrame.Shape.StyledPanel)
            anim_card.setStyleSheet("""
                QFrame {
                    background-color: #1f2937;
                    border-radius: 12px;
                    border: 1px solid #374151;
                }
            """)
            anim_layout = QVBoxLayout(anim_card)
            anim_layout.setContentsMargins(16, 16, 16, 16)

            anim_header = QLabel("✨ Потенциал анимации")
            anim_header.setFont(QFont("Segoe UI", 12, QFont.Weight.Bold))
            anim_header.setStyleSheet("color: #3b82f6; background: transparent;")
            anim_layout.addWidget(anim_header)

            anim_text = QLabel(result.animation_potential)
            anim_text.setWordWrap(True)
            anim_text.setStyleSheet("color: #d1d5db; font-size: 12px; background: transparent;")
            anim_layout.addWidget(anim_text)

            scores_layout.addWidget(anim_card)

        if scores_layout.count() > 0:
            layout.addLayout(scores_layout)

        # Резюме
        if result.summary:
            layout.addWidget(SummaryCard(result.summary))


class ImageResultCard(QFrame):
    """Карточка результата анализа изображения"""

    def __init__(self, result: ImageAnalysis, parent=None):
        super().__init__(parent)
        self.setFrameShape(QFrame.Shape.NoFrame)
        self.setStyleSheet("background: transparent;")

        layout = QVBoxLayout(self)
        layout.setSpacing(16)

        # Описание
        desc_card = QFrame()
        desc_card.setFrameShape(QFrame.Shape.StyledPanel)
        desc_card.setStyleSheet("""
            QFrame {
                background-color: #1f2937;
                border-radius: 12px;
                border: 1px solid #374151;
            }
        """)
        desc_layout = QVBoxLayout(desc_card)
        desc_layout.setContentsMargins(16, 16, 16, 16)

        desc_header = QLabel("🖼️ Описание изображения")
        desc_header.setFont(QFont("Segoe UI", 12, QFont.Weight.Bold))
        desc_header.setStyleSheet("color: #e5e7eb; background: transparent;")
        desc_layout.addWidget(desc_header)

        desc_text = QLabel(result.description)
        desc_text.setWordWrap(True)
        desc_text.setStyleSheet("color: #d1d5db; font-size: 13px; background: transparent;")
        desc_layout.addWidget(desc_text)
        layout.addWidget(desc_card)

        # Оценка визуального стиля
        score_card = QFrame()
        score_card.setFrameShape(QFrame.Shape.StyledPanel)
        score_card.setStyleSheet("""
            QFrame {
                background-color: #1f2937;
                border-radius: 12px;
                border: 1px solid #374151;
            }
        """)
        score_layout = QVBoxLayout(score_card)
        score_layout.setContentsMargins(16, 16, 16, 16)

        score_header = QLabel("⭐ Оценка визуального стиля")
        score_header.setFont(QFont("Segoe UI", 12, QFont.Weight.Bold))
        score_header.setStyleSheet("color: #e5e7eb; background: transparent;")
        score_layout.addWidget(score_header)

        # Прогресс бар для оценки
        score_bar = QProgressBar()
        score_bar.setRange(0, 10)
        score_bar.setValue(result.visual_style_score)
        score_bar.setTextVisible(True)
        score_bar.setFormat(f"{result.visual_style_score}/10")
        score_bar.setFixedHeight(24)
        score_bar.setStyleSheet("""
            QProgressBar {
                background-color: #374151;
                border-radius: 12px;
                color: white;
                font-weight: bold;
            }
            QProgressBar::chunk {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #3b82f6, stop:1 #8b5cf6);
                border-radius: 12px;
            }
        """)
        score_layout.addWidget(score_bar)

        if result.visual_style_analysis:
            style_text = QLabel(result.visual_style_analysis)
            style_text.setWordWrap(True)
            style_text.setStyleSheet("color: #9ca3af; font-size: 12px; background: transparent;")
            score_layout.addWidget(style_text)

        layout.addWidget(score_card)

        # Маркетинговые инсайты
        layout.addWidget(SectionCard(
            "📊 Маркетинговые инсайты", "💡", result.marketing_insights, "#3b82f6"
        ))

        # Рекомендации
        layout.addWidget(SectionCard(
            "🎯 Рекомендации", "✨", result.recommendations, "#8b5cf6"
        ))

        layout.addStretch()


class ParseResultCard(QFrame):
    """Карточка результата парсинга сайта"""

    def __init__(self, parsed: "ParsedContent", parent=None):
        super().__init__(parent)
        self.setFrameShape(QFrame.Shape.NoFrame)
        self.setStyleSheet("background: transparent;")

        layout = QVBoxLayout(self)
        layout.setSpacing(16)

        # Информация о сайте
        info_card = QFrame()
        info_card.setFrameShape(QFrame.Shape.StyledPanel)
        info_card.setStyleSheet("""
            QFrame {
                background-color: #1f2937;
                border-radius: 12px;
                border: 1px solid #374151;
            }
        """)
        info_layout = QVBoxLayout(info_card)
        info_layout.setContentsMargins(16, 16, 16, 16)
        info_layout.setSpacing(8)

        info_header = QLabel("🌐 Данные сайта")
        info_header.setFont(QFont("Segoe UI", 12, QFont.Weight.Bold))
        info_header.setStyleSheet("color: #e5e7eb; background: transparent;")
        info_layout.addWidget(info_header)

        if parsed.title:
            title_row = QHBoxLayout()
            title_label = QLabel("<b>Title:</b>")
            title_label.setStyleSheet("color: #9ca3af; background: transparent;")
            title_value = QLabel(parsed.title)
            title_value.setWordWrap(True)
            title_value.setStyleSheet("color: #d1d5db; background: transparent;")
            title_row.addWidget(title_label)
            title_row.addWidget(title_value, stretch=1)
            info_layout.addLayout(title_row)

        if parsed.h1:
            h1_row = QHBoxLayout()
            h1_label = QLabel("<b>H1:</b>")
            h1_label.setStyleSheet("color: #9ca3af; background: transparent;")
            h1_value = QLabel(parsed.h1)
            h1_value.setWordWrap(True)
            h1_value.setStyleSheet("color: #d1d5db; background: transparent;")
            h1_row.addWidget(h1_label)
            h1_row.addWidget(h1_value, stretch=1)
            info_layout.addLayout(h1_row)

        if parsed.first_paragraph:
            p_header = QLabel("<b>Первый абзац:</b>")
            p_header.setStyleSheet("color: #9ca3af; background: transparent;")
            info_layout.addWidget(p_header)

            p_text = QLabel(parsed.first_paragraph)
            p_text.setWordWrap(True)
            p_text.setStyleSheet("color: #d1d5db; font-size: 12px; background: transparent;")
            info_layout.addWidget(p_text)

        layout.addWidget(info_card)
