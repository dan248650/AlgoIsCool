# Приложение A. Справочник low-level команд

**Зачем это читать:** единая таблица всех команд протокола — для бэка и фронта.

**Что вы узнаете:** компонент → структура → параметры → пример → действие.

Все строки подтверждены кодом структур (`structure.py`) и реальными definition/потоками. Синтаксис полей: в **definition** значения могут быть строками-шаблонами `{{...}}` или `{"$expr": ...}`; в **command stream** всё вычислено и сгруппировано в `params`.

## Компоненты верхнего уровня

| component | Поля | Что делает |
|---|---|---|
| `create_window` | `window_id` (в потоке переименовывается в `window`), `title` | создать окно |
| `create_structure` | `name`, `type`, `data` (литерал или `{"$expr": ...}`) | создать структуру |
| `add_structure_to_window` | `window`, `structure` | прикрепить структуру; окно становится видимым |
| `show_window` / `hide_window` | `window` | показать/скрыть окно (DSL: `w.show()` / `w.hide()`) |
| `set_variable` | `variable`, `value` | вычислить и присвоить (в поток — уже вычисленное значение) |
| `set_index` | `target`, `index`, `value` | присвоить по индексу |
| `set_attr` | `target`, `attr`, `value` | присвоить атрибуту dict/объекта |
| `multi_assign` | `targets: [{target, kind, index/name/attr}]`, `values` | параллельное присваивание |
| `for_each` | `variable`, `items`, `commands` | цикл; в поток попадает развёрнутое тело |
| `while_loop` | `condition`, `commands` | цикл с переоценкой условия |
| `condition` | `condition`, `then`, `else` | **не доходит до фронта**: вместо него маркер + выполненная ветка |
| `condition_true` / `condition_false` | `condition`, `result` | маркер (без снапшота) |
| `break_loop` / `continue_loop` | — | управление циклами |
| `wait` | `duration` (мс; компилятор по умолчанию 300) | пауза |
| `define_function` | `name`, `params`, `body` | регистрация функции |
| `return` | `value` | возврат из функции |
| `call_function_discard` / `call_function_assign` | `function`, `args` (`target` — для assign) | вызов функции |

## Команды структурам

### Vector

| component | params (definition) | В command stream | Что делает |
|---|---|---|---|
| `highlight` | `indices` (число/список/шаблон), `color` (+ `style`) | `element_ids: [...]`, `color`, `style: null` | подсветить |
| `unhighlight` | `indices` | `element_ids` | снять подсветку |
| `set_opacity` | `indices`, `opacity` | те же | прозрачность |
| `swap` | `i`, `j` | `swap_elements {element1_id, element2_id, duration: 500}` | обмен с анимацией |
| `set` | `index`, `value` | обновление элемента | присвоить значение |
| `append` | `value` | `create_element {id, value, x, y}` | добавить в конец |
| `pop` | — | `remove_element {id}` | убрать последний |
| `insert` | `index`, `value` | `replace_elements` (+ `animation: {type: 'insert', at}`) | вставка; цвета сдвигаются |
| `remove` | `index` | `replace_elements` | удаление; цвета сдвигаются |
| `reverse` | — | `replace_elements` | разворот; цвета зеркалятся, стили сбрасываются |

### Graph / Tree

| component | params | Что делает |
|---|---|---|
| `create_graph` | узлы/рёбра/`directed` (из `initial_command`) | создание (дерево — тот же компонент) |
| `highlight_node` / `unhighlight_node` | `node_id` (+ `color`, `style`) | подсветка узла |
| `highlight_edge` / `unhighlight_edge` | `from`, `to` (для неориентированного — ключ отсортирован) | подсветка ребра |
| `set_node_value` | `node_id`, `value`, `label` | в потоке — `update_node {node_id, label, value}` |
| `set_node_label` | `node_id`, `label` | смена подписи |
| `add_child` *(только Tree)* | `parent_id`, `value`, `label` | добавление ребёнка (id генерируется) |
| `remove_leaf` *(только Tree)* | `node_id` | удаление листа |
| `highlight_path` *(только Tree)* | `from_id`, `to_id`, `color` | подсветка пути через LCA |

### Table

| component | params | Что делает |
|---|---|---|
| `create_table` | `rows`, `cols`, `cells` | создание |
| `set` | `row`, `col`, `value` | присвоить ячейке |
| `highlight_cell` / `unhighlight_cell` | `row`, `col` (+ `color`) | подсветка ячейки |
| `highlight_row` / `unhighlight_row` | `row` (+ `color`) | подсветка строки |
| `highlight_col` / `unhighlight_col` | `col` (+ `color`) | подсветка столбца |
