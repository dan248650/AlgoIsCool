# 2.2. Три представления алгоритма

**Зачем это читать:** центральная глава для понимания протокола. Любая работа с definition, API или рендерерами опирается на эти соответствия.

**Что вы узнаете:** что видит автор, что исполняет интерпретатор, что проигрывает фронтенд; таблицу построчных соответствий.

## Три уровня

| Представление | Вид | Кто читает | Пример (bubble-sort) |
|---|---|---|---|
| **Python DSL** | питон-подобный код | автор алгоритма, компилятор | `v.swap(j, j + 1)` |
| **Low-level definition** | JSON: `{initial_state, steps: [{commands}]}` | интерпретатор | `{"component": "swap", "structure": "v", "params": {"i": "{{j}}", "j": "{{j + 1}}"}}` |
| **Command stream** | плоский список `{component, params, structure?}` | фронтенд | `{"component": "swap_elements", "params": {"element1_id": "elem_0", "element2_id": "elem_1", "duration": 500}, "structure": "v"}` |

*Source: `data/fixtures/bubble-sort.yaml` (definition_python), выгрузка definition того же алгоритма, реальный JSON из `POST /algo/api/visualize`.*

## Таблица соответствий (построчно)

| Строка DSL | Low-level (definition) | Command stream (API) |
|---|---|---|
| `w = Window("main")` | `create_window` {window_id: "w", title: "main"} | `create_window` {window: "w", title: "main"} — поле называется **`window`**, не `window_id` |
| `v = Vector(input_array)` | `create_structure` {name: "v", type: "vector", data: {"$expr": "input_array"}} | `create_elements` {structure: "v", params: {array: [...]}} — массив уже развёрнут |
| `w.attach(v)` | `add_structure_to_window` {window: "w", structure: "v"} | без изменений |
| `n = len(input_array)` | `set_variable` {variable: "n", value: "len(input_array)"} | `set_variable` {params: {variable: "n", value: 2}} — вычислено |
| `for i in range(n - 1):` | `for_each` {variable: "i", items: "range(n - 1)", commands: [...]} | в поток попадает **развёрнутое тело** для каждого i (и j) |
| `if input_array[j] > input_array[j + 1]:` | `condition` {condition: "...", then: [...]} | `condition_true` {condition, result: true} + только выполненная ветка |
| `v.highlight([j, j+1], "orange")` | `highlight` {structure: "v", params: {indices: "{{[j, j + 1]}}", color: "orange"}} | `highlight` {params: {element_ids: ["elem_0","elem_1"], color: "orange"}} — indices уже разрешены в id |
| `v.swap(j, j+1)` | `swap` {structure: "v", params: {i: "{{j}}", j: "{{j + 1}}"}} | `swap_elements` {params: {element1_id, element2_id, duration: 500}} |
| `a, b = b, a` (по индексам) | `multi_assign` {targets: [{target: "input_array", kind: "index", index}], values: [...]} | без изменений (values — готовые числа) |
| `v.unhighlight([j, j+1])` | `unhighlight` {structure: "v", params: {indices: ...}} | `unhighlight` {params: {element_ids: [...]}} |

## Наблюдаемые правила трансформации definition → stream

1. **Имена полей нормализуются**: `window_id` → `window`; аргументы команд компонуются в `params`.
2. **Выражения вычисляются**: `{"$expr": ...}` и `"{{...}}"` заменяются готовыми значениями (`array: [3, -7]`, `value: 2`).
3. **Indices → element_ids**: подсветки и обмены получают готовые `element_ids` (`elem_0`, `elem_1`), а не индексы.
4. **Условия схлопываются**: `condition` превращается в `condition_true` с результатом, в поток попадает только выполненная ветка.
5. **Компоненты переименовываются**: `create_structure` → `create_elements`, `swap` → `swap_elements` (минимум для Vector).

> 🚧 TODO(issue: TBD): подтвердить по коду, **где** происходит эта трансформация (base_interpreter? api_bp? сериализация?) и полный список переименований. Для Tree/Table пары «definition-компонент → stream-компонент» пока не подтверждены (см. Приложение A).

## Что считать «правдой»

definition — источник для интерпретатора; command stream — то, что реально ест фронтенд. Оба сниппета в этой главе — реальные, из рабочей системы. При расхождении доки с кодом прав код.
