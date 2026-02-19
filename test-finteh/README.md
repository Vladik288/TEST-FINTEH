# Справочник организаций — REST API

REST API приложение для справочника организаций, зданий и деятельностей.

## Стек

- **FastAPI** — веб-фреймворк
- **SQLAlchemy 2.0** (async) — ORM
- **Alembic** — миграции БД
- **PostgreSQL** — база данных
- **Pydantic v2** — валидация данных
- **Docker Compose** — контейнеризация

## Запуск

```bash
docker compose up --build -d
```

Приложение будет доступно по адресу: http://localhost:8000

При первом запуске автоматически:
1. Применяются миграции (`alembic upgrade head`)
2. Загружаются тестовые данные (`seed.py`)

## API документация

- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

## Аутентификация

Все запросы требуют заголовок `X-API-Key`.

Тестовый ключ: `test-api-key`

```bash
curl -H "X-API-Key: test-api-key" http://localhost:8000/api/buildings
```

## Эндпоинты

### Организации

| Метод | URL | Описание |
|-------|-----|----------|
| GET | `/api/organizations/{id}` | Информация об организации по ID |
| GET | `/api/organizations/search/by-name?name=...` | Поиск по названию |
| GET | `/api/organizations/search/by-building/{building_id}` | Организации в здании |
| GET | `/api/organizations/search/by-activity/{activity_id}` | По деятельности (рекурсивно) |
| GET | `/api/organizations/search/in-radius?lat=&lng=&radius_km=` | В радиусе от точки |
| GET | `/api/organizations/search/in-area?lat1=&lng1=&lat2=&lng2=` | В прямоугольной области |

### Здания

| Метод | URL | Описание |
|-------|-----|----------|
| GET | `/api/buildings` | Список всех зданий |
| GET | `/api/buildings/{id}` | Здание по ID |

### Деятельности

| Метод | URL | Описание |
|-------|-----|----------|
| GET | `/api/activities` | Дерево деятельностей |

## Примеры запросов

```bash
# Все здания
curl -H "X-API-Key: test-api-key" http://localhost:8000/api/buildings

# Организация по ID
curl -H "X-API-Key: test-api-key" http://localhost:8000/api/organizations/1

# Поиск по названию
curl -H "X-API-Key: test-api-key" "http://localhost:8000/api/organizations/search/by-name?name=Молоч"

# Организации по деятельности "Еда" (id=1, рекурсивно)
curl -H "X-API-Key: test-api-key" http://localhost:8000/api/organizations/search/by-activity/1

# Организации в радиусе 5 км от центра Москвы
curl -H "X-API-Key: test-api-key" "http://localhost:8000/api/organizations/search/in-radius?lat=55.7558&lng=37.6173&radius_km=5"

# Организации в прямоугольной области
curl -H "X-API-Key: test-api-key" "http://localhost:8000/api/organizations/search/in-area?lat1=55.75&lng1=37.59&lat2=55.77&lng2=37.62"

# Дерево деятельностей
curl -H "X-API-Key: test-api-key" http://localhost:8000/api/activities
```

## Остановка

```bash
docker compose down
```

С удалением данных:

```bash
docker compose down -v
```
