# Code Processor

Веб-сервис для удалённого выполнения пользовательского кода. Пользователь отправляет фрагмент кода через REST API, код запускается в изолированном Docker-контейнере, а результат сохраняется и становится доступен по отдельному эндпоинту.

## Архитектура

Система состоит из нескольких независимых сервисов, взаимодействующих через очередь сообщений:

```
Клиент
  │
  ▼
Backend (FastAPI)  ──► RabbitMQ ──► Consumer (code_processor)
  │                                        │
  │                                        ▼
  └──────────────────────────────► PostgreSQL (результаты)
                                           ▲
                                    Docker (code-runner)
```

### Компоненты

| Сервис | Описание |
|---|---|
| **backend** | FastAPI-приложение: регистрация/аутентификация, приём задач, выдача статусов и результатов |
| **consumer (code_processor)** | Воркер на pika: читает задачи из очереди RabbitMQ, запускает код в Docker, сохраняет результат в БД |
| **code-runner** | Отдельный Docker-образ на базе Ubuntu с установленными `gcc`, `clang`, `python3` — в нём выполняется пользовательский код |
| **broker** | RabbitMQ — очередь между бэкендом и воркером |
| **pg** | PostgreSQL — хранение пользователей, задач и результатов |
| **redis** | Redis — хранение сессий пользователей |
| **prometheus** | Сбор метрик с FastAPI-приложения |
| **grafana** | Визуализация метрик из Prometheus |

## Поддерживаемые языки

| Компилятор | Язык |
|---|---|
| `python` | Python 3 |
| `gcc` | C (компиляция через GCC) |
| `clang` | C (компиляция через Clang) |

## Быстрый старт

### Требования

- Docker и Docker Compose
- Make

### 1. Создать файлы конфигурации

Скопируйте примеры `.env` для каждого сервиса:

```bash
cp backend/.env.example backend/.env
cp code_processor/.env.example code_processor/.env
```

Также создайте `.env` в корне проекта для передачи переменных в `docker-compose.yaml`:

```dotenv
PG_NAME=app
PG_USER=user
PG_PASSWORD=password
```

### 2. Собрать и запустить

```bash
make launch_services
```

Команда последовательно:
1. Собирает образ `code-runner` (Ubuntu + gcc + clang + python3).
2. Собирает все Docker-образы через `docker compose build`.
3. Запускает все сервисы.

После запуска:
- API и Swagger UI: [http://localhost:8000/docs](http://localhost:8000/docs)
- RabbitMQ Management: [http://localhost:15672](http://localhost:15672) (guest / guest)
- Prometheus: [http://localhost:9090](http://localhost:9090)
- Grafana: [http://localhost:3000](http://localhost:3000)

### 3. Применить миграции БД

Миграции не применяются автоматически. Подключитесь к PostgreSQL и выполните:

```bash
docker exec -i pg psql -U user -d app < backend/migrations/V1_up.sql
```

### 4. Остановить сервисы

```bash
make stop_services
```

## Тестирование

В проекте два набора тестов.

### API-тесты (интеграционные)

Запускаются отдельным контейнером `app_test` поверх работающих сервисов:

```bash
make launch_with_api_tests
```

Тесты покрывают регистрацию, логин, создание задачи и получение результата.

### Unit-тесты воркера

```bash
make launch_worker_tests
```

Проверяют `CodeRunner`: создание файла с кодом, запуск кода (с моком Docker-команды), обработку ошибок компиляции и рантайма.

