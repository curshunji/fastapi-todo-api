# 🚀 FastAPI To-Do API (Async Production Architecture)

Асинхронный REST API сервис для управления задачами с JWT-авторизацией, кэшированием в Redis, фоновыми задачами и полной контейнеризацией.

## 🛠 Стек технологий
* **Backend:** Python 3.12+, FastAPI, Pydantic v2
* **База данных и ORM:** PostgreSQL 16, SQLAlchemy 2.0 (Async / `asyncpg`), Alembic (миграции)
* **Кэширование и фоновые задачи:** Redis 7 (`redis.asyncio`), FastAPI `BackgroundTasks`
* **Безопасность:** OAuth2 + JWT (`PyJWT`), хэширование паролей (`bcrypt`)
* **Тестирование:** Pytest, `pytest-asyncio`, `httpx` (`AsyncClient`), изоляция БД (`aiosqlite`) и кэша (`fakeredis`)
* **Инфраструктура:** Docker, Docker Compose (с проверкой `healthcheck`)

## ✨ Основной функционал
* Регистрация и аутентификация пользователей с выдачей Bearer JWT-токена.
* Полный CRUD для управления задачами с проверкой прав доступа (изоляция данных между пользователями).
* Фильтрация (`is_done`, `priority`) и пагинация (`limit`, `offset`) списка задач.
* Кэширование списков задач по паттерну **Cache-Aside** с автоматической инвалидацией при изменении данных.
* Фоновая отправка уведомлений при создании задачи без блокировки ответа клиенту.
* Автоматическое накатывание миграций Alembic при старте контейнера.

## 🚀 Быстрый запуск через Docker Compose

1. **Клонируйте репозиторий:**
   ```bash
   git clone https://github.com
   cd fastapi-todo-api
   ```

2. **Создайте файл с переменными окружения на основе шаблона:**
   ```bash
   cp .env.example .env
   ```

3. **Запустите проект:**
   ```bash
   docker compose up --build
   ```

После запуска сервисы будут доступны по адресам:
* **Интерактивная документация (Swagger UI):** `http://127.0.0`
* **Альтернативная документация (ReDoc):** `http://127.0.0`

## 🧪 Запуск автотестов

Тесты полностью изолированы от боевой базы и Redis (используют `sqlite+aiosqlite` и `fakeredis` в памяти):
```bash
docker compose exec web pytest -v
```


