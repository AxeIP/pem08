#!/usr/bin/env python3
"""
Competitor Monitor AI - Desktop Application
PyQt6 приложение для анализа конкурентов с использованием AI
"""
import sys
from pathlib import Path

# Добавляем корень проекта в путь для импорта backend
project_root = Path(__file__).parent.parent  # desktop/ -> PEm08/
sys.path.insert(0, str(project_root))

from PyQt6.QtWidgets import QApplication

from backend.config import setup_logging
from desktop.ui.main_window import MainWindow


def main():
    """Точка входа в приложение"""
    # Настройка логирования
    setup_logging()

    # Создаем приложение
    app = QApplication(sys.argv)
    app.setApplicationName("Competitor Monitor AI")
    app.setApplicationVersion("1.0.0")
    app.setOrganizationName("AI Assistant")

    # Создаем и показываем главное окно
    window = MainWindow()
    window.show()

    # Запускаем цикл событий
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
