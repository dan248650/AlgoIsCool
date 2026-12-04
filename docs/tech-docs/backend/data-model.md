# 3.1. Модель данных (data/*.py)

**Зачем это читать:** всем, кто добавляет алгоритмы, поля или работает с БД.

**Что вы узнаете:** модели Algorithm/Category/User/Role с точными типами колонок, `build_definition` и конвейер фикстур.

## db.py

Единственный объект: `db = SQLAlchemy()`. Вся конфигурация — в `config.py` (TODO(issue: TBD)).

## Algorithm (data/algorithm.py)

| Колонка | Тип | Примечание |
|---|---|---|
| `id` | `String(50)`, PK | slug: `bubble-sort` |
| `name` | `Text`, NOT NULL | |
| `category_id` | `String(50)`, FK `categories.id` | relationship `category_rel`, backref `algorithms` |
| `display_name` | `String(100)` | |
| `description_short` | `String(200)` | |
| `description_full` | `Text` | |
| `complexity` | `String(50)` | |
| `icon` | `String(10)` | |
| `order_index` | `Integer`, default 0 | |
| `default_input_data` | `JSON` | |
| `input_schema` | `JSON` | |
| `default_settings` | `JSON` | |
| `definition` | `JSON`, **NOT NULL** | сгенерированный low-level definition (кеш) |
| `definition_python` | `Text`, nullable | исходник DSL |
| `definition_mode` | `String(20)`, default `'python'` | `'python'` \| `'low_level'` |

## build_definition(...)

- Тонкая обёртка над `generate_low_level_from_python` (ленивый импорт, чтобы избежать циклических зависимостей).
- Принимает `default_input_data` и `default_settings`: они нужны интерпретатору **при исполнении**, но в definition **не запекаются** — правка фикстуры настроек меняет поведение без перекомпиляции.
- Результат всегда содержит **один шаг** «Выполнение алгоритма» с `initial_state: {}` (баг №1 закрыт: двухшаговые definition в старых выгрузках — наследие прежней версии компилятора).

## Category (data/category.py)

| Колонка | Тип |
|---|---|
| `id` | `String(50)`, PK |
| `name` | `String(100)`, NOT NULL |
| `display_name` | `String(100)`, NOT NULL |
| `icon` | `String(10)`, default `'algo'` |
| `order_index` | `Integer`, default 0 |

`init_categories()` создаёт 9 категорий (upsert по id, только если нет):

| id | display_name | order_index |
|---|---|---|
| `sorting` | Алгоритмы сортировки | 10 |
| `search` | Алгоритмы поиска | 20 |
| `graph` | Графовые алгоритмы | 30 |
| `linear` | Линейные алгоритмы | 40 |
| `tree` | Алгоритмы на деревьях | 50 |
| `string` | Строковые алгоритмы | 60 |
| `dynamics` | Динамическое программирование | 70 |
| `2d-dynamics` | Двумерная динамика | 80 |
| `tests` | Тесты | **200** |

## User (data/user.py)

- `id` `Integer` PK autoincrement; `surname`, `name`, `age`, `address`, `city_from` (nullable); `email` — unique; `hashed_password`; `modified_date` (default `datetime.now`); `active` (default True).
- `settings` — `MutableDict.as_mutable(JSON)`, default `DEFAULT_SETTINGS = {"background_image": {"file": "white.jpg", "opacity": 0.12}}`.
- `fs_uniquifier` — для flask-security.
- `serialize_rules` скрывают `hashed_password`, `fs_uniquifier`, `roles.users`.
- Событие `after_insert` назначает роль `'user'` через таблицу `user_role`.

## Role (data/role.py)

- `id` `Integer` PK autoincrement; `name` `String`, unique, NOT NULL.
- `users` — relationship через secondary `user_role`, `back_populates='roles'`; `RoleMixin`, `serialize_rules = ('-users.roles',)`.

## Конвейер фикстур (data/fixtures.py)

1. **`load_fixtures()`**: обходит `data/fixtures/**/*.yaml` по алфавиту; проверяет `REQUIRED_FIELDS` = {`id`, `name`, `category_id`, `default_input_data`, `input_schema`, `default_settings`, `definition_python`} — не хватает поля → `ValueError` с именем файла; дубликат `id` → `ValueError`. Молчаливой потери полей не бывает.
2. **`init_algorithms()`**: белый список `allowed` — 12 полей (без `definition_python` и `definition_mode`); лишнее поле в YAML → `ValueError` на старте. `definition` строится через `build_definition` и **перезаписывается в БД при каждом старте сервера** (upsert по `id`).
