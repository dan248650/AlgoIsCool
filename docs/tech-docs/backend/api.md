# 3.8. REST API (routes/algo_bp.py)

**Зачем это читать:** чтобы интегрировать фронт с бэком, писать curl-запросы и понимать, что куда падает.

**Что вы узнаете:** все шесть маршрутов blueprint'а `algo_bp` (prefix `/algo`), тела и ответы, коды ошибок.

## Сводка маршрутов

| Маршрут | Тип | Назначение |
|---|---|---|
| `/algo/catalog` | страница | каталог алгоритмов по категориям |
| `/algo/visualize/<algorithm_id>` | страница | страница визуализации |
| `/algo/api/algorithms` | GET, JSON | список всех алгоритмов |
| `/algo/api/algorithm/<algorithm_id>` | GET, JSON | полная карточка алгоритма |
| `/algo/api/algorithm/<algorithm_id>/next` | GET, JSON | следующий алгоритм по глобальному порядку |
| `/algo/api/visualize` | POST, JSON | исполнение definition → commands + snapshots |

## Каталог: `/algo/catalog`

1. Категории сортируются по `Category.order_index`, из них собирается словарь `result`.
2. Алгоритмы outerjoin'ятся с категориями и сортируются по `coalesce(Category.order_index, 0), coalesce(Algorithm.order_index, 0)`.
3. Алгоритм добавляется в категорию только если `cat_id in result` — см. баг №3 в limits/bugs.md (битая категория = молчаливое исчезновение).

## Страница `/algo/visualize/<algorithm_id>`

- `get_or_404(algorithm_id)`.
- В шаблон уходят `algorithm`, `input_data` (JSON-строка из `default_input_data`, при пустом — `{"input_array": []}`) и `algorithm_id`.

## GET `/algo/api/algorithms`

```json
[{
  "id": "bubble-sort", "name": "...", "display_name": "...",
  "category_id": "sorting", "input_schema": {...},
  "definition_python": "w = Window(\"main\")..."
}]
```

⚠️ Отдаёт `definition_python` без авторизации — см. баг №7.

## GET `/algo/api/algorithm/<algorithm_id>`

Полная карточка: все поля модели + `definition` (low-level JSON) + `definition_python` + `default_input_data`/`default_settings`.

## GET `/algo/api/algorithm/<algorithm_id>/next`

- Глобальный порядок: `coalesce(Category.order_index,0)` → `coalesce(Algorithm.order_index,0)`.
- Ищется первый алгоритм **строго больше** текущего (`>` по обоим ключам). Нет большего — отдаётся первый в глобальном порядке (намеренное зацикливание каталога).
- Если алгоритмов нет вообще — `404 {"error": "No next algorithm"}` (на практике недостижимо, см. баг №6).
- ⚠️ На функции висят **два одинаковых декоратора** `@algo_bp.route(...)` — см. баг №6.

## POST `/algo/api/visualize`

**Запрос:**
```json
{ "algorithm_id": "bubble-sort", "input_data": {...}, "settings": {...} }
```

**Логика:**
1. `get_or_404(algorithm_id)`.
2. `definition` пуст → `400 {"error": "Algorithm definition not generated"}`.
3. `BaseInterpreter().execute_algorithm(definition, input_data, settings)`.

**Ответ:** `{ "commands": [...], "snapshots": [...] }` — полный поток команд и снапшоты (см. 3.6, 3.7).

**Ошибки:**

| Код | Когда | Формат |
|---|---|---|
| 404 | алгоритм не найден (`get_or_404`) | HTML-страница ошибки, **не JSON** |
| 400 | `definition` пуст | `{"error": "Algorithm definition not generated"}` |
| 400 | любое исключение интерпретатора | `{"error": "<строка исключения>"}` — нестабильный текст, см. баг №8 |

**curl:**
```bash
curl -X POST http://localhost:5000/algo/api/visualize \
  -H "Content-Type: application/json" \
  -d '{"algorithm_id": "bubble-sort",
       "input_data": {"input_array": [64, 34, 25, 12]},
       "settings": {"speed_factor": 1.0}}'
```

## Замечания по дизайну

- Компиляция в `/api/visualize` **не выполняется** — definition уже в БД; интерпретатор только исполняет. Несовместимая правка компилятора требует перезапуска сервера (upsert пересоберёт definition из фикстур) — и то только для алгоритмов из YAML, не из админки.
- `settings` проходят насквозь: `colors.*` резолвятся в `_apply_settings` интерпретатора, `speed_factor` используется только фронтом.

## Подтверждения из шаблонов

- `catalog.html` рендерит категории циклом `{% for cat_key, category in categories.items() %}` и скрывает пустые (`{% if category.algorithms %}`); карточки алгоритмов — кнопки с `{{ algo.name }}`. Это подтверждает и зеркалит баг №3: алгоритмы без категории не попадают в `result`, а значит и в шаблон.
- `home.html` читает `current_user.get_settings()['background_image']['opacity']` с фолбэком 0.12 для гостя — настройки пользователя подставляются сервером прямо в страницу (см. 4.7, контур 2).
- Кнопки «Личный кабинет» / «Выйти» — только для авторизованных; «Пользователи» — только при `current_user.is_admin()` (админская навигация на главной).
