# 4.6. Рендереры структур (array/graph/table_renderer.js)

**Зачем это читать:** рендереры — единственные исполнители низкоуровневых команд; их dispatch — фактический контракт протокола на стороне фронта.

**Что вы узнаете:** полный dispatch каждой команды с параметрами и дефолтами, особенности анимаций.

## 4.6.1 ArrayRenderer

Полный dispatch (`_handleSpecificCommand`):

| component | params | Действие |
|---|---|---|
| `create_elements` | `{array}` | построить элементы (id: `elem_N`) |
| `create_element` | `{index?, value, ...}` | вставить один элемент |
| `update_element` | `{element_id, value}` | обновить значение |
| `remove_element` | `{element_id}` | удалить с анимацией |
| `replace_elements` | `{...}` | **applySnapshot** — восстановление из снапшота |
| `highlight` | `{element_ids, color, style, duration=600}` | подсветка |
| `unhighlight` | `{element_ids}` | снять подсветку |
| `set_opacity` | `{element_ids, opacity}` | прозрачность |
| `swap_elements` | `{element1_id, element2_id, duration=500 (бэк) / 800 (фронт-дефолт)}` | обмен с анимацией |

Неизвестная команда → `throw Error('Unknown array component: ...')`.

Особенности:

- **FLIP-анимация** вставки/удаления: фиксируется текущая позиция, после пере-раскладки анимируется сдвиг (клон на `body`).
- **Поэтапное раскрытие** больших массивов с бюджетом ~3 секунды (`_pendingReveal`).
- Координаты от сервера посчитаны под `baseElementSize = 40`; фронт умножает на `settings.elementSize × localZoom`.

## 4.6.2 GraphRenderer

- **Canvas для рёбер**: один canvas на структуру, позиционируется по bbox узлов, размеры учитывают `devicePixelRatio`.
- **Защита от мигания**: `_lastCanvasLeft/Top/W/H` — перерисовка только при фактическом изменении габаритов.
- Dispatch: `create_graph`, `replace_graph`, `highlight_node`, `unhighlight_node`, `highlight_edge` (`{from, to, color, duration=500}`), `unhighlight_edge`, `set_node_label`.
- **Нет `update_node`** — а `Graph.set_node_value` его эмитит → см. баг №4.
- **Структурные изменения дерева идут через `replace_graph`** (полная перестройка): гранулярных `add_node`/`remove_node` на фронте нет — это свойство протокола, а не недоработка.
- Unknown-команда → только `console.warn` (см. баг №5).

## 4.6.3 TableRenderer

- Сетка: ячейки `cell_r_c`, шаг `40 + 5` (размер 40, отступ 5).
- Dispatch: `create_table` (`{rows, cols, cells}`), `update_cell` (`{r, c, value}`), `highlight_cell`/`row`/`col` + `unhighlight_*` (`{r?, c?, color, duration}`).
- **Fire-and-forget**: подсветки применяются без `await sleep` — ожидание создаёт task-границу → style recalc → соседняя подсветка прерывается («строка вползает по одной клетке»). Паузы — только через `wait()` в DSL (комментарий в коде).
- Unknown-команда → `throw Error`.

## Общие для всех

- Базовые настройки из `BaseRenderer`: `speedFactor=1.0`, `elementSize=40`, `spacing=10`, `table_spacing=5`, цвета по умолчанию (`comparing #9400D3`, `swapping #FF6B6B`, `sorted #4169E1`, `default #e0e0e0`), `showIndices=true`.
- Alt+wheel — локальный zoom структуры; в режиме вкладки `'all'` локальный zoom отключён.
