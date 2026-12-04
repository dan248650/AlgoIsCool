# 1.2. Быстрый старт для разработчика

**Зачем это читать:** перед первым запуском и перед тем, как лезть в код.

**Что вы узнаете:** структуру каталогов с однострочными описаниями, точки входа, «Hello, world».

## Структура каталогов

```
|-- server.py                  # входная точка: запуск Flask-приложения
|-- config.py                  # конфигурация: секреты, БД, порт 2109 (см. 8.1)
|-- requirements.txt           # Python-зависимости
|-- package.json               # (TODO: для чего — dev-инструменты? сборка?)
|-- AlgoIsCool.bat             # запуск под Windows
|-- users.db                   # SQLite (dev)
|-- data/
|   |-- algorithm.py           # модель Algorithm (см. 3.1)
|   |-- category.py            # модель Category
|   |-- user.py, role.py, associations.py   # пользователи и роли
|   |-- db.py                  # соединение с БД / инициализация
|   |-- fixtures.py            # загрузка фикстур в БД
|   |-- fixtures/              # 33 алгоритма в YAML (источник правды по DSL)
|   |-- documentation/         # YAML для пользовательской документации
|-- documentation/             # генератор пользовательской документации (YAML -> HTML)
|-- routes/                    # Flask-блюпринты: algo_bp (каталог+API), api_bp, docs_bp,
|                              # admin_bp, users_bp, login/register, static_bp
|-- forms/                     # WTForms: algorithm.py, user.py
|-- visualization/             # СЕРДЦЕ: python_to_low.py (компилятор),
|                              # base_interpreter.py (интерпретатор),
|                              # structure.py (Vector/Graph/Table), window.py, layout.py
|-- static/js/                 # фронт: player.js, scene_renderer.js, window_renderer.js,
|                              # array_renderer.js, graph_renderer.js, table_renderer.js,
|                              # input_form_handler.js, animation.js, CanvasSquares.js
|-- static/styles/             # CSS по зонам: core, home, algorithm, admin, auth, docs
|-- templates/                 # Jinja: visualize_algo.html, catalog.html, docs/, admin/…
|-- utils/                     # auth, error_handlers, slugify, generation_password
|-- scripts/                   # dump_fixtures.py, check_fixtures.py
|-- docs/                      # проекты/заметки (DSL.md, idea.odt, plans.txt)
```

## Запуск

```bash
pip install -r requirements.txt
python server.py        # http://localhost:2109
```

- Инициализация БД автоматическая: `db.create_all()` + категории + фикстуры при каждом старте (8.1). Миграций нет.
- Node/npm на dev-машине не нужен (фронт — ES-модули без сборки; роль `package.json` — 🚧 TODO(issue: TBD)).
- Под Windows — `AlgoIsCool.bat`.
- Пароль админа печатается в консоль при первом запуске — скопируйте его сразу (8.1).

## «Hello, world» разработчика

Открыть `/algo/catalog` — каталог алгоритмов, затем `/algo/visualize/bubble-sort` — первый запуск визуализации.

- Как добавить свой алгоритм: чек-лист [6.1](../extend/checklists.md#61-добавить-алгоритм).
- Исходник примера: `data/fixtures/bubble-sort.yaml`, поле `definition_python`.

## Полезно знать сразу

- **Definition «перекомпилируется сам»**: отдельного действия не требуется — при каждом старте сервера фикстуры загружаются upsert'ом и `definition` пересобирается из `definition_python` (3.1). Править definition в БД вручную бессмысленно.
- **Поток и снапшоты считаются на каждый запуск** — definition нет.
- Пользовательская документация в приложении собирается из YAML `data/documentation/` — не путать с этой (технической) документацией.
