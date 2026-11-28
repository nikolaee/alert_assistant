# Alert Triage Agent (demo)

Прототип ИИ-агента для первичного триажа ИБ-алертов из Grafana.

```
Grafana → POST /webhook → pre-filter → агент (история алертов) → критик → JSON
```

Очевидное закрывается правилом. Для «серой зоны» агент сам решает сходить
в историю, собирает evidence, а критик проверяет, достаточно ли данных,
чтобы закрыть алерт как false positive. Финальное решение принимает человек.

## Что показывает демо

| Сценарий | Ожидаемый результат |
|---|---|
| critical SSH | правило, LLM не вызывается, ~10 мс |
| SuspiciousLogin | агент смотрит историю; при нехватке данных — `needs_investigation` |
| TestAlert (`environment: test`) | история 6/6 FP + test → `likely_false_positive`, критик одобряет |
| MalwareDetected | слабая история → `needs_investigation` |
| повторный алерт | `{}`, без повторной обработки |

## Запуск

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

Заполнить в `.env`:

```
OPENAI_API_KEY=...
```

Запуск сервиса:

```bash
uvicorn app.main:app --port 8000
```

Swagger: `http://localhost:8000/docs`

## Демо-запросы

```bash
# 1. правило
curl -s -X POST localhost:8000/webhook -H 'Content-Type: application/json' \
  --data @payloads/payload_ssh.json

# 2. агент: история есть, но данных мало -> эскалация
curl -s -X POST localhost:8000/webhook -H 'Content-Type: application/json' \
  --data @payloads/payload_suspicious.json

# 3. агент + критик: тестовый алерт, история 6/6 FP -> false positive
curl -s -X POST localhost:8000/webhook -H 'Content-Type: application/json' \
  --data @payloads/payload_test_notification.json

# 4. слабая история -> эскалация
curl -s -X POST localhost:8000/webhook -H 'Content-Type: application/json' \
  --data @payloads/payload_malware.json

# 5. дубликат: {} и без повторной обработки
curl -s -X POST localhost:8000/webhook -H 'Content-Type: application/json' \
  --data @payloads/payload_test_notification.json
```

## Ограничения прототипа

- история алертов — JSON-фикстура, не реальная БД;
- идемпотентность in-memory, один процесс;
- на вебхуке нет auth;
- нет eval на реальной разметке;
- вывод — только JSON-ответ `/webhook`.

`.env` в git не коммитится. Секреты — только локально.
