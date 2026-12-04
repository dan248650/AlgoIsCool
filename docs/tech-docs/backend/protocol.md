# 3.6. Протокол low-level команд (definition)

**Зачем это читать:** протокол — контракт между бэкендом и фронтендом; без него не понять ни интерпретатор, ни рендереры.

**Что вы узнаете:** формат definition, все компоненты с полями и примерами, соглашения об именах.

## Формат definition

```json
{
  "initial_state": {},
  "steps": [
    { "name": "Создание сцены", "commands": [ ... ] },
    { "name": "Выполнение алгоритма", "commands": [ ... ] }
  ]
}
```

- `steps` — логические шаги; у обоих наблюдаемых алгоритмов их два: «Создание сцены» (окно, структуры) и «Выполнение алгоритма» (тело алгоритма).
- `initial_state` — стартовое состояние (у bubble-sort и KMP пусто; 🚧 TODO(issue: TBD): когда он непустой).

## Общая схема команды

```
{ "component": "<имя>", "structure": "<имя структуры — только для структурных команд>", "params": { ... } }
```

В **definition** поля могут лежать и на верхнем уровне, и строковыми выражениями в `{{...}}` / `{"$expr": ...}`. В **command stream** (ответ API) всё уже вычислено и сгруппировано в `params` (см. 2.2).

## Компоненты верхнего уровня

| Компонент | Поля | Пример | Что делает |
|---|---|---|---|
| `create_window` | `window_id` (в потоке — `window`), `title` | `{"component":"create_window","title":"main","window_id":"w"}` | создаёт окно |
| `create_structure` | `name`, `type` (`vector`/…), `data` (может быть `{"$expr": ...}`) | `{"component":"create_structure","name":"v","type":"vector","data":{"$expr":"input_array"}}` | создаёт структуру |
| `add_structure_to_window` | `window`, `structure` | — | прикрепляет структуру к окну; окно становится видимым (`visible: true` в снапшоте) |
| `set_variable` | `variable`, `value` (строка-выражение или литерал) | `{"component":"set_variable","variable":"n","value":"len(input_array)"}` | вычисляет и кладёт в state |
| `multi_assign` | `targets: [{target, kind, index}]`, `values: [...]` | обмен `input_array[j], input_array[j+1] = ...` | параллельное присваивание |
| `for_each` | `variable`, `items`, `commands: [...]` | `{"items":"range(n - 1)","variable":"i"}` | цикл; тело — вложенный `commands` |
| `while_loop` | `condition`, `commands: [...]` | `{"condition":"j > 0"}` | цикл с условием (переоценивается на каждой итерации) |
| `condition` | `condition`, `then: [...]`, `else: [...]` | — | ветвление; в поток попадает только выполненная ветка |
| `break_loop` | — | — | выход из ближайшего цикла (исключение `_BreakLoop`) |
| `wait` | `params.duration` (мс) | `{"component":"wait","params":{"duration":400}}` | пауза анимации |

## Структурные команды (Vector — подтверждено реальными definition и потоком)

| Компонент | Параметры | В потоке |
|---|---|---|
| `highlight` | `indices` (число / список / `"{{...}}"`), `color` | то же, но `element_ids: ["elem_0", ...]` (+ `style: null`) |
| `unhighlight` | `indices` | `element_ids` |
| `swap` | `i`, `j` | `swap_elements` {element1_id, element2_id, duration} |
| `set` | `index`, `value` | TODO |
| `append` | `value` | TODO |

## Структурные команды (Tree — по DSL bst-build, низкий уровень не снят)

Из DSL: `highlight_node(id, color)`, `unhighlight_node(id)`, `value_of(id)`, `children_of(id)`, `add_child(parent_id, value, label)`.

> 🚧 TODO(issue: TBD): снять definition bst-build и записать соответствия (`highlight_node` → ?; `add_child` → ?) и соглашения об именах узлов (node_id).

## Соглашения об именах

- **Vector** — `element_ids` (`elem_N`); в definition — `indices` (индексы массива).
- **Graph/Tree** — `node_id` (в bst-build id узла = значение: `{"id": root_id, "label": str(root_id)}`).
- **Table** — `row` / `col`. 🚧 TODO(issue: TBD).
- `data` в `create_structure` может быть литералом **или** `{"$expr": "..."}` — потому что не все значения строковые; компилятор различает «просто массив» и «выражение».

## Открытые вопросы (сводка)

1. Где живёт нормализация `definition` → `command stream` (переименования, `params`, `element_ids`, развёртка `condition`)? — см. 2.2.
2. Полный список структурных компонентов Tree/Table/Graph на уровне definition.
3. Компоненты `define_function`, `return`, `set_index`, `set_attr`, `call_function_*` (заявлены планом в 3.4.6) — снять по коду.
