# 8.1. Локальная среда и конфигурация

**Зачем это читать:** перед первым запуском, отладкой и любой правкой конфигурации.

**Что вы узнаете:** требования, полный конвейер `create_app`, все параметры `Config`, команды запуска, неочевидные детали dev-режима.

## Требования

- Python 3 (виртуальное окружение по вкусу); зависимости — `pip install -r requirements.txt`.
- Node/npm на dev-машине **не требуется**: фронтенд — ES-модули без сборки, `package.json` присутствует, но его роль не подтверждена (🚧 TODO(issue: TBD): сверить, dev-инструменты или заготовка).
- Запуск под Windows — `AlgoIsCool.bat`.

## Запуск

```bash
pip install -r requirements.txt
python server.py        # http://localhost:2109
```

`app.run(host='0.0.0.0', port=Config.PORT, debug=True, use_reloader=False)`.

- `use_reloader=False` поставлен намеренно: с релоадером `create_app` вызывался бы дважды, а с ним — весь конвейер фикстур.
- `debug=True` — только для разработки (см. 8.4).

## Конвейер create_app (server.py)

1. `Flask(static_folder='static', template_folder='templates')` + конфиг.
2. `app.json.sort_keys = False` — именно поэтому JSON-выгрузки сохраняют порядок полей, а не алфавит.
3. `db.init_app` → `db.create_all()` (без миграций).
4. `init_categories()` — 9 категорий.
5. `init_algorithms()` — компиляция и upsert фикстур (3.1).
6. Flask-Security (`register_blueprint=False` — эндпоинты свои): роли `admin`/`user`, при отсутствии админа создаётся `admin@algoiscool.ru` со сгенерированным паролем.
7. `register_blueprints` + `error_handlers.register_handlers`.
8. Context-processor инжектит `current_user` во все шаблоны.

**Важно в dev:** пароль админа печатается через `print` — только в консоль первого запуска. Потеряли терминал до копирования — пересоздайте `users.db`.

## Config (config.py)

| Параметр | Значение | Примечание |
|---|---|---|
| `SECRET_KEY` | env `SECRET_KEY` | dev-дефолт `algoiscool-dev-change-in-production` |
| `SECURITY_PASSWORD_SALT` | env | dev-дефолт `my-fixed-salt` |
| `SQLALCHEMY_DATABASE_URI` | `sqlite:///users.db` рядом с `config.py` | без миграций |
| `SECURITY_*_URL` | `/login`, `/logout`, `/register` | свои шаблоны `auth/*.html` |
| `SECURITY_REGISTERABLE` | True; письма отключены | |
| `SECURITY_CONFIRMABLE/RECOVERABLE/CHANGEABLE/TRACKABLE` | False | встроенные эндпоинты отключены |
| `PORT` | 2109 | |
| `MIME_TYPES` | dict расширение → MIME | в т.ч. `.avif`, шрифты |

## Логи

`logging.basicConfig(level=logging.INFO)` + сообщения конвейера (`Database initialized`, `Algorithms initialized/updated`) — в stdout/консоль. Файла логов нет.
