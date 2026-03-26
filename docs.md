# Документация API — Мониторинг конкурентов

## Содержание

1. [Структура проекта](#структура-проекта)
2. [Описание API](#описание-api)
3. [Примеры запросов](#примеры-запросов)
4. [Мультимодальные функции](#мультимодальные-функции)
5. [Модели данных](#модели-данных)
6. [Конфигурация](#конфигурация)
7. [Коды ошибок](#коды-ошибок)
8. [Безопасность](#безопасность)

---

## Структура проекта

```
pem08/
│
├── backend/                     # Backend модуль
│   ├── __init__.py
│   ├── main.py                  # Главный файл FastAPI
│   ├── config.py                # Конфигурация, логирование
│   │
│   ├── models/                  # Pydantic модели
│   │   ├── __init__.py
│   │   └── schemas.py           # Схемы запросов/ответов
│   │
│   └── services/                # Бизнес-логика
│       ├── __init__.py
│       ├── openai_service.py    # Интеграция с ProxyAPI (текст + vision)
│       ├── parser_service.py    # Парсинг через Selenium Chrome
│       └── history_service.py   # Управление историей
│
├── desktop/                     # Десктопное приложение (PyQt6)
│   ├── main.py                  # Точка входа
│   ├── requirements.txt         # Зависимости (PyQt6, qasync)
│   ├── ui/
│   │   ├── main_window.py       # Главное окно
│   │   ├── tabs/                # Вкладки: text, image, parse, history
│   │   └── widgets/             # Компоненты: sidebar, result_cards, loading_overlay
│   └── README.md
│
├── frontend/                    # Веб-интерфейс
│   ├── index.html               # Главная HTML страница
│   ├── styles.css               # CSS стили
│   └── app.js                   # JavaScript приложение
│
├── run.py                       # Скрипт запуска сервера
├── requirements.txt             # Python зависимости
├── env.example.txt              # Пример переменных окружения
├── history.json                 # Файл истории запросов
├── README.md                    # Описание проекта
└── docs.md                      # Эта документация
```

---

## Описание API

### Базовый URL

```
http://localhost:8000
```

### Эндпоинты

| Метод | Путь | Описание |
|-------|------|----------|
| GET | `/` | Главная страница (веб-интерфейс) |
| POST | `/analyze_text` | Анализ текста конкурента |
| POST | `/analyze_image` | Анализ изображения конкурента |
| POST | `/parse_demo` | Парсинг и анализ сайта через Chrome |
| GET | `/history` | Получение истории запросов |
| DELETE | `/history` | Очистка истории запросов |
| GET | `/health` | Проверка работоспособности |
| GET | `/docs` | Swagger UI документация |
| GET | `/redoc` | ReDoc документация |

---

## Примеры запросов

### 1. Анализ текста (`POST /analyze_text`)

**Запрос:**
```bash
curl -X POST "http://localhost:8000/analyze_text" \
  -H "Content-Type: application/json" \
  -d '{
    "text": "Наша компания предлагает уникальные решения для бизнеса. Мы работаем на рынке 10 лет и обслуживаем более 1000 клиентов. Наши преимущества: быстрая доставка, гарантия качества, индивидуальный подход к каждому клиенту."
  }'
```

**Ответ:**
```json
{
  "success": true,
  "analysis": {
    "strengths": [
      "Долгий опыт работы на рынке (10 лет)",
      "Большая клиентская база (1000+ клиентов)",
      "Комплексный подход к обслуживанию"
    ],
    "weaknesses": [
      "Отсутствие конкретных цен",
      "Нет упоминания о технологиях",
      "Общие формулировки без специфики"
    ],
    "unique_offers": [
      "Индивидуальный подход к каждому клиенту",
      "Гарантия качества"
    ],
    "recommendations": [
      "Добавить конкретные цифры и кейсы",
      "Указать уникальные технологические преимущества",
      "Включить отзывы клиентов"
    ],
    "summary": "Компания позиционирует себя как надёжного партнёра с опытом, но маркетинговые материалы требуют конкретизации.",
    "design_score": 5,
    "animation_potential": "Заголовок и перечисление преимуществ можно анимировать появлением по очереди"
  },
  "error": null
}
```

### 2. Анализ изображения (`POST /analyze_image`)

**Запрос:**
```bash
curl -X POST "http://localhost:8000/analyze_image" \
  -F "file=@banner.jpg"
```

**Ответ:**
```json
{
  "success": true,
  "analysis": {
    "description": "Рекламный баннер с изображением продукта на синем градиентном фоне. Крупный заголовок белым шрифтом, кнопка CTA оранжевого цвета.",
    "marketing_insights": [
      "Чёткая визуальная иерархия привлекает внимание",
      "Контрастная цветовая схема выделяет CTA",
      "Минималистичный дизайн не перегружает восприятие"
    ],
    "visual_style_score": 7,
    "visual_style_analysis": "Современный корпоративный стиль с хорошим балансом элементов.",
    "recommendations": [
      "Добавить социальное доказательство (отзывы, рейтинги)",
      "Увеличить размер CTA кнопки",
      "Рассмотреть A/B тестирование цветов"
    ],
    "design_score": 8,
    "animation_potential": "CTA кнопка и заголовок хорошо подойдут для пульсирующей анимации"
  },
  "error": null
}
```

### 3. Парсинг сайта (`POST /parse_demo`)

**Запрос:**
```bash
curl -X POST "http://localhost:8000/parse_demo" \
  -H "Content-Type: application/json" \
  -d '{
    "url": "example.com"
  }'
```

Поле `url` опционально — если не указано, используется `default_parse_url` из конфигурации.

**Ответ:**
```json
{
  "success": true,
  "data": {
    "url": "https://example.com",
    "title": "Example Domain",
    "h1": "Example Domain",
    "first_paragraph": "This domain is for use in illustrative examples in documents.",
    "analysis": {
      "strengths": ["..."],
      "weaknesses": ["..."],
      "unique_offers": ["..."],
      "recommendations": ["..."],
      "summary": "...",
      "design_score": 0,
      "animation_potential": ""
    }
  },
  "error": null
}
```

### 4. Получение истории (`GET /history`)

**Запрос:**
```bash
curl -X GET "http://localhost:8000/history"
```

**Ответ:**
```json
{
  "items": [
    {
      "id": "550e8400-e29b-41d4-a716-446655440000",
      "timestamp": "2024-01-15T10:30:00",
      "request_type": "text",
      "request_summary": "Наша компания предлагает уникальные решения...",
      "response_summary": "Компания позиционирует себя как надёжного партнёра..."
    }
  ],
  "total": 1
}
```

### 5. Очистка истории (`DELETE /history`)

**Запрос:**
```bash
curl -X DELETE "http://localhost:8000/history"
```

**Ответ:**
```json
{
  "success": true,
  "message": "История очищена"
}
```

### 6. Проверка здоровья (`GET /health`)

**Запрос:**
```bash
curl -X GET "http://localhost:8000/health"
```

**Ответ:**
```json
{
  "status": "healthy",
  "service": "Competitor Monitor",
  "version": "1.0.0"
}
```

---

## Мультимодальные функции

### Анализ текста

Принимает любой текстовый контент конкурентов:
- Описания продуктов
- Тексты с лендингов
- Рекламные объявления
- Посты в социальных сетях
- Email-рассылки

**Минимальная длина:** 10 символов  
**Модель:** `OPENAI_MODEL` (по умолчанию `gpt-4o-mini`)

### Анализ изображений

Поддерживаемые форматы: JPEG/JPG, PNG, GIF, WebP  
**Максимальный размер:** 10 MB (рекомендуется до 4 MB для быстрой обработки)

Что можно анализировать:
- Рекламные баннеры
- Скриншоты сайтов
- Фотографии упаковки
- Креативы для социальных сетей
- Логотипы и фирменный стиль

**Модель:** `OPENAI_VISION_MODEL` (по умолчанию `gpt-4o-mini`)

### Парсинг веб-страниц

Страница открывается в **headless Chrome** (Selenium), делается **полноэкранный скриншот** 1920×1080, после чего он отправляется в Vision API для комплексного анализа дизайна и контента.

Одновременно извлекаются текстовые элементы:
- `<title>` — заголовок страницы
- `<h1>` — главный заголовок
- Первый значимый `<p>` — первый абзац (минимум 50 символов, до 500)

**Логика анализа:**
1. Если скриншот получен → `analyze_website_screenshot` (Vision API: скриншот + текстовый контекст)
2. Если скриншот недоступен → fallback: `analyze_parsed_content` (текстовый анализ title + h1 + paragraph)

**Особенности:**
- Автоматическое добавление протокола `https://`
- Ожидание загрузки динамического контента (2 сек после загрузки `body`)
- Таймаут загрузки страницы: 10 секунд (настраивается через `parser_timeout`)
- Поддержка Google Chrome и Chromium, включая snap-версию

---

## Модели данных

### TextAnalysisRequest
```typescript
{
  text: string  // Минимум 10 символов
}
```

### ParseDemoRequest
```typescript
{
  url?: string  // URL сайта (опционально; если не указан, используется default_parse_url)
}
```

### CompetitorAnalysis
```typescript
{
  strengths: string[]        // Сильные стороны (3–5 пунктов)
  weaknesses: string[]       // Слабые стороны (3–5 пунктов)
  unique_offers: string[]    // Уникальные предложения (3–5 пунктов)
  recommendations: string[]  // Рекомендации (3–5 пунктов)
  summary: string            // Общее резюме
  design_score: number       // Оценка дизайна 0–10
  animation_potential: string // Потенциал для анимации элементов
}
```

### ImageAnalysis
```typescript
{
  description: string           // Описание изображения
  marketing_insights: string[]  // Маркетинговые инсайты (3–5 пунктов)
  visual_style_score: number    // Оценка визуального стиля 0–10
  visual_style_analysis: string // Анализ стиля
  recommendations: string[]     // Рекомендации (3–5 пунктов)
  design_score: number          // Оценка дизайна 0–10
  animation_potential: string   // Потенциал для анимации элементов
}
```

### ParsedContent
```typescript
{
  url: string                      // Итоговый URL (с протоколом)
  title?: string                   // Заголовок страницы
  h1?: string                      // Главный заголовок
  first_paragraph?: string         // Первый абзац
  analysis?: CompetitorAnalysis    // Результат AI-анализа
  error?: string                   // Ошибка парсинга (если есть)
}
```

### HistoryItem
```typescript
{
  id: string               // UUID записи
  timestamp: datetime      // Время запроса
  request_type: string     // "text" | "image" | "parse"
  request_summary: string  // Краткое описание запроса
  response_summary: string // Краткое описание ответа
}
```

---

## Конфигурация

### Переменные окружения

| Переменная | Описание | По умолчанию |
|------------|----------|--------------|
| `PROXY_API_KEY` | API ключ [ProxyAPI](https://proxyapi.ru/) | — |
| `OPENAI_MODEL` | Модель для текстового анализа | `gpt-4o-mini` |
| `OPENAI_VISION_MODEL` | Модель для vision-анализа | `gpt-4o-mini` |
| `CHROME_BIN` | Путь к бинарнику Chrome/Chromium | авто-поиск |
| `CHROME_USER_DATA_DIR` | Каталог профиля Chrome | авто |

### ProxyAPI

Проект использует [ProxyAPI](https://proxyapi.ru/) — OpenAI-совместимый API для России:
- Без VPN и блокировок
- Оплата в рублях
- Base URL: `https://api.proxyapi.ru/openai/v1`
- [Документация](https://proxyapi.ru/docs/openai-text-generation)

### Настройки по умолчанию (config.py)

| Параметр | Значение |
|----------|----------|
| `api_host` | `0.0.0.0` |
| `api_port` | `8000` |
| `history_file` | `history.json` |
| `max_history_items` | `10` |
| `parser_timeout` | `10` сек |
| `default_parse_url` | `https://example.com` |

---

## Коды ошибок

| Код | Описание |
|-----|----------|
| 200 | Успешный запрос |
| 400 | Некорректный запрос (неверный формат файла, слишком короткий текст) |
| 422 | Ошибка валидации данных (Pydantic) |
| 500 | Внутренняя ошибка сервера |

Ошибки парсинга (Chrome/Selenium) возвращаются со статусом 200, но с `success: false` и полем `error`:

| Сообщение | Причина |
|-----------|---------|
| `Не удалось найти сайт по указанному адресу` | DNS не разрешён |
| `Соединение отклонено сервером` | `ERR_CONNECTION_REFUSED` |
| `Превышено время ожидания соединения` | `ERR_CONNECTION_TIMED_OUT` |
| `Превышено время ожидания загрузки страницы` | Selenium `TimeoutException` |
| `Не найден Chrome/Chromium` | Chrome не установлен |

---

## Безопасность

⚠️ **Важно:**
- Не храните API ключи в коде
- Используйте `.env` файл для секретов, добавьте его в `.gitignore`
- В продакшене используйте HTTPS
- Настройте CORS для конкретных доменов (сейчас разрешены все: `allow_origins=["*"]`)
