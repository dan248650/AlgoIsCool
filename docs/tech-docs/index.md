# 1.1. Что такое AlgoIsCool

**Зачем это читать:** чтобы понять, что за продукт, из каких частей он состоит и какой главный принцип в нём заложен. Отсюда начинается любая «дорожка чтения».

**Что вы узнаете:** назначение проекта, ключевую архитектурную идею, состав подсистем, глоссарий терминов.

## Назначение

AlgoIsCool — веб-приложение для интерактивной визуализации алгоритмов. Пользователь выбирает алгоритм в каталоге, задаёт входные данные (форма строится по `input_schema`) и смотрит пошаговую анимацию: подсветки, обмены, добавления элементов — по своим `settings` (скорость, цвета, масштаб).

## Ключевая идея

**Один источник правды — Python-код алгоритма (`definition_python`).** Из него компилируется низкоуровневое описание (low-level definition), которое исполняет интерпретатор и которое по шагам проигрывает фронтенд. Автор пишет обычный питон-подобный код (`v.highlight([j, j + 1], "orange")`), всё остальное — производные.

## Пайплайн (кратко; подробно — в 2.1)

1. Автор описывает алгоритм в `definition_python` (сейчас — fixtures в `data/fixtures/*.yaml`, 33 алгоритма).
2. `visualization/python_to_low.py` компилирует DSL в **low-level definition** — JSON вида `{initial_state, steps: [{name, commands: [...]}]}`. Он кешируется в БД (поле `definition` в выгрузке алгоритма) и считается один раз.
3. При запуске визуализации `visualization/base_interpreter.py` исполняет definition над `input_data` с учётом `settings` и выдаёт **commands** (плоский поток) и **snapshots** (глобальные состояния).
4. `POST /algo/api/visualize` (`routes/algo_bp.py`) возвращает `{commands, snapshots}`.
5. На фронте `static/js/player.js` идёт по командам, `static/js/scene_renderer.js` применяет снапшоты и раскладывает структуры по окнам, рендереры (`array_renderer.js`, `graph_renderer.js`, `table_renderer.js`) рисуют DOM.

## Состав проекта

- **Каталог алгоритмов** — 33 фикстуры: сортировки, строки (KMP, Z-функция, Manacher…), графы (BFS, DFS, flood-fill, count-islands…), деревья (bst-build, bst-search, tree-bfs), ДП (kadane, knapsack, LCS, edit-distance…), массивы (prefix-sums, trapping-rain-water…).
- **Категории** — `category.py` (`sorting`, `string`, `tree`, …), у алгоритма `category_id` и `order_index` для сортировки в каталоге.
- **Пользователи и роли** — `user.py`, `role.py`, `associations.py`; формы `forms/user.py`, маршруты `routes/login_page.py`, `register_page.py`, `users_bp.py`, админка `routes/admin_bp.py` (+ `templates/admin/algorithm_form.html`).
- **Пользовательская документация** — собирается из YAML: `data/documentation/{vector,graph,table,tree,dsl}.yaml` → `documentation/{sections,structures,dsl_section,md_render,start_section}.py` → `routes/docs_bp.py` → шаблоны `templates/docs/`.
- **Скрипты фикстур** — `scripts/dump_fixtures.py`, `check_fixtures.py` (выгрузка/проверка YAML).

## Глоссарий

| Термин | Что это | Где живёт |
|---|---|---|
| **DSL** | Python-подобный код, который пишет автор алгоритма | `definition_python` в fixtures/БД |
| **Low-level definition** | Скомпилированный JSON: `{initial_state, steps: [{commands}]}` | поле `definition` алгоритма |
| **Компонент команды** | Атомарная операция протокола: `{component, params, structure?}` — `highlight`, `swap`, `for_each`, `wait`… | definition и command stream |
| **Command stream** | Плоский список команд, который проигрывает фронтенд (ответ POST /visualize) | `static/js/player.js` |
| **Снапшот** | Полное состояние визуализации после команды: `{commandIndex, windows, structures}` | `snapshots` из API |
| **Структура** | Визуализируемый объект: `Vector`, `Graph`, `Tree`, `Table` | `visualization/structure.py`, `static/js/*_renderer.js` |
| **Окно** | Контейнер структур на сцене (`Window("main")`); вкладки «all» и по окнам | `visualization/window.py`, `window_renderer.js` |
| **Рендерер** | Класс на фронте, который рисует структуру своего типа и исполняет её команды | `RENDERER_BY_TYPE` в `scene_renderer.js` |
| **Интерпретатор** | Исполняет definition над input_data, выдаёт commands + snapshots | `visualization/base_interpreter.py` |
| **Компилятор** | Переводит DSL-строки в AST → steps/commands | `visualization/python_to_low.py` |
| **input_data** | Входные данные конкретного запуска (попадают в state интерпретатора) | форма → API |
| **input_schema** | Описание полей ввода: типы, constraints, зависимости полей | поле алгоритма |
| **settings** | Настройки запуска: `speed_factor`, `colors`, размер элемента | `default_settings` |

## Скриншот/гифка интерфейса

> 🚧 TODO(issue: TBD) — приложить скриншот страницы `/algo/visualize/<id>` и каталога.
