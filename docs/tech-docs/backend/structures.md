# 3.5. Структуры, окно и layout (structure.py, window.py, layout.py)

**Зачем это читать:** структуры — это слой, где DSL-вызовы превращаются в сырые команды и где живёт нормализация протокола (`highlight` с индексами → `highlight` с `element_ids`). Понимание этого слоя снимает половину вопросов «почему в потоке не то, что в definition».

**Что вы узнаете:** контракт базового класса, все методы Vector/Graph/Tree/Table, как считаются координаты и как устроены окно и layout.

*Source: `visualization/structure.py`, `visualization/window.py`, `visualization/layout.py` (проверено по коду).*

## Двойная роль `structure.py`

Классы структур работают на **двух этапах**:

1. **Компиляция** — класс-методы `build_data` (аргументы конструктора) и `parse_method` (аргументы метода-команды; имя проверяется по `COMMAND_METHODS`). Здесь же компилятор получает тип структуры по имени класса.
2. **Исполнение** — экземплярный `handle(component, params)`: меняет внутреннее состояние и возвращает список **сырых** команд (без индексов, с полем `structure`). Интерпретатор нумерует их и раскладывает снапшоты.

Слой сам **не ведёт счётчик команд** — это осознанное разделение ответственности (см. докстринг модуля).

## Базовый класс `Structure`

- Поля: `name` (даёт интерпретатор), `window`, `_colors` (индекс → цвет), `_styles` (индекс → dict).
- `attach_to/detach/is_visible` — привязка к окну.
- `_tag(cmd)` — проставляет `structure: name`.
- `_to_index(v)` — приводит int/целый float/строку к int, иначе `ValueError`.
- Абстрактные: `initial_command()`, `handle()`, `build_snapshot_dict()`.

## Vector

`COMMAND_METHODS`: `highlight, unhighlight, set_opacity, swap, set, append, pop, insert, remove, reverse`.

- **Координаты**: `x = i * (40 + 10)`, `y = 50`, `baseElementSize: 40` — ровно те значения, что видны в снапшотах из API. id элементов — `elem_N` по текущему индексу.
- `create_elements` отдаёт `params: {array: [...]}` — входной массив уже развёрнут.
- `highlight/unhighlight/set_opacity` нормализуют `indices` к списку и пишут команды с готовыми `element_ids` (в потоке у highlight добавляется `style: null`).
- `swap` — обменивает значения, цвета и стили; отдаёт `swap_elements {element1_id, element2_id, duration: 500}`.
- `append` — `create_element {id, value, x, y: 50}`; `pop` — `remove_element {id}`.
- `insert`/`remove`: **цвета и стили сдвигаются вместе с индексами** (вправо/влево), команда — `replace_elements` со встроенным снапшотом и анимацией `{type: 'insert', at: idx}` (у remove — без анимации).
- `reverse`: цвета зеркалятся (`n-1-i`), стили сбрасываются; тоже `replace_elements`.

## Graph

`COMMAND_METHODS`: `highlight_edge, unhighlight_edge, highlight_node, unhighlight_node, set_node_value, set_node_label`.

- Узлы хранятся без координат (только `id`, `label`); если id не задан — порядковый индекс. Не указан `directed` — граф неориентированный.
- **Ленивый layout**: `_layout_version < _version` → пересчёт через `compute_layout` (см. «Layout» ниже). Пока команд изменения топологии у Graph нет — `_bump_version` задел на будущее.
- `_edge_key(a, b)`: для неориентированного — отсортированная пара (это же используется для цветов рёбер).
- `neighbors(node_id)`: для ориентированного — только исходящие, для неориентированного — оба конца.
- `set_node_value` отдаёт команду `update_node {node_id, label, value}` (label по умолчанию — строка значения).

## Tree (наследник Graph)

`COMMAND_METHODS` — все графовые плюс `add_child, remove_leaf, highlight_path`.

- Узел несёт три сущности: `id` (уникальный), `label` (отображение), `value` (сравнения; если не задан — id). У bst-build это разные вещи: id и value совпадают, label — строка.
- **Поиск корня** (`_find_center`): узел с минимальным эксцентриситетом (BFS от каждого узла, O(V²) — осознанный компромисс).
- Рёбра нормализуются «родитель → ребёнок»; хранится карта `parent_of`.
- **`children_of(node)` сортируется по `(value, id)`** — поэтому в bst-build `children[0]` всегда меньший, `children[-1]` больший, и DSL-алгоритм работает без дополнительных проверок.
- `add_child(parent, value, label)`: id генерируется автоматически (счётчик по числовым id), дерево перестраивается; `remove_leaf` — симметрично удаляет.
- `highlight_path(a, b)` — путь через **LCA**: общий префикс путей от корня + развёрнутый хвост A + хвост B.
- Снапшот Tree — формат `create_graph` с координатами (см. `_get_definition` в коде): `nodes` с `x/y/value/color`, `edges` с цветом и подписью, `directed`.

## Table

`COMMAND_METHODS`: `set, highlight_cell, unhighlight_cell, highlight_row, unhighlight_row, highlight_col, unhighlight_col`.

Конструктор принимает: `{'rows': N, 'cols': M, 'default': X}` — пустая таблица; `{'matrix': [...]}`; сырой список списков; строковый литерал `"1,2;3,4"` (перевод строки эквивалентен `;`).

`create_table` отдаёт `{rows, cols, cells}`. Ячейки адресуются `(row, col)` с нормализацией `_to_rc`.

## Окно (`window.py`)

- `Window(id, title)`: `title` по умолчанию равен id; `structures` — список в порядке прикрепления (он же порядок отображения), `visible` — флаг.
- `add_structure` выставляет структуре окно; `show()/hide()` управляют видимостью; `is_visible()` — `visible` **и** есть хотя бы одна структура.
- `build_snapshot_dict()` отдаёт ровно то, что видно в снапшотах: `{id, title, visible, structureNames}`.

## Layout (`layout.py`)

Модуль изолирован от структур и интерпретатора — единственная точка входа `compute_layout(...)`.

- **`compute_layout(nodes, edges, directed, layout_name, scale, prev_layout)`** — igraph. По умолчанию `kamada_kawai`, `scale = 100`. id маппятся на индексы `0..n-1` и обратно; рёбра с неизвестными концами отбрасываются. Спецслучай: `layout_name == "planar"` использует `layout_planar` только если граф планарен, иначе — обычный layout.
- **`compute_tree_layout(nodes, edges, root_id, scale, prev_layout)`** — иерархическая раскладка (упрощённый Reingold-Tilford) с warm start через `prev_layout` — перестроенное дерево не «прыгает», если узлы уже стояли близко.

Координаты умножаются на `scale` и попадают в снапшоты как есть; фронт умножает их на свои множители (см. 4.4).

## Типичные ошибки

| Симптом | Причина |
|---|---|
| `Unknown structure type: X` | type_name не входит в `STRUCTURE_REGISTRY` |
| `Vector: unknown method X` | DSL-метод не входит в `COMMAND_METHODS` |
| цвета «поехали» после insert/remove | это норма: цвета сдвигаются вместе с индексами — алгоритм должен учитывать это |
| дерево прыгает после add_child | нет warm start: layout пересчитывается, `prev_layout` передавать, если нужно плавно |
