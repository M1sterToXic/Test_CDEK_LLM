# CDEK RAG Bot

Сервис реализует контекстный чат-бот для консультаций по программе стажировки CdekStart.

## Что делает проект

1. Принимает запросы через `POST /chat`.
2. Поддерживает контекст диалога через `session_id`.
3. Задает уточняющий вопрос, если для ответа нужна страна, но она не указана.
4. Отвечает строго по базе знаний из `data/`.
5. Работает через OpenRouter с моделью `z-ai/glm-4.5-air:free`.

## Структура базы знаний

В `data/` используются 5 файлов:

1. `general_info.txt`
2. `deadlines.txt`
3. `benefits.txt`
4. `germany_rules.txt`
5. `france_rules.txt`

## Запуск через Docker Compose

1. Скопируйте `.env.example` в `.env`.
2. Зарегистрируйтесь на сайте OpenRouter, создайте API-ключ в профиле и укажите его в .env в переменной `OPENROUTER_API_KEY` в `.env`.
3. Запустите:

```bash
docker-compose up --build
```

Сервис будет доступен на `http://localhost:8000/chat`.

## Пример запроса

```bash
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d '{"message":"Какая ставка стипендии?"}'
```

Пример продолжения диалога с `session_id`:

```bash
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d '{"session_id":"<SESSION_ID>","message":"Во Франции"}'
```

## Ограничения и особенности моделей

1. Для бесплатных моделей OpenRouter возможны лимиты по количеству запросов и временная недоступность.
2. Если `OPENROUTER_API_KEY` не задан и `USE_STUB_LLM=false`, генерация ответа от LLM недоступна.
3. Чтобы запускать проект без внешнего API для локальной проверки логики, можно установить `USE_STUB_LLM=true`.

