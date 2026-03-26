# Мониторинг конкурентов — AI Ассистент

MVP приложение для анализа конкурентной среды с поддержкой мультимодальности (текст, изображения, сайты).

![Python](https://img.shields.io/badge/Python-3.9+-blue.svg)
![FastAPI](https://img.shields.io/badge/FastAPI-0.104+-green.svg)
![ProxyAPI](https://img.shields.io/badge/ProxyAPI-GPT--4o-purple.svg)

## Описание

Приложение анализирует информацию о конкурентах тремя способами:

- **Текст** — принимает описание конкурента и возвращает структурированный анализ: сильные/слабые стороны, уникальные предложения, рекомендации
- **Изображения** — баннеры, скриншоты, упаковки: оценивает визуальный стиль, даёт маркетинговые инсайты
- **Сайт по URL** — открывает страницу через Chrome, делает скриншот и анализирует дизайн + контент через Vision API
- **История** — последние 10 запросов сохраняются автоматически

Доступны два интерфейса: **веб-приложение** (FastAPI + Vanilla JS) и **десктоп** (PyQt6).

## Быстрый старт

### 1. Установка зависимостей

```bash
python -m venv venv
source venv/bin/activate        # Linux/Mac
# venv\Scripts\activate         # Windows

pip install -r requirements.txt
```

### 2. Переменные окружения

Создайте файл `.env` (используйте `env.example.txt` как шаблон):

```env
PROXY_API_KEY=your_proxyapi_key_here
OPENAI_MODEL=gpt-4o-mini
OPENAI_VISION_MODEL=gpt-4o-mini
```

Проект использует [ProxyAPI](https://proxyapi.ru/) — OpenAI-совместимый прокси для России (без VPN, оплата в рублях).

### 3. Требования к системе

Для парсинга сайтов необходим установленный **Chrome или Chromium**:

```bash
# Ubuntu/Debian
sudo apt install chromium-browser

# или Google Chrome
wget -q -O - https://dl.google.com/linux/linux_signing_key.pub | sudo apt-key add -
sudo apt install google-chrome-stable
```

ChromeDriver загружается автоматически через `webdriver-manager`.

### 4. Запуск веб-приложения

```bash
python run.py
```

Приложение будет доступно по адресу: http://localhost:8000

### 5. Запуск десктопного приложения

```bash
python -m desktop.main
```

## Структура проекта

```
pem08/
├── backend/
│   ├── main.py              # FastAPI приложение
│   ├── config.py            # Конфигурация (настройки, логирование)
│   ├── models/
│   │   └── schemas.py       # Pydantic модели запросов и ответов
│   └── services/
│       ├── openai_service.py    # Работа с ProxyAPI (текст + vision)
│       ├── parser_service.py    # Парсинг через Selenium Chrome (скриншоты)
│       └── history_service.py   # Управление историей (history.json)
├── desktop/
│   ├── main.py              # Точка входа PyQt6 приложения
│   ├── requirements.txt     # Зависимости десктопа (PyQt6, qasync)
│   ├── ui/
│   │   ├── main_window.py   # Главное окно
│   │   ├── tabs/            # Вкладки: text, image, parse, history
│   │   └── widgets/         # Компоненты: sidebar, result_cards, loading_overlay
│   └── README.md
├── frontend/
│   ├── index.html           # HTML страница
│   ├── styles.css           # Стили
│   └── app.js               # JavaScript логика
├── run.py                   # Скрипт запуска сервера
├── requirements.txt         # Python зависимости
├── env.example.txt          # Пример .env файла
├── history.json             # История запросов (создаётся автоматически)
└── docs.md                  # Документация API
```

## Функциональность

### Анализ текста (`POST /analyze_text`)
- Принимает текст конкурента (минимум 10 символов)
- Возвращает: сильные стороны, слабые стороны, уникальные предложения, рекомендации, общее резюме

### Анализ изображений (`POST /analyze_image`)
- Форматы: JPEG, PNG, GIF, WebP (до 10 MB)
- Возвращает: описание, маркетинговые инсайты, оценку визуального стиля (0–10), рекомендации

### Парсинг сайтов (`POST /parse_demo`)
- Открывает страницу в headless Chrome, делает скриншот 1920×1080
- Извлекает: title, h1, первый абзац (>50 символов)
- Анализирует скриншот через Vision API (если скриншот недоступен — fallback на текстовый анализ)
- Требует установленного Chrome/Chromium

### История (`GET /history`, `DELETE /history`)
- Хранит последние 10 запросов в `history.json`
- Каждая запись: тип запроса, краткое описание, время, summary ответа

## Технологии

| Слой | Технология |
|------|-----------|
| Backend | FastAPI, Python 3.9+, uvicorn |
| AI | ProxyAPI (OpenAI-совместимый), GPT-4o-mini |
| Парсинг | Selenium, Chrome/Chromium, webdriver-manager |
| Desktop | PyQt6, qasync |
| Frontend | Vanilla JS, CSS3 |
| Валидация | Pydantic v2, pydantic-settings |

## API Документация

После запуска сервера:
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc
- Подробная документация: [docs.md](docs.md)

## Конфигурация

| Переменная | Описание | По умолчанию |
|------------|----------|--------------|
| `PROXY_API_KEY` | Ключ [ProxyAPI](https://proxyapi.ru/) | — |
| `OPENAI_MODEL` | Модель для текстового анализа | `gpt-4o-mini` |
| `OPENAI_VISION_MODEL` | Модель для vision анализа | `gpt-4o-mini` |
| `CHROME_BIN` | Путь к Chrome/Chromium (опционально) | авто-поиск |
| `CHROME_USER_DATA_DIR` | Каталог профиля Chrome (опционально) | авто |

## Требования

- Python 3.9+
- Chrome или Chromium (для парсинга сайтов)
- Ключ ProxyAPI с доступом к GPT-4o-mini
- Интернет-соединение

## Лицензия

MIT License
