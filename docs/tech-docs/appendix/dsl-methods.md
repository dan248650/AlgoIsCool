# Приложение B. Справочник методов DSL

**Зачем это читать:** автор алгоритма пишет только это; таблица — связка «вызов в DSL → low-level → структура».

**Что вы узнаете:** все доступные классы и методы с сигнатурами. Всё подтверждено кодом `structure.py` и компилятором.

## Window

| Метод | Сигнатура | Что делает | Low-level |
|---|---|---|---|
| конструктор | `Window(title)` | создаёт окно (title по умолчанию — имя) | `create_window` |
| `attach` | `w.attach(structure)` | прикрепить структуру (только простое имя-аргумент) | `add_structure_to_window` |
| `show` | `w.show()` | показать окно | `show_window` |
| `hide` | `w.hide()` | скрыть окно | `hide_window` |

Менять атрибуты окна напрямую (`w.title = ...`) запрещено компилятором.

## Vector

| Метод | Сигнатура | Пример | Low-level |
|---|---|---|---|
| конструктор | `Vector(data)` | `Vector(input_array)`, `Vector([])` | `create_structure` |
| `highlight` | `(indices, color, style?)` | `v.highlight([j, j + 1], "orange")` | `highlight` |
| `unhighlight` | `(indices)` | `v.unhighlight([j, j + 1])` | `unhighlight` |
| `set_opacity` | `(indices, opacity)` | — | `set_opacity` |
| `swap` | `(i, j)` | `v.swap(j, j + 1)` | `swap` → `swap_elements` |
| `set` | `(index, value)` | `pi.set(i, j)` | `set` |
| `append` | `(value)` | `pi.append(0)` | `append` |
| `pop` | `()` | — | `pop` → `remove_element` |
| `insert` | `(index, value)` | — | `insert` → `replace_elements` |
| `remove` | `(index)` | — | `remove` → `replace_elements` |
| `reverse` | `()` | — | `reverse` → `replace_elements` |

Методы-выражения (не команды, считаются на бэке и подставляются в шаблоны): обращение по индексу `v[i]`, `len(input_array)`. `value_at(index)` — как в KMP-фикстуре.

При `insert`/`remove` цвета и стили сдвигаются вместе с индексами; при `reverse` цвета зеркалятся, стили сбрасываются — учитывайте это в алгоритмах с подсветками.

## Graph

| Метод | Сигнатура | Что делает | Low-level |
|---|---|---|---|
| конструктор | `Graph(nodes, edges, directed?)` | `nodes: [{id, label}]`, `edges: [{from, to}]` | `create_structure` (type: graph) |
| `highlight_node` / `unhighlight_node` | `(node_id, color)` / `(node_id)` | подсветка узла | `highlight_node` / `unhighlight_node` |
| `highlight_edge` / `unhighlight_edge` | `(a, b, color?)` / `(a, b)` | подсветка ребра | `highlight_edge` / `unhighlight_edge` |
| `set_node_value` | `(node_id, value, label?)` | смена значения (label по умолчанию — строка значения) | `update_node` |
| `set_node_label` | `(node_id, label)` | смена подписи | `set_node_label` |

Выражения: `neighbors(node_id)` (соседи; для ориентированного — только исходящие).

## Tree

| Метод | Сигнатура | Что делает | Low-level |
|---|---|---|---|
| конструктор | `Tree(nodes=[{id, label, value?}], edges, root_id, layout)` | как в bst-build | `create_structure` (type: tree) |
| все методы Graph | — | наследуются | — |
| `add_child` | `(parent_id, value, label?)` | добавить ребёнка; id генерируется, дерево перестраивается | `add_child` |
| `remove_leaf` | `(node_id)` | удалить лист | `remove_leaf` |
| `highlight_path` | `(from_id, to_id, color?)` | подсветить путь через LCA | `highlight_path` |

Выражения: `value_of(node_id)`, `children_of(node_id)` — **сортируются по значению** (меньший первым), `parent_of(node_id)`. Именно это позволяет bst-build ходить по `children[0]`/`children[-1]`.

## Table

| Метод | Сигнатура | Что делает | Low-level |
|---|---|---|---|
| конструктор | `Table(matrix)`, `Table(rows, cols, default)`, `Table("1,2;3,4")` | четыре формы создания | `create_structure` (type: table) |
| `set` | `(row, col, value)` | присвоить ячейке | `set` |
| `highlight_cell` / `unhighlight_cell` | `(row, col, color?)` | ячейка | `highlight_cell` / `unhighlight_cell` |
| `highlight_row` / `unhighlight_row` | `(row, color?)` | строка | `highlight_row` / `unhighlight_row` |
| `highlight_col` / `unhighlight_col` | `(col, color?)` | столбец | `highlight_col` / `unhighlight_col` |

## Глобальные функции

| Функция | Сигнатура | Что делает |
|---|---|---|
| `wait` | `wait(ms?)` | пауза; без аргумента — 300 мс |
| встроенные в выражениях | `str, int, abs, len, range, min, max, max_or, min_or` | считаются интерпретатором |

Пользовательские функции объявляются обычным `def` (только позиционные параметры); вызов — `f(x)` или `y = f(x)`. Рекурсия ограничена глубиной 500.
