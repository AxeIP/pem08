# Competitor Monitor AI - Desktop

PyQt6 десктопное приложение для анализа конкурентов с использованием AI. Полный аналог веб-версии.

## Функции

- **📝 Анализ текста** — AI-анализ маркетинговых текстов конкурентов (сильные/слабые стороны, УТП, рекомендации)
- **🖼️ Анализ изображений** — анализ баннеров и рекламных материалов с оценкой визуального стиля
- **🌐 Парсинг сайтов** — загрузка сайта, скриншот и AI-анализ дизайна и контента
- **📋 История** — автоматическое сохранение последних 10 запросов

## Установка

Установите дополнительную зависимость для desktop-версии:

```bash
cd /home/alexey/workspace/learning/prompt/m4/PEm08
pip install PyQt6 qasync
```

Или из файла requirements.txt:
```bash
pip install -r desktop/requirements.txt
```

## Запуск

```bash
cd /home/alexey/workspace/learning/prompt/m4/PEm08
python -m desktop.main
```

## Структура

```
desktop/
├── main.py              # Точка входа
├── requirements.txt     # Доп. зависимости (PyQt6)
├── ui/
│   ├── main_window.py   # Главное окно
│   ├── widgets/         # UI компоненты
│   │   ├── sidebar.py
│   │   ├── loading_overlay.py
│   │   └── result_cards.py
│   └── tabs/            # Вкладки
│       ├── text_tab.py
│       ├── image_tab.py
│       ├── parse_tab.py
│       └── history_tab.py
└── README.md
```

## Использование backend сервисов

Desktop-приложение использует те же сервисы, что и веб-версия:
- `backend.services.openai_service.OpenAIService`
- `backend.services.parser_service.ParserService`
- `backend.services.history_service.HistoryService`
- `backend.models.schemas` — Pydantic модели

Настройки загружаются из `backend.config.settings` (тот же `.env` файл).
