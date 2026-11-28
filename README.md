# Alert Assistant

Experimental AI agent for first-pass triage of security alerts from Grafana.

> Pet project / prototype. Not production-ready. The demo uses synthetic history data.

```
Grafana webhook
      │
      ▼
  FastAPI /webhook
      │
      ├── pre-filter (critical SSH, missing data) ──► verdict
      │
      └── agent loop (gray zone)
             │
             ├── LLM decides to call get_alert_history
             ├── tool returns prior firings and outcomes
             ├── evidence is attached by code, not by the model
             └── critic reviews likely_false_positive drafts
                    ├── approved ──► likely_false_positive
                    └── rejected / failed ──► needs_investigation
      │
      ▼
  JSON response + optional Telegram message
```

## Why

Security analysts spend a lot of time on repetitive first-pass triage.
This project explores a conservative human-in-the-loop setup:

- obvious cases are closed by rules, without an LLM call;
- the agent only investigates the gray zone;
- every claim is backed by tool evidence;
- a separate critic gate must approve any `likely_false_positive`;
- any failure falls back to `needs_investigation`.

## Demo scenarios

| Scenario | Expected result |
|---|---|
| `payload_ssh.json` | rule hit, LLM not called, ~10 ms |
| `payload_suspicious.json` | agent checks history; insufficient context → `needs_investigation` |
| `payload_test_notification.json` | test alert + 6/6 analyst-confirmed FP → `likely_false_positive`, critic approves |
| `payload_malware.json` | weak history → `needs_investigation` |
| repeated alert | `{}` and no duplicate Telegram message |

## Quick start

Requires Python 3.11+.

```bash
python -m venv .venv
source .venv/bin/activate        # fish: source .venv/bin/activate.fish
pip install -r requirements.txt
cp .env.example .env
```

Set `OPENAI_API_KEY` in `.env`. For a no-network run, keep `USE_MOCK=1`.

```bash
uvicorn app.main:app --port 8000
```

Swagger: `http://localhost:8000/docs`

### Demo requests

```bash
curl -s -X POST localhost:8000/webhook -H 'Content-Type: application/json' \
  --data @payloads/payload_ssh.json

curl -s -X POST localhost:8000/webhook -H 'Content-Type: application/json' \
  --data @payloads/payload_suspicious.json

curl -s -X POST localhost:8000/webhook -H 'Content-Type: application/json' \
  --data @payloads/payload_test_notification.json

curl -s -X POST localhost:8000/webhook -H 'Content-Type: application/json' \
  --data @payloads/payload_malware.json

# duplicate: should return {} and send no new message
curl -s -X POST localhost:8000/webhook -H 'Content-Type: application/json' \
  --data @payloads/payload_test_notification.json
```

## Telegram (optional)

Set in `.env`:

```
NOTIFY_ENABLED=1
TELEGRAM_BOT_TOKEN=...
TELEGRAM_CHAT_ID=...
```

If `api.telegram.org` is blocked, set a local proxy:

```
TELEGRAM_PROXY=http://127.0.0.1:9697
```

Check the bot:

```bash
python -m app.notify
```

Notification failures are logged and never break the webhook.

## Project layout

```
app/
  main.py          FastAPI endpoint, idempotency order
  adapters.py      Grafana payload → EnrichedAlert
  models.py        Pydantic contracts
  verdict.py       pre-filter + agent + critic
  llm.py           tool-calling loop, parsing, fallback
  critic.py        fail-closed review of false-positive drafts
  tools.py         whitelisted read-only tools
  storage/local.py JSON history store
  notify.py        optional Telegram output
  ports.py         storage interfaces
data/
  alert_history.json
payloads/          synthetic demo payloads
system_prompt.txt
critic_prompt.txt
tests/
```

## Tests

```bash
pytest -q
```

Tests are offline: LLM calls are mocked and Telegram is disabled.

## Limitations

- history is a JSON fixture, not a real database;
- idempotency is in-memory and single-process;
- the webhook has no authentication;
- no evaluation on real analyst-labeled data yet;
- Telegram is a temporary demo channel;
- the tool set is intentionally tiny.

## Roadmap

- [ ] golden set and offline evaluation;
- [ ] Redis for idempotency and caching;
- [ ] real asset/CMDB and SIEM log tools;
- [ ] vulnerability context via OSV/SBOM;
- [ ] analyst feedback loop;
- [ ] low-risk actions with approvals (tickets, labels);
- [ ] second domain profile (DevOps/cloud).

## License

MIT. See [LICENSE](LICENSE).

Russian version: [README.ru.md](README.ru.md).
